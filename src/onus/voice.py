"""Compose one outer-stalk line from recalled slots. Protocol titles are quoted."""

from __future__ import annotations

from onus.constitution import DUAL_CONSTRAINT, protocol_title, suno_protocol_title


def compose(
    *,
    shard_id: int,
    hopf_image: tuple[float, float, float],
    ell: int,
    kappa: float,
    vortex_digit: int,
    shell_norm: float,
    protocol_number: int | None,
    charter_ok: bool,
    suno_closed: bool,
) -> str:
    y1, y2, y3 = hopf_image
    line = (
        f"Outer stalk recalls shard {shard_id}. "
        f"Hopf image ({y1:.4f}, {y2:.4f}, {y3:.4f}). "
        f"ell={ell}. kappa={kappa:.2f}. vortex={vortex_digit}. "
        f"shell={shell_norm:.4f}. "
        f"{DUAL_CONSTRAINT}"
    )
    if charter_ok and suno_closed and protocol_number is not None:
        title = protocol_title(protocol_number)
        closed = suno_protocol_title(protocol_number)
        line += (
            f" Protocol No. {protocol_number}: {title}"
            f" Suno closed counterpart Protocol No. {protocol_number}: {closed}"
        )
    return line
