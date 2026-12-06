"""Checks of PHEVCL, the event class and detector status (run with any file as JAZELLE_TEST_FILE).

PHEVCL follows PHBM in every record.
"""

import struct

import jazelle
import pytest

N_EVENTS = 500
PHEVCL_BYTES = 72
STORED_LAYOUT = (
    ("word_32", "<i", 32), ("word_36", "<i", 36), ("evtclass", "<I", 40),
    ("vxdstat", "<H", 56), ("cdcstat", "<H", 58), ("crdstat", "<H", 62),
    ("word_66", "<H", 66), ("word_68", "<H", 68), ("word_70", "<H", 70),
)
"""Field, little-endian format and byte offset of each word the reader returns."""
ZERO_SLOTS = ((0, 32), (44, 56), (60, 62), (64, 66))
"""Byte ranges that are 0 in every record and that the reader skips."""
UNUSED_EVTCLASS_BITS = 0xC4513EBF
"""evtclass bits that are never set."""
RANDOM_TRIGGER = 1 << 18
MC_EMPTY_EVTCLASS_BITS = 0xFFBF
"""Bits 0 to 15 except bit 6, never set in MC."""
MAX_TRACKS_FOR_WORD_36 = 63
WORD_36_WITH_TRACKS = 12
MIN_WORD_36_PASS = 0.999
"""Fraction of records in which word_36 is 12 exactly when the event has 1 to 63
charged tracks."""


def _events(path):
    with jazelle.open(path) as handle:
        is_mc = len(handle[0].mcpart) > 0
        for index in range(min(N_EVENTS, handle.getTotalEvents())):
            event = handle[index]
            yield handle, event, is_mc


def _class_words(path):
    return [(event.phevcl[0].to_dict(), event, is_mc) for _, event, is_mc in _events(path)]


def test_phevcl_follows_phbm(jazelle_data_path):
    for handle, event, _ in _events(jazelle_data_path):
        families = {f["name"]: f for f in handle.getWalkReport()["families"]}
        phevcl = families["PHEVCL"]
        assert len(event.phevcl) == phevcl["count"] == handle.toc.n_phevcl == 1
        assert phevcl["start"] == families["PHBM"]["end"]
        assert phevcl["end"] - phevcl["start"] == PHEVCL_BYTES


def test_fields_equal_the_stored_bytes(jazelle_data_path):
    for handle, event, _ in _events(jazelle_data_path):
        start = next(
            f["start"] for f in handle.getWalkReport()["families"] if f["name"] == "PHEVCL"
        )
        buffer = bytes(handle.dumpBinary())
        fields = event.phevcl[0].to_dict()
        for name, layout, offset in STORED_LAYOUT:
            assert fields[name] == struct.unpack_from(layout, buffer, start + offset)[0], name
        for begin, end in ZERO_SLOTS:
            assert buffer[start + begin : start + end] == bytes(end - begin)


def test_unused_event_class_bits_are_zero(jazelle_data_path):
    for fields, _, _ in _class_words(jazelle_data_path):
        assert fields["evtclass"] & UNUSED_EVTCLASS_BITS == 0


def test_word_36_follows_the_track_count(jazelle_data_path):
    records = _class_words(jazelle_data_path)
    agree = [
        (fields["word_36"] == WORD_36_WITH_TRACKS)
        == (1 <= len(event.phchrg) <= MAX_TRACKS_FOR_WORD_36)
        for fields, event, _ in records
    ]
    assert sum(agree) / len(agree) >= MIN_WORD_36_PASS
    for fields, event, _ in records:
        if 1 <= len(event.phchrg) <= MAX_TRACKS_FOR_WORD_36:
            assert fields["word_32"] == 0


def test_status_words_by_record_kind(jazelle_data_path):
    for fields, _, is_mc in _class_words(jazelle_data_path):
        if is_mc:
            assert fields["evtclass"] & RANDOM_TRIGGER
            assert fields["evtclass"] & MC_EMPTY_EVTCLASS_BITS == 0
            assert fields["word_66"] == fields["word_68"] == 0
        else:
            assert fields["vxdstat"] == fields["cdcstat"] == 0


def test_phevcl_in_the_arrays(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as handle:
        arrays = handle.to_arrays(start=0, count=10)
    assert set(arrays["PHEVCL"].fields) == {"id"} | {name for name, *_ in STORED_LAYOUT}
    assert all(len(entries) == 1 for entries in arrays["PHEVCL"])


@pytest.mark.parametrize("name", ["PHEVCL", "phevcl"])
def test_phevcl_by_name(jazelle_data_path, name):
    with jazelle.open(jazelle_data_path) as handle:
        assert len(handle[0].getFamily(name)) == 1
