"""Checks of files copied from VMS as variable-length records.

Such a file puts a 2-byte count in front of each physical record and pads a record of odd
length to an even number of bytes. The synthetic files need no data. The copy of the start
of JAZELLE_TEST_FILE must read like the same records without the counts.
"""

import struct

import jazelle
import numpy as np
import pytest

FILE_NAME = "WORK:SYNTHETIC"
HEADER_RECORD_BYTES = 176
"""Length of the file header record in the released files."""
NAME_BYTES = 80
CONTINUES_NEXT, CONTINUES_PREVIOUS = 1, 2
"""Bits of the continuation word."""
N_EVENTS = 120


def _physical_record(body, continuation=0):
    """A physical record: the four record words, then the body."""
    return struct.pack("<hhhh", 8 + len(body), 0, 0, continuation) + body


def _file_header_record():
    # Check word, byte-order flag, creation and modification times, modification count, name.
    body = b"JAZELLE " + struct.pack("<iqqi", 0, 0, 0, 0) + FILE_NAME.encode().ljust(NAME_BYTES)
    return _physical_record(body.ljust(HEADER_RECORD_BYTES - 8, b"\0"))


def _synthetic_records():
    """A file header, a control record and two records, one split over two physical records.

    Three records have an odd length. The reader indexes records by their headers alone, so
    the bodies are placeholders.
    """
    return [
        _file_header_record(),
        _physical_record(bytes(183)),
        _physical_record(bytes(41)),
        _physical_record(bytes(57), CONTINUES_NEXT),
        _physical_record(bytes(64), CONTINUES_PREVIOUS),
    ]


def _with_vms_counts(records):
    """The records as VMS variable-length records."""
    return b"".join(
        struct.pack("<h", len(record)) + record + bytes(len(record) % 2) for record in records
    )


def _leading_records(path, n_events):
    """The physical records of the file header, the control record and n_events records."""
    records = []
    n_logical = -2
    with open(path, "rb") as handle:
        while n_logical < n_events:
            head = handle.read(8)
            if len(head) < 8:
                break
            length, _, _, continuation = struct.unpack("<hhhh", head)
            records.append(head + handle.read(length - 8))
            if not continuation & CONTINUES_NEXT:
                n_logical += 1
    return records


def _write(directory, name, data):
    path = directory / name
    path.write_bytes(data)
    return str(path)


def test_counted_file_reads_like_the_plain_file(tmp_path):
    records = _synthetic_records()
    plain = _write(tmp_path, "plain.jazelle", b"".join(records))
    counted = _write(tmp_path, "counted.jazelle", _with_vms_counts(records))
    with jazelle.open(plain) as plain_file, jazelle.open(counted) as counted_file:
        assert counted_file.fileName == plain_file.fileName == FILE_NAME
        assert counted_file.getTotalEvents() == plain_file.getTotalEvents() == 2


def test_wrong_count_raises(tmp_path):
    data = bytearray(_with_vms_counts(_synthetic_records()))
    # The third record's count, after the two counted records and their pad bytes.
    third = 2 + HEADER_RECORD_BYTES + 2 + 192
    data[third : third + 2] = struct.pack("<h", 50)
    with pytest.raises(RuntimeError, match="VMS record count 50"):
        with jazelle.open(_write(tmp_path, "counted.jazelle", bytes(data))) as f:
            f.getTotalEvents()


def test_counted_copy_returns_the_same_events(jazelle_data_path, tmp_path):
    records = _leading_records(jazelle_data_path, N_EVENTS)
    plain = _write(tmp_path, "plain.jazelle", b"".join(records))
    counted = _write(tmp_path, "counted.jazelle", _with_vms_counts(records))
    with jazelle.open(plain) as plain_file, jazelle.open(counted) as counted_file:
        assert counted_file.getTotalEvents() == plain_file.getTotalEvents() == N_EVENTS
        assert counted_file.fileName == plain_file.fileName
        # The slice reads in parallel, each thread with its own stream.
        for counted_event, plain_event in zip(counted_file[:], plain_file[:]):
            np.testing.assert_equal(counted_event.to_dict(), plain_event.to_dict())
        np.testing.assert_equal(
            counted_file[N_EVENTS - 1].to_dict(), plain_file[N_EVENTS - 1].to_dict()
        )
