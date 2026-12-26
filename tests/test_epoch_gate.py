"""The gate ignores hard-coded winding_stability."""

from __future__ import annotations

from onus.epoch import evaluate, walk
from onus.topology import exchange_rings


def _row(**overrides) -> dict:
    row = {
        "index": 1,
        "aaron_cosine": 1.0,
        "onus_cosine": 1.0,
        "charter_cosine": 1.0,
        "active_cubes": 4,
        "shell_differential_norm": 1.0,
        "braiding_phase": 0.5,
        "vortex_sync_global": 0.1,
        "late_burst_fraction": 0.0,
        "onus_burst_fraction": 0.0,
        "suno_cosine": 1.0,
        "suno_closed": True,
        "onus_open": True,
        "identity_fidelity": 1.0,
        "identity_match": True,
        "winding_stability": 0.0,
    }
    row.update(overrides)
    return row


def _previous() -> dict:
    return _row(index=0, braiding_phase=0.5, vortex_sync_global=0.1)


def test_winding_stability_alone_does_not_pass():
    row = {
        "index": 1,
        "aaron_cosine": 0.1,
        "onus_cosine": 0.1,
        "charter_cosine": 0.1,
        "active_cubes": 0,
        "shell_differential_norm": float("nan"),
        "braiding_phase": 9.0,
        "vortex_sync_global": 9.0,
        "late_burst_fraction": 0.4,
        "identity_fidelity": 0.0,
        "identity_match": False,
        "winding_stability": 1.0,
    }
    ok, reasons = evaluate(row, _previous(), shell_ref=1.0)
    assert not ok
    assert "winding_stability" not in reasons
    assert "aaron_cosine" in reasons
    assert "identity_fidelity" in reasons


def test_clean_row_passes_even_if_winding_stability_is_zero():
    ok, reasons = evaluate(_row(), _previous(), shell_ref=1.0)
    assert ok, reasons


def test_exchange_rings_keep_the_stalks_apart():
    for index in range(16):
        aaron, onus, charter, suno = exchange_rings(index, 16)
        assert 0 <= aaron <= 6
        assert suno == 7
        assert 8 <= onus <= 14
        assert charter == 15
        assert len({aaron, onus, charter, suno}) == 4


def test_onus_stays_shut_when_suno_is_not_closed():
    row = _row(suno_closed=False, onus_open=False, suno_cosine=0.5)
    ok, reasons = evaluate(row, _previous(), shell_ref=1.0)
    assert not ok
    assert "suno_closed" in reasons
    assert "suno_cosine" in reasons


def test_onus_burst_fails_the_gate_when_both_fidelities_hold():
    row = _row(onus_burst_fraction=0.25, late_burst_fraction=0.0)
    ok, reasons = evaluate(row, _previous(), shell_ref=1.0)
    assert not ok
    assert reasons == ["onus_burst_fraction"]


def test_three_consecutive_epochs_stabilize():
    rows = [
        _row(index=0),
        _row(index=1),
        _row(index=2),
        _row(index=3),
    ]
    annotated, stable, winning = walk(rows)
    assert stable
    assert winning == [1, 2, 3]
    assert annotated[0]["pass"] is False
    assert "no_previous" in annotated[0]["reasons"]
