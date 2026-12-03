"""Shared test setup: the lab package on the import path and a builder of synthetic tails."""

import struct
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture
def tail_toc():
    """TOC counts of the tails that ``make_tail`` builds."""
    return SimpleNamespace(n_phkmc1=1, n_phbm=1, n_phevcl=1, n_mcbeam=1, n_phvxov=2)


@pytest.fixture
def make_tail():
    """Return a builder of tail bytes for ``tail_toc``.

    The builder takes the hit count of each PHVXOV bank, the value of the gap
    word and a number of bytes to cut from the end.
    """
    from bank_lab.config import MCBEAM_SIGNATURE, TAIL_SIZES

    def build(hits=(3, 1), gap_word=0, cut=0):
        head = bytes(TAIL_SIZES["PHKMC1_PASS1"] + TAIL_SIZES["PHKMC1_PASS2"] + TAIL_SIZES["PHBM"]
                     + TAIL_SIZES["PHEVCL"])
        mcbeam = MCBEAM_SIGNATURE + bytes(TAIL_SIZES["MCBEAM"] - len(MCBEAM_SIGNATURE))
        body = head + mcbeam + struct.pack("<i", gap_word)
        for bank, n_hits in enumerate(hits):
            body += struct.pack("<4i", bank + 1, n_hits, 10 + bank, n_hits) + bytes(80 * n_hits)
        return body[:len(body) - cut]

    return build
