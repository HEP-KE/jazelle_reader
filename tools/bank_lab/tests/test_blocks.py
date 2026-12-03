"""Tests of the slicing of sample rows into block entries."""

import struct

import numpy as np
import pandas as pd
from bank_lab.blocks import entries
from bank_lab.config import MCBEAM_SIGNATURE


def _sample_row(tail, n_phkchrg=2, pairs=(2, 1), cut_pair_bytes=0):
    phkchrg = bytes(range(16 * n_phkchrg + 4 * n_phkchrg))
    phwmc = b""
    for bank, n_pairs in enumerate(pairs):
        phwmc += struct.pack("<5i", bank + 1, n_pairs, 0, 0, n_pairs)
        phwmc += b"".join(struct.pack("<2i", bank, pair) for pair in range(n_pairs))
    phwmc = phwmc[:len(phwmc) - cut_pair_bytes]
    return {"file": "f", "kind": "mc", "index": 0, "run": 1, "event": 1, "tail": tail,
            "phkchrg_bytes": phkchrg, "phwmc_bytes": phwmc, "n_phkchrg": n_phkchrg,
            "n_phwmc": len(pairs), "n_phkmc1": 1, "n_phbm": 1, "n_phevcl": 1, "n_mcbeam": 1,
            "n_phvxov": 2}


def test_entries_split_the_phkchrg_passes(make_tail):
    sample = pd.DataFrame([_sample_row(make_tail())])
    pass2 = entries(sample, "PHKCHRG_PASS2")
    expected = np.frombuffer(bytes(range(40)), dtype=np.uint8)[32:40].reshape(2, 4)
    assert np.array_equal(pass2.data, expected)
    assert len(entries(sample, "PHKCHRG_PASS1").data) == 2


def test_entries_link_phwmc_pairs_to_their_header(make_tail):
    pairs = entries(pd.DataFrame([_sample_row(make_tail())]), "PHWMC_PAIR")
    assert pairs.keys["parent"].tolist() == [0, 0, 1]
    decoded = pairs.data.view("<i4")
    assert decoded.tolist() == [[0, 0], [0, 1], [1, 0]]
    assert pairs.n_skipped == 0


def test_entries_count_entries_past_the_buffer(make_tail):
    pairs = entries(pd.DataFrame([_sample_row(make_tail(), cut_pair_bytes=4)]), "PHWMC_PAIR")
    assert len(pairs.data) == 2
    assert pairs.n_skipped == 1


def test_entries_follow_the_tail_hypothesis(make_tail):
    sample = pd.DataFrame([_sample_row(make_tail())])
    hits = entries(sample, "PHVXOV_HIT")
    assert hits.keys["parent"].tolist() == [0, 0, 0, 1]
    mcbeam = entries(sample, "MCBEAM")
    assert bytes(mcbeam.data[0, :8]) == MCBEAM_SIGNATURE
