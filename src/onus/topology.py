"""Names for the QVPIC geometry this Model uses.

Ring sizes and the ShellCube scales are software facts of qvpic ``RingConeChain``
and ``ShellCube``. This module does not reimplement them.
"""

from __future__ import annotations

RING_SIZES: tuple[int, ...] = (24, 21, 18, 15, 12, 9, 6, 3)
N_STRATA = len(RING_SIZES)
SHELL_INNER_SCALE = 1.0
SHELL_OUTER_SCALE = 3.0 ** 0.5

# Discovery grid. κ window is the OAM documentary range. ω_R is the QVPIC sweep band.
SEED = 20261225
KAPPAS: tuple[float, ...] = (0.80, 0.84, 0.86, 0.88, 0.90)
OMEGA_R: tuple[float, ...] = (0.0215, 0.0220, 0.0225, 0.0230, 0.0235)
OMEGA_L = 0.025
GAUGE_HORIZON = 256
LATE_WINDOW = 64
EPOCH_GAUGE_STEPS = 64
MAX_EPOCHS = 12
STABLE_STREAK = 3
COSINE_MIN = 0.98
DRIFT_MAX = 0.02
SHELL_BAND = 0.05
# Workbench exact payload match floors fidelity at 0.999 and this stack returns 1.0.
IDENTITY_FIDELITY_MIN = 0.999
FIBER_POINTS = 48


def exchange_rings(index: int, n_rings: int) -> tuple[int, int, int, int]:
    """Aaron ring, Onus ring, Onus charter ring, Suno ring.

    Inner cone: visitor rings, and the inner tip is Suno (closed catenoid).
    Outer cone: Onus rings, and the outer tip is the Onus charter (open helicoid).
    """
    if n_rings < 4 or n_rings % 2:
        raise ValueError(f"ring count must be an even number >= 4, got {n_rings}")
    n_inner = n_rings // 2
    suno = n_inner - 1
    aaron = index % suno
    charter = n_rings - 1
    onus = n_inner + (index % (n_inner - 1))
    return aaron, onus, charter, suno
