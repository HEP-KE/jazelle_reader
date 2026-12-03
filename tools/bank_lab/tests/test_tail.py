"""Tests of the tail layout: block slicing and the record walk."""

import struct
from types import SimpleNamespace

from bank_lab.config import TAIL_SIZES
from bank_lab.tail import tail_blocks, walk_tail

GAP_WORD = 7


def test_tail_blocks_follow_hypothesis():
    toc = SimpleNamespace(n_phkmc1=2, n_phbm=1, n_phevcl=1, n_mcbeam=1, n_phvxov=2)
    header_a = struct.pack("<4i", 1, 3, 5, 3)
    header_b = struct.pack("<4i", 2, 1, 6, 1)
    head = (TAIL_SIZES["PHKMC1_PASS1"] + TAIL_SIZES["PHKMC1_PASS2"]) * 2 + TAIL_SIZES["PHBM"] \
        + TAIL_SIZES["PHEVCL"] + TAIL_SIZES["MCBEAM"] + TAIL_SIZES["GAP_WORD"]
    buffer = bytes(head) + header_a + bytes(3 * 80) + header_b + bytes(80)
    blocks = tail_blocks(buffer, 0, toc)
    assert [offset for offset, _, _ in blocks["PHKMC1_PASS2"]] == [40, 44]
    assert blocks["MCBEAM"][0][0] == 48 + 60 + 72
    assert [parent for _, _, parent in blocks["PHVXOV_HIT"]] == [0, 0, 0, 1]
    last_offset, last_size, _ = blocks["PHVXOV_HIT"][-1]
    assert last_offset + last_size == len(buffer)


def test_walk_tail_closes_and_reads_headers(make_tail, tail_toc):
    walk = walk_tail(make_tail(gap_word=GAP_WORD), 0, tail_toc)
    assert walk.closes
    assert walk.mcbeam_signature_ok
    assert walk.gap_word == GAP_WORD
    assert walk.vxov_headers_consistent and walk.vxov_ids_sequential
    assert walk.hits_per_bank == [3, 1]
    assert walk.links == [10, 11]


def test_walk_tail_flags_a_truncated_header(make_tail, tail_toc):
    buffer = make_tail(hits=(3,)) + struct.pack("<2i", 2, 1)
    walk = walk_tail(buffer, 0, tail_toc)
    assert not walk.vxov_headers_consistent
    assert not walk.closes
    assert walk.hits_per_bank == [3]


def test_walk_tail_flags_mismatched_hit_counts_and_short_buffers(make_tail, tail_toc):
    buffer = bytearray(make_tail())
    second_header = len(buffer) - 80 - 16
    struct.pack_into("<i", buffer, second_header + 12, 2)
    assert not walk_tail(bytes(buffer), 0, tail_toc).vxov_headers_consistent
    assert not walk_tail(make_tail(cut=4), 0, tail_toc).closes
