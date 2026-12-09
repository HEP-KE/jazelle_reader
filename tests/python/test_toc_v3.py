"""Checks of the version 3.0 table of contents (run with any file as JAZELLE_TEST_FILE).

Version 3.0 has the first 16 counts of version 4.0 and no count for PHVXOV. The tests
rewrite records of the test file in that layout: the PHVXOV count and the PHVXOV banks are
dropped, and the data block starts 4 bytes earlier. Every other family must read as before.
"""

import struct

import jazelle
import numpy as np
import pytest

N_EVENTS = 40
CONTINUES_NEXT = 1
"""Bit of the continuation word that marks a record continued in the next physical record."""
VERSION_3 = bytes.fromhex("40410000")
"""3.0 as a VAX F float, as stored."""
VERSION_2 = bytes.fromhex("00410000")
"""2.0 as a VAX F float, a version the reader does not read."""
COUNT_BYTES = 4
TOCSIZ, DATSIZ, TOCOFF2, TOCOFF3, DATOFF = 64, 68, 76, 80, 84
TOCOFF1 = 72
"""Offsets of record header fields from the start of the physical record."""
PHVXOV_FAMILIES = ("PHVXOV", "PHVXOVHIT")


def _leading_records(path, n_events):
    """The file header and control record, and the first n_events events held in one record each.

    Each event comes with its index in the file.
    """
    head, events = [], []
    index = -2
    with open(path, "rb") as handle:
        while len(events) < n_events:
            words = handle.read(8)
            if len(words) < 8:
                break
            length, _, _, continuation = struct.unpack("<hhhh", words)
            record = words + handle.read(length - 8)
            if continuation == 0:
                (head if index < 0 else events).append((index, record))
            if not continuation & CONTINUES_NEXT:
                index += 1
    return [record for _, record in head], events


def _as_version_3(record, phvxov_start):
    """The record with a version 3.0 table of contents and without its PHVXOV banks."""
    tocoff1, datoff = (struct.unpack_from("<i", record, offset)[0] for offset in (TOCOFF1, DATOFF))
    counts = record[tocoff1 + COUNT_BYTES : datoff - COUNT_BYTES]
    data = record[datoff : datoff + phvxov_start]
    out = bytearray(record[:tocoff1] + VERSION_3 + counts + data)
    struct.pack_into("<h", out, 0, len(out))
    for offset in (TOCSIZ, TOCOFF2, TOCOFF3, DATOFF):
        struct.pack_into("<i", out, offset, struct.unpack_from("<i", out, offset)[0] - COUNT_BYTES)
    struct.pack_into("<i", out, DATSIZ, phvxov_start)
    return bytes(out)


@pytest.fixture(scope="module")
def version_3_file(jazelle_data_path, tmp_path_factory):
    """A file of version 3.0 records made from the test file, and the indices of their events."""
    head, events = _leading_records(jazelle_data_path, N_EVENTS)
    records = []
    with jazelle.open(jazelle_data_path) as original:
        for index, record in events:
            original[index]
            families = {f["name"]: f for f in original.getWalkReport()["families"]}
            records.append(_as_version_3(record, families["PHVXOV"]["start"]))
    path = tmp_path_factory.mktemp("toc_v3") / "toc_v3.jazelle"
    path.write_bytes(b"".join(head + records))
    return str(path), [index for index, _ in events], head, records


def _without_phvxov(event):
    return {k: v for k, v in event.to_dict().items() if k not in PHVXOV_FAMILIES}


def test_version_3_records_read_like_the_originals(jazelle_data_path, version_3_file):
    path, indices, _, _ = version_3_file
    with jazelle.open(jazelle_data_path) as original, jazelle.open(path, strict=True) as f:
        assert f.getTotalEvents() == len(indices)
        for position, index in enumerate(indices):
            event, original_event = f[position], original[index]
            toc, original_toc = f.toc.to_dict(), original.toc.to_dict()
            assert toc.pop("version") == 3.0 and original_toc.pop("version") == 4.0
            assert toc.pop("n_phvxov") == 0
            original_toc.pop("n_phvxov")
            assert toc == original_toc
            assert len(f.dumpTocBytes()) == 68
            assert f.getDeclaredTocSize() == 100
            assert len(event.phvxov) == len(event.phvxovhit) == 0
            np.testing.assert_equal(_without_phvxov(event), _without_phvxov(original_event))


def test_unknown_version_raises(version_3_file, tmp_path):
    _, _, head, records = version_3_file
    first = bytearray(records[0])
    tocoff1 = struct.unpack_from("<i", first, TOCOFF1)[0]
    first[tocoff1 : tocoff1 + COUNT_BYTES] = VERSION_2
    path = tmp_path / "toc_v2.jazelle"
    path.write_bytes(b"".join(head + [bytes(first)]))
    with jazelle.open(str(path)) as f:
        with pytest.raises(RuntimeError, match="Unsupported PHMTOC version 2"):
            f[0]
