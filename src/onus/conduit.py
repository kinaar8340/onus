"""Two-stalk session on QVPIC's RubikConeConduit.

Embeddings live on CubeChain lists, which are not part of the module state
dict. ``artifacts/conduit.pt`` is that state dict. ``artifacts/stalks.pt``
stores the baked vectors so the stalks survive a reload.
"""

from __future__ import annotations

import contextlib
import json
import zlib
from pathlib import Path

import numpy as np

from onus.paths import artifacts_dir, ensure_siblings, repo_root
from onus.topology import COSINE_MIN, EPOCH_GAUGE_STEPS, SEED, exchange_rings
from onus.voice import compose
from onus.constitution import protocol_number

ensure_siblings()


class StackUnavailable(RuntimeError):
    """A required sibling library did not import or did not round-trip."""


def shard_vector(text: str, embed_dim: int):
    import torch
    from flux_hopf_lib.quaternion import encode_shard

    raw = text.encode("utf-8") or b"\0"
    parts: list[float] = []
    guard = 0
    while len(parts) < embed_dim and guard < embed_dim:
        for start in range(0, len(raw), 16):
            quaternion = encode_shard(raw[start : start + 16])
            parts.extend(float(v) for v in quaternion.as_array())
            if len(parts) >= embed_dim:
                break
        guard += 1
        raw = raw + b"\0"
    array = np.asarray(parts[:embed_dim], dtype=np.float64)
    array = array / (np.linalg.norm(array) + 1e-12)
    return torch.tensor(array, dtype=torch.float32)


class Session:
    def __init__(self, model: dict, root: Path, conduit, identity: dict):
        self.model = model
        self.root = root
        self.conduit = conduit
        self.identity = identity
        winner = model["winner"]
        state = model["gauge_state"]
        self.quaternion = np.asarray(state["quaternion"], dtype=float)
        self.history = [float(v) for v in state["twist_history"]]
        self.kappa = float(winner["kappa"])
        self.omega_l = float(winner["omega_L"])
        self.omega_r = float(winner["omega_R"])
        self.orientation = int(winner["index"])
        self.ell = int(winner["ell"])
        self.hopf = tuple(float(v) for v in winner["hopf_image"])
        self.protocol_number = protocol_number(self.orientation)
        self.aaron_text = (root / "identity" / "aaron" / "public.md").read_text()
        self.charter_text = (root / "identity" / "onus" / "public.md").read_text()
        self.suno_text = (root / "identity" / "suno" / "public.md").read_text()
        self.transcript = artifacts_dir(root) / "transcript.jsonl"
        self.transcript.write_text("")
        self._charter_where: tuple[int, int] | None = None
        self._suno_where: tuple[int, int] | None = None

    @classmethod
    def open(cls, model: dict, root: Path | None = None) -> "Session":
        import os
        import torch

        os.environ.setdefault("MPLBACKEND", "Agg")
        root = root or repo_root()
        torch.manual_seed(SEED)
        log_path = artifacts_dir(root) / "conduit.log"
        try:
            from conduit import RubikConeConduit
        except Exception as exc:  # sibling import
            raise StackUnavailable(f"qvpic conduit did not import: {exc}") from exc
        with log_path.open("w") as log, contextlib.redirect_stdout(log):
            conduit = RubikConeConduit()
        identity = _identity_roundtrip()
        session = cls(model, root, conduit, identity)
        session._bake_charter()
        session._bake_suno()
        return session

    def _rings(self):
        return self.conduit.ring_cone.rings

    def _bake(self, ring_idx: int, text: str) -> tuple[int, object]:
        import torch

        ring = self._rings()[ring_idx]
        cube = zlib.crc32(text.encode("utf-8")) % ring.num_cubes
        vector = shard_vector(text, self.conduit.embed_dim).to(self.conduit.device)
        self.conduit.ring_cone.bake_ring(ring_idx, cube, vector, orientation=self.orientation)
        stored = ring.embeddings[cube]
        return cube, stored if stored is not None else vector

    def _bake_charter(self) -> None:
        _aaron, _onus, ring_idx, _suno = exchange_rings(0, len(self._rings()))
        cube, _vector = self._bake(ring_idx, self.charter_text)
        self._charter_where = (ring_idx, cube)

    def _bake_suno(self) -> None:
        _aaron, _onus, _charter, ring_idx = exchange_rings(0, len(self._rings()))
        cube, _vector = self._bake(ring_idx, self.suno_text)
        self._suno_where = (ring_idx, cube)

    def _primal(self, ring_idx: int, cube: int, vector) -> float:
        from conduit import safe_cosine

        recalled = self.conduit.ring_cone.recall(vector, top_k=8)
        global_idx = sum(r.num_cubes for r in self._rings()[:ring_idx]) + cube
        for item in recalled:
            if int(item["cube_idx"]) == global_idx:
                return float(item["primal_cos"])
        stored = self._rings()[ring_idx].embeddings[cube]
        return float(safe_cosine(vector, stored).item())

    def _gauge(self) -> float:
        from flux_hopf_lib.flux.lattice import FluxLatticeConfig, two_gyro_gauge_step

        config = FluxLatticeConfig(kappa=self.kappa, omega_L=self.omega_l, omega_R=self.omega_r)
        bursts = 0
        for _ in range(EPOCH_GAUGE_STEPS):
            step = two_gyro_gauge_step(self.quaternion, self.history, config)
            self.quaternion = np.asarray(step.quaternion, dtype=float)
            self.history.append(float(step.twist))
            bursts += int(bool(step.burst))
        return bursts / EPOCH_GAUGE_STEPS

    def epoch(self, index: int) -> dict:
        late_burst = self._gauge()
        aaron_ring, onus_ring, _charter_ring, _suno_ring = exchange_rings(index, len(self._rings()))
        aaron_cube, aaron_vector = self._bake(aaron_ring, self.aaron_text)
        aaron_cosine = self._primal(aaron_ring, aaron_cube, aaron_vector)
        assert self._charter_where is not None
        charter_ring, charter_cube = self._charter_where
        charter_vector = shard_vector(self.charter_text, self.conduit.embed_dim).to(self.conduit.device)
        charter_cosine = self._primal(charter_ring, charter_cube, charter_vector)
        assert self._suno_where is not None
        suno_ring, suno_cube = self._suno_where
        suno_vector = shard_vector(self.suno_text, self.conduit.embed_dim).to(self.conduit.device)
        suno_cosine = self._primal(suno_ring, suno_cube, suno_vector)
        suno_closed = suno_cosine >= COSINE_MIN
        onus_open = suno_closed
        aaron_ring_state = self._rings()[aaron_ring]
        vortex_digit = int(aaron_ring_state.vortex_sync * 9) % 9 or 9
        stats_before_reply = self.conduit.ring_cone.get_stats()
        shell_norm = float(stats_before_reply["shell_differential_norm"])
        charter_ok = charter_cosine >= COSINE_MIN
        reply = compose(
            shard_id=aaron_cube,
            hopf_image=self.hopf,  # type: ignore[arg-type]
            ell=self.ell,
            kappa=self.kappa,
            vortex_digit=vortex_digit,
            shell_norm=shell_norm,
            protocol_number=self.protocol_number if charter_ok and suno_closed else None,
            charter_ok=charter_ok and suno_closed,
            suno_closed=suno_closed,
        )
        onus_cube, onus_vector = self._bake(onus_ring, reply)
        onus_cosine = self._primal(onus_ring, onus_cube, onus_vector)
        monitor = self.conduit.monitor_topological_winding(n_samples=48, pol_ref=0)
        row = {
            "index": index,
            "aaron_cosine": aaron_cosine,
            "onus_cosine": onus_cosine,
            "charter_cosine": charter_cosine,
            "charter_ok": charter_ok,
            "suno_cosine": suno_cosine,
            "suno_closed": suno_closed,
            "onus_open": onus_open,
            "onus_burst_fraction": late_burst,
            "suno_counter_twist": [-self.omega_l, -self.omega_r],
            "active_cubes": int(monitor.get("active_cubes", 0)),
            "shell_differential_norm": float(monitor.get("shell_differential_norm", float("nan"))),
            "braiding_phase": float(monitor.get("braiding_phase", 0.0)),
            "vortex_sync_global": float(monitor.get("vortex_sync_global", 0.0)),
            "effective_winding": float(monitor.get("effective_winding", 0.0)),
            "late_burst_fraction": late_burst,
            "identity_fidelity": float(self.identity["fidelity"]),
            "identity_match": bool(self.identity["match"]),
            "winding_stability_ignored": monitor.get("winding_stability"),
            "protocol_quoted": charter_ok and suno_closed,
            "reply": reply,
            "aaron_ring": aaron_ring,
            "aaron_cube": aaron_cube,
            "onus_ring": onus_ring,
            "onus_cube": onus_cube,
            "vortex_digit": vortex_digit,
        }
        with self.transcript.open("a") as handle:
            handle.write(
                json.dumps(
                    {
                        "epoch": index,
                        "aaron_ring": aaron_ring,
                        "onus_ring": onus_ring,
                        "suno_ring": suno_ring,
                        "suno_closed": suno_closed,
                        "onus_open": onus_open,
                        "onus_burst_fraction": late_burst,
                        "aaron": self.aaron_text.strip(),
                        "onus": reply,
                    }
                )
                + "\n"
            )
        return row

    def save(self) -> None:
        import torch

        directory = artifacts_dir(self.root)
        torch.save(self.conduit.state_dict(), directory / "conduit.pt")
        stalks = []
        for ring_idx, ring in enumerate(self._rings()):
            for cube_idx, embedding in enumerate(ring.embeddings):
                if embedding is None:
                    continue
                stalks.append(
                    {
                        "ring": ring_idx,
                        "cube": cube_idx,
                        "orientation": int(ring.orientations[cube_idx].item()),
                        "vector": embedding.detach().cpu(),
                    }
                )
        torch.save(
            {
                "stalks": stalks,
                "quaternion": self.quaternion,
                "note": "CubeChain embeddings are Python lists and are absent from state_dict.",
            },
            directory / "stalks.pt",
        )


def _identity_roundtrip() -> dict:
    try:
        from vqc_workbench.api import Workbench
    except Exception as exc:
        raise StackUnavailable(f"vqc_workbench did not import: {exc}") from exc
    workbench = Workbench()
    structure = workbench.create_structure("identity")
    result = workbench.run_vqc(structure, b"Hi", L_max=8, qec_reps=1, turbulence=0.0, n_z=4)
    return {
        "fidelity": float(result.fidelity),
        "match": bool(result.payload_match),
        "recovered": bytes(result.recovered_payload or b"").decode("utf-8", errors="replace"),
    }
