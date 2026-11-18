"""Physics checks of the decoded MCPART charge (run with an MC file as JAZELLE_TEST_FILE)."""

from collections import Counter

import jazelle
import pytest

N_EVENTS = 300
QUARK_CHARGE = {501: 2 / 3, 502: -1 / 3, 503: -1 / 3, 504: 2 / 3, 505: -1 / 3}
"""SLD ptype of u, d, s, c, b quarks (antiquarks carry the negative ptype)."""
ORIGIN_QUARK_PTYPE = {1: 501, 2: 502, 4: 503, 8: 504, 16: 505}
"""MCHEAD.origin bit of Z -> q qbar (MCHEAD::Origin) and the quark's ptype."""
MIN_TRACK_AGREEMENT = 0.95


def _mc_events(path):
    with jazelle.open(path) as handle:
        if handle[0].mchead[0].origin == 0 and len(handle[0].mcpart) == 0:
            pytest.skip("JAZELLE_TEST_FILE is not a Monte Carlo file.")
        for index in range(min(N_EVENTS, handle.getTotalEvents())):
            yield handle[index]


def test_quark_charges_follow_flavour(jazelle_data_path):
    seen = Counter()
    for event in _mc_events(jazelle_data_path):
        quarks = [p for p in event.mcpart if abs(p.ptype) in QUARK_CHARGE]
        for quark in quarks:
            sign = 1 if quark.ptype > 0 else -1
            assert quark.charge == pytest.approx(sign * QUARK_CHARGE[abs(quark.ptype)])
        origin = event.mchead[0].origin
        if origin in ORIGIN_QUARK_PTYPE and quarks:
            assert abs(quarks[0].ptype) == ORIGIN_QUARK_PTYPE[origin]
            seen[origin] += 1
    assert seen, "no primary quarks found"


def test_matched_track_charge_equals_truth_charge(jazelle_data_path):
    agree = total = 0
    for event in _mc_events(jazelle_data_path):
        for track in event.phchrg:
            if track.imc > 0:
                truth = event.mcpart.find(track.imc)
                if truth is not None and truth.charge != 0:
                    total += 1
                    agree += (truth.charge > 0) == (track.charge > 0)
    assert total > 0
    assert agree / total > MIN_TRACK_AGREEMENT
