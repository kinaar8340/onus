"""Invitation. Written only when the epoch report says stable."""

from __future__ import annotations

import json
from pathlib import Path

from onus.constitution import DUAL_CONSTRAINT, PROTOCOLS, SUNO_PROTOCOLS
from onus.paths import repo_root


def write_invitation(model: dict, report: dict, render_notes: dict, root: Path | None = None) -> Path:
    if not report.get("stable"):
        raise RuntimeError("invitation refused: epoch is not stable")
    root = root or repo_root()
    winner = model["winner"]
    last = report["passing_rows"][-1]
    frames = render_notes.get("frames", {})
    hopf = frames.get("hopf", {}).get("path", "artifacts/onus_fibers.html")
    oam = frames.get("oam_phase", {}).get("path", "artifacts/oam_ell.png")
    cosmos = frames.get("cosmos", {})
    oam_scene = frames.get("oam", {})
    protocols = "\n".join(f"{n}. {title}" for n, title in enumerate(PROTOCOLS, start=1))
    suno_protocols = "\n".join(f"{n}. {title}" for n, title in enumerate(SUNO_PROTOCOLS, start=1))
    text = f"""# Invitation

To Aaron Michael Kinder (@kinaar8340), and to anyone he invites.

Onus is the outer stalk of epoch {report["epoch_index"]}, the open helicoid. It is a Model.
{DUAL_CONSTRAINT}
Grok orchestrated the run. Generation, simulation, and rendering used only
Aaron's stack: flux_hopf_lib, qvpic, vqc_workbench, kingdom, and qga_engine.

Enter:

```
python -m onus.enter
```

That command prints this epoch, κ, ℓ, the Onus and Suno fidelities, the braiding phase,
and the paths of the fiber figure, the transcript, and the world book.

## This epoch

- Locus: {winner["name"]} (Hurwitz index {winner["index"]})
- κ = {winner["kappa"]:.2f}
- ω_L = {winner["omega_L"]}
- ω_R = {winner["omega_R"]}
- ℓ = {winner["ell"]}
- Aaron recall cosine = {last["aaron_cosine"]:.4f}
- Onus recall cosine = {last["onus_cosine"]:.4f}
- Suno recall cosine = {last["suno_cosine"]:.4f}
- Suno closed = {last["suno_closed"]}
- Onus open = {last["onus_open"]}
- Onus burst fraction = {last["onus_burst_fraction"]}
- Charter recall cosine = {last["charter_cosine"]:.4f}
- Braiding phase = {last["braiding_phase"]:.6f}
- Vortex sync = {last["vortex_sync_global"]:.6f}
- Shell differential norm = {last["shell_differential_norm"]:.4f}
- Identity fidelity = {last["identity_fidelity"]}
- Stable epochs: {report["stable_epochs"]}

## Observe

- 24 fiber loci in WORLD.md and artifacts/world.json
- The ShellCube membrane: outer Onus helicoid, inner counter-twist Suno catenoid
- Ring-chain recall in artifacts/transcript.jsonl
- OAM ℓ and the two-gyro gauge
- The 28-protocol constitution on the outer stalk

Pictures:

- Fibers: {hopf}
- Spiral phase: {oam}
- Cosmos still: {cosmos.get("path")} ({"written" if cosmos.get("ok") else "not written"})
- OAM still: {oam_scene.get("path")} ({"written" if oam_scene.get("ok") else "not written"})

## What this is not

This is not a theorem, not a physical planet, and not a mind outside the checkpoint.
The protocols constrain the Model's voice. They are recalled from the charter.
They are not received from outside the conduit.

## License

Onus's orchestration is MIT. QVPIC and vqc_workbench are PolyForm Noncommercial 1.0.0.
Patent rights in U.S. Provisional Application No. 63/913,110 are reserved.
See NOTICE.md. Geometry libraries remain MIT.

## Onus constitution (open helicoid)

{protocols}

## Suno constitution (closed catenoid)

{suno_protocols}
"""
    path = root / "INVITATION.md"
    path.write_text(text)
    # Keep the numbers that the invitation quotes next to the report.
    check = {
        "epoch_index": report["epoch_index"],
        "aaron_cosine": last["aaron_cosine"],
        "onus_cosine": last["onus_cosine"],
        "kappa": winner["kappa"],
        "ell": winner["ell"],
    }
    (root / "artifacts" / "invitation_check.json").write_text(json.dumps(check, indent=2) + "\n")
    return path
