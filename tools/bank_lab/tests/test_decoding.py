"""Tests of the field decoders on synthetic bytes."""

import struct

import numpy as np
import pytest
from bank_lab import vax
from bank_lab.verify import coverage, decode_field, type_width

VAX_ONE = 0x00004080       # +1.0 as a little-endian VAX F word
VAX_MINUS_ONE = 0x0000C080


def test_vax_decodes_known_values_and_flags():
    words = np.array([VAX_ONE, VAX_MINUS_ONE, 0, 0x8000, 0x0001, 0x0080], dtype=np.uint32)
    values, flags = vax.decode_f(words)
    assert values.tolist() == [1.0, -1.0, 0.0, 0.0, 0.0, 0.0]
    assert flags.tolist() == [vax.FLAG_VALID, vax.FLAG_VALID, vax.FLAG_ZERO, vax.FLAG_RESERVED,
                              vax.FLAG_DIRTY_ZERO, vax.FLAG_TINY]


def test_decode_field_types():
    entry = struct.pack("<IhH", VAX_ONE, -3, 7) + b"XBEAM   "
    data = np.frombuffer(entry * 2, dtype=np.uint8).reshape(2, -1)
    assert decode_field(data, 0, "f4").tolist() == [1.0, 1.0]
    assert decode_field(data, 4, "i2").tolist() == [-3, -3]
    assert decode_field(data, 6, "u2").tolist() == [7, 7]
    assert decode_field(data, 8, "ascii8").tolist() == ["XBEAM   "] * 2
    assert type_width("ascii8") == 8
    with pytest.raises(ValueError):
        decode_field(data, 0, "f8")


def test_coverage_reports_gaps_and_overlaps():
    fields = [{"offset": 0, "type": "i4"}, {"offset": 2, "type": "i2"}, {"offset": 8, "type": "f4"}]
    uncovered, overlaps = coverage(fields, 16)
    assert uncovered == [(4, 8), (12, 16)]
    assert overlaps == [(2, 4)]
