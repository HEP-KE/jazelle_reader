"""Checks of PHWMC and its pairs, PHWMCPAIR (run with an MC file as JAZELLE_TEST_FILE).

Each PHWMC bank is a 20-byte header followed by word1 pair slots of 8 bytes, the first
n_pairs of them holding pairs. It attributes the hits of one PHWIC cluster to MC particles.
"""

import struct
from collections import defaultdict

import jazelle
import numpy as np
import pytest

from record_files import DATOFF, insert_data_bytes, single_record_events

N_EVENTS = 300
HEADER_BYTES = 20
PAIR_BYTES = 8
PHWMC_KEYS = {"id", "word1", "phwic_id", "total_hits", "n_pairs"}
PAIR_KEYS = {"id", "phwmc_id", "contribution_code", "n_hits", "mcpart_id"}
CONTRIBUTION_CODES = {0, 1, 11}
NO_PARTICLE_CODE = 11
WORD1, N_PAIRS = 4, 16
"""Offsets of the slot and pair counts in the PHWMC header."""
EMPTY_SLOTS = 2
N_SLOT_EVENTS = 10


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
            HEADER_BYTES * len(event.phwmc) + PAIR_BYTES * sum(b.word1 for b in event.phwmc)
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
            assert len(bank_pairs) == bank.n_pairs <= bank.word1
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


@pytest.fixture(scope="module")
def phwmc_records(jazelle_data_path):
    """Single-record events with PHWMC banks, and the data-block offset of each first bank."""
    head, events = single_record_events(jazelle_data_path, N_EVENTS)
    found = []
    with jazelle.open(jazelle_data_path) as handle:
        for index, record in events:
            if len(handle[index].phwmc):
                block = {f["name"]: f for f in handle.getWalkReport()["families"]}["PHWMC"]
                found.append((index, record, block["start"]))
            if len(found) == N_SLOT_EVENTS:
                break
    if not found:
        pytest.skip("No single-record event with PHWMC banks in the first events.")
    return head, found


def _with_empty_slots(record, bank_offset, n_empty):
    """The record with n_empty slots of zeros after the pairs of the PHWMC bank at bank_offset."""
    datoff = struct.unpack_from("<i", record, DATOFF)[0]
    n_pairs = struct.unpack_from("<i", record, datoff + bank_offset + N_PAIRS)[0]
    slots_end = bank_offset + HEADER_BYTES + PAIR_BYTES * n_pairs
    out = insert_data_bytes(record, slots_end, bytes(PAIR_BYTES * n_empty))
    struct.pack_into("<i", out, datoff + bank_offset + WORD1, n_pairs + n_empty)
    return out, datoff + slots_end


def _write(directory, head, records):
    path = directory / "phwmc.jazelle"
    path.write_bytes(b"".join(head + [bytes(record) for record in records]))
    return str(path)


def test_empty_pair_slots_are_skipped(jazelle_data_path, phwmc_records, tmp_path):
    head, found = phwmc_records
    records = [_with_empty_slots(record, start, EMPTY_SLOTS)[0] for _, record, start in found]
    with jazelle.open(jazelle_data_path) as original, jazelle.open(
        _write(tmp_path, head, records), strict=True
    ) as f:
        for position, (index, _, _) in enumerate(found):
            event, original_event = f[position].to_dict(), original[index].to_dict()
            banks, original_banks = event.pop("PHWMC"), original_event.pop("PHWMC")
            np.testing.assert_equal(event, original_event)
            first = f[position].phwmc[0]
            assert first.word1 == first.n_pairs + EMPTY_SLOTS
            original_banks["word1"] = np.asarray(original_banks["word1"]).copy()
            original_banks["word1"][0] += EMPTY_SLOTS
            np.testing.assert_equal(banks, original_banks)


def test_nonzero_empty_slot_makes_the_record_incomplete(phwmc_records, tmp_path):
    head, found = phwmc_records
    _, record, start = found[0]
    out, slot = _with_empty_slots(record, start, EMPTY_SLOTS)
    out[slot] = 1
    path = _write(tmp_path, head, [out])
    with jazelle.open(path, strict=True) as f:
        with pytest.raises(RuntimeError, match="skipped bytes not 0"):
            f[0]


def test_fewer_slots_than_pairs_raises(phwmc_records, tmp_path):
    head, found = phwmc_records
    _, record, start = found[0]
    out = bytearray(record)
    datoff = struct.unpack_from("<i", out, DATOFF)[0]
    n_pairs = struct.unpack_from("<i", out, datoff + start + N_PAIRS)[0]
    struct.pack_into("<i", out, datoff + start + WORD1, n_pairs - 1)
    with jazelle.open(_write(tmp_path, head, [out])) as f:
        with pytest.raises(RuntimeError, match="pairs in"):
            f[0]
