"""Discovery uses the library Hopf map and reprints the same winner."""

from __future__ import annotations

import numpy as np

from onus.discover import discover, hopf_image
from flux_hopf_lib.hopf.fibration import hopf_map
from flux_hopf_lib.quaternion.hurwitz import HURWITZ_UNITS


def test_hurwitz_images_lie_on_s2():
    for quaternion in HURWITZ_UNITS:
        image = np.asarray(hopf_image(quaternion))
        assert abs(np.linalg.norm(image) - 1.0) < 1e-9
        direct = hopf_map(*[np.array([float(v)]) for v in quaternion])
        assert np.allclose(image, [float(v[0]) for v in direct])


def test_discover_is_deterministic(tmp_path):
    first = discover(tmp_path / "a")
    second = discover(tmp_path / "b")
    assert first["admitted"] and second["admitted"]
    assert first["winner"] == second["winner"]
    assert first["winner"]["claim"] == "Model"
    assert first["hopf_convention"] == "classical"
    assert first["legacy_portal_map"] is False
    assert first["seed"] == 20261225


def test_module_does_not_define_a_hopf_formula():
    import onus.discover as discover_module

    assert discover_module.hopf_map.__module__ == "flux_hopf_lib.hopf.fibration"
