"""Checks of PHWMC and its pairs, PHWMCPAIR (run with an MC file as JAZELLE_TEST_FILE).

Each PHWMC bank is a 20-byte header followed by n_pairs pairs of 8 bytes. It attributes
the hits of one PHWIC cluster to MC particles.
"""

from collections import defaultdict

import jazelle
import numpy as np
import pytest

N_EVENTS = 300
HEADER_BYTES = 20
PAIR_BYTES = 8
PHWMC_KEYS = {"id", "word1", "phwic_id", "total_hits", "n_pairs"}
PAIR_KEYS = {"id", "phwmc_id", "contribution_code", "n_hits", "mcpart_id"}
CONTRIBUTION_CODES = {0, 1, 11}
NO_PARTICLE_CODE = 11


def _events(path):
    with jazelle.open(path) as handle:
        for index in range(min(N_EVENTS, handle.getTotalEvents())):
            yield handle, handle[index]


def _mc_events(path):
    with jazelle.open(path) as handle:
        if len(handle[0].mcpart) == 0:
            pytest.skip("JAZELLE_TEST_FILE is not a Monte Carlo file.")
    yield from _events(path)


def test_data_records_hold_no_phwmc(jazelle_data_path):
    for _, event in _events(jazelle_data_path):
        if len(event.mcpart):
            pytest.skip("JAZELLE_TEST_FILE is a Monte Carlo file.")
        assert len(event.phwmc) == len(event.phwmcpair) == 0


def test_banks_and_pairs_fill_their_block(jazelle_data_path):
    for handle, event in _mc_events(jazelle_data_path):
        block = {f["name"]: f for f in handle.getWalkReport()["families"]}["PHWMC"]
        assert len(event.phwmc) == block["count"] == handle.toc.n_phwmc
        assert block["end"] - block["start"] == (
            HEADER_BYTES * len(event.phwmc) + PAIR_BYTES * len(event.phwmcpair)
        )


def test_pairs_belong_to_their_bank(jazelle_data_path):
    seen_pairs = 0
    for _, event in _mc_events(jazelle_data_path):
        pairs = list(event.phwmcpair)
        seen_pairs += len(pairs)
        assert [pair.id for pair in pairs] == list(range(1, len(pairs) + 1))
        by_bank = defaultdict(list)
        for pair in pairs:
            by_bank[pair.phwmc_id].append(pair)
        for bank in event.phwmc:
            bank_pairs = by_bank.pop(bank.id, [])
            assert len(bank_pairs) == bank.n_pairs == bank.word1
            assert sum(pair.n_hits for pair in bank_pairs) == bank.total_hits
        assert not by_bank
    assert seen_pairs


def test_banks_link_their_phwic_cluster(jazelle_data_path):
    for _, event in _mc_events(jazelle_data_path):
        for bank in event.phwmc:
            assert bank.phwic_id == bank.id
            assert event.phwic.find(bank.phwic_id) is not None


def test_pair_codes(jazelle_data_path):
    for _, event in _mc_events(jazelle_data_path):
        for pair in event.phwmcpair:
            assert pair.contribution_code in CONTRIBUTION_CODES
            if pair.contribution_code == NO_PARTICLE_CODE:
                assert pair.mcpart_id == 0


def test_bulk_extract_matches_to_dict(jazelle_data_path):
    for _, event in _mc_events(jazelle_data_path):
        if len(event.phwmc) == 0:
            continue
        for family, keys in ((event.phwmc, PHWMC_KEYS), (event.phwmcpair, PAIR_KEYS)):
            columns = type(family[0]).bulk_extract(family)
            assert set(columns) == keys
            for index, bank in enumerate(family):
                assert {key: columns[key][index] for key in keys} == bank.to_dict()
        return
    pytest.fail("No PHWMC bank in the first events.")


def test_arrays_hold_banks_and_pairs(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as handle:
        if len(handle[0].mcpart) == 0:
            pytest.skip("JAZELLE_TEST_FILE is not a Monte Carlo file.")
        arrays = handle.to_arrays(0, N_EVENTS)
        events = [handle[index] for index in range(N_EVENTS)]
    assert set(arrays["PHWMC"].fields) == PHWMC_KEYS
    assert set(arrays["PHWMCPAIR"].fields) == PAIR_KEYS
    for index in (0, N_EVENTS // 2, N_EVENTS - 1):
        assert np.asarray(arrays["PHWMCPAIR"]["n_hits"][index]).tolist() == [
            pair.n_hits for pair in events[index].phwmcpair
        ]
