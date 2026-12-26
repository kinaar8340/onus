"""Pictures from kingdom, vqc_workbench, and the existing qga-engine binary.

Realm is not rendered. Kingdom convention is not selected.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from onus.paths import artifacts_dir, ensure_siblings, projects_root, repo_root

ensure_siblings()


def render(model: dict, report: dict, root: Path | None = None) -> dict:
    os.environ.setdefault("MPLBACKEND", "Agg")
    root = root or repo_root()
    out = artifacts_dir(root)
    winner = model["winner"]
    notes: dict = {"claim": "Software fact", "frames": {}}
    notes["frames"]["hopf"] = _hopf_html(winner, out / "onus_fibers.html")
    notes["frames"]["oam_phase"] = _oam_phase(int(winner["ell"]), out / "oam_ell.png")
    notes["frames"]["cosmos"] = _engine(
        scene="cosmos",
        ell=int(winner["ell"]),
        kappa=float(winner["kappa"]),
        png=out / "cosmos.png",
    )
    notes["frames"]["oam"] = _engine(
        scene="oam",
        ell=int(winner["ell"]),
        kappa=float(winner["kappa"]),
        png=out / "oam.png",
    )
    report = dict(report)
    report["render"] = notes
    (out / "epoch_report.json").write_text(json.dumps(report, indent=2) + "\n")
    return notes


def _hopf_html(winner: dict, path: Path) -> dict:
    from kingdom.viz.hopf_plotly import build_hopf_fibration_figure

    figure = build_hopf_fibration_figure(
        n_fibers=12,
        n_points=96,
        eta=float(winner["eta"]),
        xi1=float(winner["xi1"]),
        show_base_sphere=True,
        show_single_fiber_highlight=True,
    )
    figure.update_layout(title_text=f"Onus locus {winner['name']} — classical Hopf fibers")
    figure.write_html(str(path), include_plotlyjs=True)
    return {"path": str(path), "ok": True, "convention": "classical"}


def _oam_phase(ell: int, path: Path) -> dict:
    import matplotlib.pyplot as plt
    import numpy as np

    from vqc_workbench.api import Workbench
    from vqc_workbench.utils.grid import cartesian_grid

    workbench = Workbench()
    structure = workbench.create_structure("spiral_phase", ell=ell)
    modes = workbench.simulate_modes(structure, L_max=8, turbulence=0.0)
    grid = cartesian_grid(n=160, extent=4.0)
    mask = structure.to_phase_mask(grid, wavelength_nm=workbench.config.wavelength_nm)
    phase = np.angle(mask)
    figure, axis = plt.subplots(figsize=(5.2, 4.6))
    image = axis.imshow(phase, cmap="twilight", origin="lower")
    axis.set_title(f"spiral_phase ℓ={ell}  dominant ℓ={modes.dominant_ell():+d}")
    axis.set_xticks([])
    axis.set_yticks([])
    figure.colorbar(image, ax=axis, fraction=0.046, pad=0.04)
    figure.tight_layout()
    figure.savefig(path, dpi=140)
    plt.close(figure)
    return {
        "path": str(path),
        "ok": True,
        "command": f"vqc-workbench simulate --kind spiral_phase --ell {ell}",
        "dominant_ell": int(modes.dominant_ell()),
    }


def _engine(*, scene: str, ell: int, kappa: float, png: Path) -> dict:
    if scene not in {"cosmos", "oam"}:
        raise RuntimeError(f"refusing scene {scene}")
    binary = projects_root() / "qga_engine" / "target" / "release" / "qga-engine"
    cargo = [
        "cargo",
        "run",
        "-p",
        "qga-app",
        "--release",
        "--",
        "--headless",
        "--profile",
        "tiny",
        "--frames",
        "8",
        "--scene",
        scene,
        "--ell",
        str(ell),
        "--kappa",
        f"{kappa:.2f}",
        "--convention",
        "classical",
        "--dump-png",
        str(png),
    ]
    if not binary.is_file():
        return {
            "ok": False,
            "path": str(png),
            "scene": scene,
            "command": " ".join(cargo),
            "error": "qga-engine release binary is not built; cargo was not started",
        }
    command = [
        str(binary),
        "--headless",
        "--profile",
        "tiny",
        "--frames",
        "8",
        "--scene",
        scene,
        "--ell",
        str(ell),
        "--kappa",
        f"{kappa:.2f}",
        "--convention",
        "classical",
        "--width",
        "640",
        "--height",
        "360",
        "--dump-png",
        str(png),
    ]
    try:
        completed = subprocess.run(
            command,
            cwd=projects_root() / "qga_engine",
            check=False,
            capture_output=True,
            text=True,
            timeout=120,
        )
    except subprocess.TimeoutExpired as exc:
        err = (exc.stderr or b"") if isinstance(exc.stderr, str) else ""
        return {
            "ok": False,
            "path": str(png),
            "scene": scene,
            "command": " ".join(command),
            "cargo_equivalent": " ".join(cargo),
            "error": "timed out after 120s",
            "stderr_tail": str(err)[-2000:],
        }
    tail = (completed.stderr or "")[-2000:]
    return {
        "ok": completed.returncode == 0 and png.is_file(),
        "path": str(png),
        "scene": scene,
        "returncode": completed.returncode,
        "command": " ".join(command),
        "cargo_equivalent": " ".join(cargo),
        "stderr_tail": tail,
    }
