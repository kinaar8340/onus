"""Search the 24 Hurwitz units for one calm gauged Hopf cell.

The Hopf map is flux_hopf_lib.hopf.fibration.hopf_map. This module does not
define a Hopf formula and does not call legacy_portal_map.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from onus.paths import artifacts_dir, ensure_siblings, repo_root
from onus.topology import (
    FIBER_POINTS,
    GAUGE_HORIZON,
    KAPPAS,
    LATE_WINDOW,
    OMEGA_L,
    OMEGA_R,
    SEED,
)

ensure_siblings()

from flux_hopf_lib.constants import theta_crit  # noqa: E402
from flux_hopf_lib.flux.lattice import FluxLatticeConfig, two_gyro_gauge_step  # noqa: E402
from flux_hopf_lib.hopf.fibration import (  # noqa: E402
    fiber_linking_number,
    hopf_map,
    sample_fiber,
)
from flux_hopf_lib.quaternion.hurwitz import HURWITZ_UNITS  # noqa: E402


def _f(value: float) -> float:
    return float(value)


def chart_angles(quaternion: np.ndarray) -> tuple[float, float]:
    """(η, ξ₁) for the Hopf coordinate chart of one unit quaternion."""
    x1, x2, x3, x4 = (float(v) for v in quaternion)
    eta = float(np.arctan2(np.hypot(x3, x4), np.hypot(x1, x2)))
    xi1 = float(np.arctan2(x2, x1))
    return eta, xi1


def hopf_image(quaternion: np.ndarray) -> tuple[float, float, float]:
    y1, y2, y3 = hopf_map(
        np.array([quaternion[0]]),
        np.array([quaternion[1]]),
        np.array([quaternion[2]]),
        np.array([quaternion[3]]),
    )
    return _f(y1[0]), _f(y2[0]), _f(y3[0])


def _loci() -> tuple[list[dict], list]:
    fibers = []
    rows = []
    for index, quaternion in enumerate(HURWITZ_UNITS):
        eta, xi1 = chart_angles(quaternion)
        fiber = sample_fiber(eta, xi1, n_points=FIBER_POINTS)
        fibers.append(fiber)
        image = hopf_image(quaternion)
        rows.append(
            {
                "index": index,
                "name": f"H{index:02d}",
                "quaternion": [_f(v) for v in quaternion],
                "hopf_image": list(image),
                "eta": eta,
                "xi1": xi1,
                "stratum": index % 7,
            }
        )
    for index, row in enumerate(rows):
        linking = fiber_linking_number(fibers[index], fibers[(index + 1) % len(fibers)])
        row["linking_to_next"] = _f(linking)
    return rows, fibers


def _gauge(quaternion: np.ndarray, kappa: float, omega_r: float) -> dict:
    config = FluxLatticeConfig(kappa=kappa, omega_L=OMEGA_L, omega_R=omega_r)
    current = np.array(quaternion, dtype=float)
    history = [0.0]
    twists: list[float] = []
    bursts = 0
    for _ in range(GAUGE_HORIZON):
        step = two_gyro_gauge_step(current, history, config)
        current = np.asarray(step.quaternion, dtype=float)
        history.append(float(step.twist))
        twists.append(float(step.twist))
        bursts += int(step.burst)
    late = np.asarray(twists[-LATE_WINDOW:], dtype=float)
    late_max = float(late.max()) if late.size else 0.0
    late_var = float(late.var()) if late.size else 0.0
    threshold = float(config.theta_crit if config.theta_crit is not None else theta_crit(kappa))
    calm = 1.0 - bursts / GAUGE_HORIZON
    return {
        "admitted": late_max <= threshold,
        "burst_fraction": bursts / GAUGE_HORIZON,
        "late_twist_max": late_max,
        "late_twist_variance": late_var,
        "theta_crit": threshold,
        "calm_fraction": calm,
        "gauge_quaternion": [_f(v) for v in current],
        "twist_history": history,
    }


def discover(root: Path | None = None) -> dict:
    """Deterministic search. The seed labels the run. The grid has no RNG."""
    root = root or repo_root()
    loci, _fibers = _loci()
    best: dict | None = None
    best_key: tuple | None = None
    examined = 0
    admitted = 0
    for locus in loci:
        quaternion = np.asarray(locus["quaternion"], dtype=float)
        linking = abs(float(locus["linking_to_next"]))
        for kappa in KAPPAS:
            for omega_r in OMEGA_R:
                examined += 1
                gauge = _gauge(quaternion, kappa, omega_r)
                if not gauge["admitted"]:
                    continue
                admitted += 1
                score = linking + gauge["calm_fraction"] + 1.0 / (1.0 + gauge["late_twist_variance"])
                key = (-score, locus["index"], kappa, omega_r)
                if best_key is None or key < best_key:
                    best_key = key
                    best = {
                        "locus": locus,
                        "kappa": kappa,
                        "omega_L": OMEGA_L,
                        "omega_R": omega_r,
                        "score": score,
                        "gauge": {k: v for k, v in gauge.items() if k != "twist_history"},
                        "twist_history": gauge["twist_history"],
                    }
    model: dict = {
        "claim": "Model",
        "hopf_convention": "classical",
        "legacy_portal_map": False,
        "seed": SEED,
        "examined": examined,
        "admitted_cells": admitted,
        "loci": loci,
        "admitted": best is not None,
    }
    if best is None:
        model["winner"] = None
    else:
        locus = best["locus"]
        gauge = best["gauge"]
        model["winner"] = {
            "index": locus["index"],
            "name": locus["name"],
            "quaternion": locus["quaternion"],
            "hopf_image": locus["hopf_image"],
            "eta": locus["eta"],
            "xi1": locus["xi1"],
            "linking_to_next": locus["linking_to_next"],
            "kappa": best["kappa"],
            "omega_L": best["omega_L"],
            "omega_R": best["omega_R"],
            "ell": 1 + (int(locus["index"]) % 5),
            "burst_fraction": gauge["burst_fraction"],
            "late_twist_variance": gauge["late_twist_variance"],
            "late_twist_max": gauge["late_twist_max"],
            "theta_crit": gauge["theta_crit"],
            "score": best["score"],
            "gauge_quaternion": gauge["gauge_quaternion"],
            "claim": "Model",
        }
        model["gauge_state"] = {
            "quaternion": gauge["gauge_quaternion"],
            "twist_history": best["twist_history"],
        }
    path = artifacts_dir(root) / "cosmos_model.json"
    path.write_text(json.dumps(model, indent=2) + "\n")
    return model


def load_model(root: Path | None = None) -> dict:
    path = artifacts_dir(root or repo_root()) / "cosmos_model.json"
    return json.loads(path.read_text())
