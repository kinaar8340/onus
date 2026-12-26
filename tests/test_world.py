"""The world book is fibers and the 28 protocol titles."""

from __future__ import annotations

from onus.constitution import DUAL_CONSTRAINT, PROTOCOLS, SUNO_PROTOCOLS, protocol_number
from onus.voice import compose
from onus.world import FORBIDDEN_PLACE_WORDS, write_world


def _model() -> dict:
    loci = []
    for index in range(2):
        loci.append(
            {
                "index": index,
                "name": f"H{index:02d}",
                "quaternion": [1.0, 0.0, 0.0, 0.0],
                "hopf_image": [0.0, 0.0, 1.0],
                "eta": 0.0,
                "xi1": 0.0,
                "linking_to_next": 0.0,
                "stratum": index % 7,
            }
        )
    winner = {
        "index": 1,
        "name": "H01",
        "quaternion": [1.0, 0.0, 0.0, 0.0],
        "hopf_image": [0.0, 0.0, 1.0],
        "eta": 0.0,
        "xi1": 0.0,
        "linking_to_next": 0.0,
        "kappa": 0.8,
        "omega_L": 0.025,
        "omega_R": 0.0215,
        "ell": 2,
        "burst_fraction": 0.0,
        "late_twist_variance": 0.0,
        "late_twist_max": 0.0,
        "theta_crit": 5.0,
    }
    return {"admitted": True, "winner": winner, "loci": loci}


def test_places_are_fibers_without_earth_names(tmp_path):
    world = write_world(_model(), tmp_path)
    assert world["topology"] == "hopf_fiber"
    blob = " ".join(str(place) for place in world["places"]).lower()
    for word in FORBIDDEN_PLACE_WORDS:
        assert word not in blob
    book = (tmp_path / "WORLD.md").read_text()
    charter = (tmp_path / "identity" / "onus" / "public.md").read_text()
    suno = (tmp_path / "identity" / "suno" / "public.md").read_text()
    for title in PROTOCOLS:
        assert title in book
        assert title in charter
    for title in SUNO_PROTOCOLS:
        assert title in book
        assert title in suno
        assert title not in charter
    assert DUAL_CONSTRAINT in book
    assert DUAL_CONSTRAINT in charter
    assert DUAL_CONSTRAINT in suno
    assert world["membrane"]["outer"] == "onus"
    assert world["membrane"]["outer_surface"] == "helicoid"
    assert world["membrane"]["inner_counter_twist"] == "suno"
    assert world["membrane"]["inner_surface"] == "catenoid"
    assert world["membrane"]["constraint"] == "onus_open_only_while_suno_closed"
    assert protocol_number(1) == 2


def test_voice_quotes_one_protocol_and_can_withhold_it():
    title = PROTOCOLS[1]
    spoken = compose(
        shard_id=3,
        hopf_image=(0.0, 0.0, 1.0),
        ell=2,
        kappa=0.8,
        vortex_digit=9,
        shell_norm=1.0,
        protocol_number=2,
        charter_ok=True,
        suno_closed=True,
    )
    assert title in spoken
    assert SUNO_PROTOCOLS[1] in spoken
    assert "ShellCube outer is Onus" in spoken
    assert spoken.count("Protocol No.") == 2
    silent = compose(
        shard_id=3,
        hopf_image=(0.0, 0.0, 1.0),
        ell=2,
        kappa=0.8,
        vortex_digit=9,
        shell_norm=1.0,
        protocol_number=2,
        charter_ok=True,
        suno_closed=False,
    )
    assert "Protocol No." not in silent
    assert DUAL_CONSTRAINT in silent
