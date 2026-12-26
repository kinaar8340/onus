"""Discover a gauged Hopf cell, write Onus, and stop at a stable epoch."""

from __future__ import annotations

import sys

from onus.discover import discover
from onus.epoch import run
from onus.paths import repo_root
from onus.world import write_world


def main() -> int:
    root = repo_root()
    model = discover(root)
    if not model.get("admitted"):
        print("No gauge cell was admitted. Invitation not written.")
        return 1
    write_world(model, root)
    winner = model["winner"]
    print(
        f"admitted {winner['name']} kappa={winner['kappa']:.2f} "
        f"omega_R={winner['omega_R']} ell={winner['ell']}"
    )
    report = run(model, root)
    if not report.get("stable"):
        print("Epoch did not stabilize. Invitation not written.")
        print(f"See {root / 'artifacts' / 'epoch_report.json'}")
        return 2
    from onus.invite import write_invitation
    from onus.render import render

    notes = render(model, report, root)
    path = write_invitation(model, report, notes, root)
    print(f"stable epoch {report['epoch_index']}")
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
