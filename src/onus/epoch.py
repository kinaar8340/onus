"""Epoch loop and the stability gate.

``winding_stability`` is ignored. QVPIC hard-codes that field to 1.0.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from onus.paths import artifacts_dir, repo_root
from onus.topology import (
    COSINE_MIN,
    DRIFT_MAX,
    IDENTITY_FIDELITY_MIN,
    MAX_EPOCHS,
    SHELL_BAND,
    STABLE_STREAK,
)


def evaluate(row: dict, previous: dict | None, shell_ref: float | None) -> tuple[bool, list[str]]:
    """Return whether one epoch passes the gate, and the failing checks."""
    reasons: list[str] = []
    if float(row.get("aaron_cosine", 0.0)) < COSINE_MIN:
        reasons.append("aaron_cosine")
    if float(row.get("onus_cosine", 0.0)) < COSINE_MIN:
        reasons.append("onus_cosine")
    if float(row.get("suno_cosine", 0.0)) < COSINE_MIN:
        reasons.append("suno_cosine")
    if float(row.get("charter_cosine", 0.0)) < COSINE_MIN:
        reasons.append("charter_cosine")
    suno_closed = bool(row.get("suno_closed", False))
    onus_open = bool(row.get("onus_open", False))
    if not suno_closed:
        reasons.append("suno_closed")
    if not onus_open:
        reasons.append("onus_open")
    if onus_open and not suno_closed:
        reasons.append("onus_open_while_suno_closed")
    if int(row.get("active_cubes", 0)) <= 0:
        reasons.append("active_cubes")
    shell = float(row.get("shell_differential_norm", float("nan")))
    if not math.isfinite(shell):
        reasons.append("shell_differential_norm")
    elif shell_ref is not None and abs(shell - shell_ref) > SHELL_BAND:
        reasons.append("shell_band")
    if previous is None:
        reasons.append("no_previous")
    else:
        braid = abs(float(row["braiding_phase"]) - float(previous["braiding_phase"]))
        vortex = abs(float(row["vortex_sync_global"]) - float(previous["vortex_sync_global"]))
        if braid >= DRIFT_MAX:
            reasons.append("braiding_phase")
        if vortex >= DRIFT_MAX:
            reasons.append("vortex_sync_global")
    if "onus_burst_fraction" in row:
        onus_burst = float(row["onus_burst_fraction"])
    else:
        onus_burst = float(row.get("late_burst_fraction", 1.0))
    if onus_burst > 0.0:
        reasons.append("onus_burst_fraction")
    fidelity = float(row.get("identity_fidelity", 0.0))
    matched = bool(row.get("identity_match", False))
    if not matched or fidelity < IDENTITY_FIDELITY_MIN:
        reasons.append("identity_fidelity")
    return (not reasons), reasons


def walk(rows: list[dict]) -> tuple[list[dict], bool, list[int]]:
    """Annotate epochs. Stable when ``STABLE_STREAK`` consecutive epochs pass."""
    previous: dict | None = None
    shell_ref: float | None = None
    streak: list[int] = []
    annotated: list[dict] = []
    stable_at: list[int] = []
    for row in rows:
        ok, reasons = evaluate(row, previous, shell_ref)
        recorded = dict(row)
        recorded["pass"] = ok
        recorded["reasons"] = reasons
        annotated.append(recorded)
        if ok:
            if shell_ref is None:
                shell_ref = float(recorded["shell_differential_norm"])
            streak.append(int(recorded["index"]))
            if len(streak) >= STABLE_STREAK:
                stable_at = streak[-STABLE_STREAK:]
                break
        else:
            streak = []
        previous = recorded
    return annotated, bool(stable_at), stable_at


def run(model: dict, root: Path | None = None) -> dict:
    root = root or repo_root()
    if not model.get("admitted"):
        report = {
            "claim": "Model",
            "stable": False,
            "reason": "no admitted gauge cell",
            "epochs": [],
        }
        _write_report(root, report)
        return report

    from onus.conduit import Session, StackUnavailable

    try:
        session = Session.open(model, root)
    except StackUnavailable as exc:
        report = {
            "claim": "Model",
            "stable": False,
            "reason": str(exc),
            "epochs": [],
        }
        _write_report(root, report)
        return report
    raw_rows = []
    try:
        for index in range(MAX_EPOCHS):
            raw_rows.append(session.epoch(index))
            annotated, stable, winning = walk(raw_rows)
            if stable:
                break
        else:
            annotated, stable, winning = walk(raw_rows)
    finally:
        session.save()

    annotated, stable, winning = walk(raw_rows)
    best = None
    if annotated:
        best = max(annotated, key=lambda row: (row["pass"], row["aaron_cosine"] + row["onus_cosine"]))
    report = {
        "claim": "Model",
        "stable": stable,
        "stable_epochs": winning,
        "epoch_index": winning[-1] if winning else None,
        "passing_rows": [row for row in annotated if row["index"] in winning] if stable else [],
        "best_epoch": best,
        "epochs": annotated,
        "identity_fidelity": annotated[-1]["identity_fidelity"] if annotated else None,
        "thresholds": {
            "cosine_min": COSINE_MIN,
            "drift_max": DRIFT_MAX,
            "shell_band": SHELL_BAND,
            "identity_fidelity_min": IDENTITY_FIDELITY_MIN,
            "stable_streak": STABLE_STREAK,
            "max_epochs": MAX_EPOCHS,
            "ignored_fields": ["winding_stability"],
        },
    }
    _write_report(root, report)
    return report


def _write_report(root: Path, report: dict) -> None:
    path = artifacts_dir(root) / "epoch_report.json"
    path.write_text(json.dumps(report, indent=2) + "\n")


def load_report(root: Path | None = None) -> dict:
    path = artifacts_dir(root or repo_root()) / "epoch_report.json"
    return json.loads(path.read_text())
