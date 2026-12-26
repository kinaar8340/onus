"""Print the stable epoch for a visitor. Does not recompute it."""

from __future__ import annotations

from onus.discover import load_model
from onus.epoch import load_report
from onus.paths import artifacts_dir, repo_root


def summary() -> str:
    root = repo_root()
    model = load_model(root)
    report = load_report(root)
    if not report.get("stable"):
        return "Onus has no stable epoch. Read artifacts/epoch_report.json."
    winner = model["winner"]
    last = report["passing_rows"][-1]
    art = artifacts_dir(root)
    lines = [
        f"Onus epoch {report['epoch_index']}  claim=Model",
        f"kappa={winner['kappa']:.2f}  ell={winner['ell']}",
        f"aaron_cosine={last['aaron_cosine']:.4f}  onus_cosine={last['onus_cosine']:.4f}  suno_cosine={last['suno_cosine']:.4f}",
        f"suno_closed={last['suno_closed']}  onus_open={last['onus_open']}  onus_burst={last['onus_burst_fraction']}",
        f"braiding_phase={last['braiding_phase']:.6f}",
        f"fibers={art / 'onus_fibers.html'}",
        f"transcript={art / 'transcript.jsonl'}",
        f"world={root / 'WORLD.md'}",
        f"invitation={root / 'INVITATION.md'}",
    ]
    return "\n".join(lines)


def main() -> None:
    print(summary())


if __name__ == "__main__":
    main()
