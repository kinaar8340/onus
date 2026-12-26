"""Locate this repo and the sibling checkouts it consumes."""

from __future__ import annotations

import sys
from pathlib import Path

_READY = False


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def projects_root() -> Path:
    return repo_root().parent


def artifacts_dir(root: Path | None = None) -> Path:
    path = (root or repo_root()) / "artifacts"
    path.mkdir(parents=True, exist_ok=True)
    return path


def ensure_siblings() -> None:
    """Put sibling sources on sys.path. Does not install or modify them."""
    global _READY
    if _READY:
        return
    projects = projects_root()
    ordered = [
        projects / "flux_hopf_lib" / "src",
        projects / "kingdom" / "src",
        projects / "vqc_workbench" / "src",
        projects / "qvpic" / "src",
    ]
    for path in reversed(ordered):
        if path.is_dir():
            entry = str(path)
            if entry in sys.path:
                sys.path.remove(entry)
            sys.path.insert(0, entry)
    _READY = True
