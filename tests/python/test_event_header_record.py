"""Checks of an event header that starts in the physical record after the record header.

When the record header fills its physical record, the event header opens the next one, and
usroff counts from the start of that record. The synthetic file needs no data: its first
event is split that way and its second keeps the event header after the record header.
"""

import struct

import jazelle

FILE_NAME = "WORK:SYNTHETIC"
HEADER_RECORD_BYTES = 176
"""Length of the file header record in the released files."""
NAME_BYTES = 80
RECORD_WORDS_BYTES = 8
"""The four 16-bit words that open every physical record."""
RECORD_HEADER_BYTES = 112
"""The record header that follows the record words."""
CONTINUES_NEXT, CONTINUES_PREVIOUS = 1, 2
"""Bits of the continuation word."""
WEIGHT = bytes.fromhex("80400000")
"""1.0 as a VAX F float, as stored."""
EVENTS = ((12345, 678, 3, 0x1234), (12345, 679, 1, 0x0042))
"""Run, event, event type and trigger word of the two events."""


def _physical_record(body, continuation=0):
    """A physical record: the four record words, then the body."""
    words = struct.pack("<hhhh", RECORD_WORDS_BYTES + len(body), 0, 0, continuation)
    return words + body


def _file_header_record():
    # Check word, byte-order flag, creation and modification times, modification count, name.
    body = b"JAZELLE " + struct.pack("<iqqi", 0, 0, 0, 0) + FILE_NAME.encode().ljust(NAME_BYTES)
    return _physical_record(body.ljust(HEADER_RECORD_BYTES - RECORD_WORDS_BYTES, b"\0"))


def _record_header(recno, usroff):
    """The record header of an event record whose only bank is the event header."""
    return struct.pack(
        "<4i8s2i8s8s8i8s8s4i",
        recno, 0, 0, 0, b"EVENT   ", 0, 0, b"STANDARD", b"JAZELLE ",
        0, 0, 32, 0, 0, 0, 0, 0,
        b"EVENT   ", b"IJEVHD  ", usroff, 0, 0, 0,
    )


def _event_header(run, event, evttype, trigger):
    """The 32-byte event header IEVENTH with a zero event time."""
    return struct.pack("<3iq", 0, run, event, 0) + WEIGHT + struct.pack("<2i", evttype, trigger)


def _synthetic_file(path):
    split, whole = EVENTS
    records = [
        _file_header_record(),
        _physical_record(bytes(184)),
        _physical_record(_record_header(2, RECORD_WORDS_BYTES), CONTINUES_NEXT),
        _physical_record(_event_header(*split), CONTINUES_PREVIOUS),
    ]
    usroff = RECORD_WORDS_BYTES + RECORD_HEADER_BYTES
    records.append(_physical_record(_record_header(3, usroff) + _event_header(*whole)))
    path.write_bytes(b"".join(records))
    return str(path)


def test_event_header_in_the_next_record(tmp_path):
    with jazelle.open(_synthetic_file(tmp_path / "split.jazelle")) as f:
        assert f.getTotalEvents() == len(EVENTS)
        for position, (run, event, evttype, trigger) in enumerate(EVENTS):
            header = f[position].ieventh
            assert (header.run, header.event, header.evttype, header.trigger) == (
                run, event, evttype, trigger,
            )
            assert header.weight == 1.0
