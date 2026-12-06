"""Checks of the record status and of strict reading (run with any file as JAZELLE_TEST_FILE).

The strict-reading tests patch a copy of the file: one byte of a gap word becomes 1, and
the PHVXOV count of another record drops by one, so its last PHVXOV bank is left unread.
"""

import shutil
import struct
from pathlib import Path

import jazelle
import pytest

N_EVENTS = 300
COMPLETE = {
    "unread_bytes": 0,
    "nonzero_skipped_bytes": 0,
    "first_nonzero_offset": -1,
    "complete": True,
}
N_CANDIDATE_EVENTS = 20
SEARCHED_BYTES = 4 * 1024 * 1024
"""Bytes at the start of the file in which the patched words are found."""
CONTEXT_BYTES = 32
"""Bytes of the record on each side of the gap word that locate it in the file."""
TOC_COUNTS = (
    "n_mcpart", "n_phpsum", "n_phchrg", "n_phklus", "n_phktrk", "n_phwic", "n_phwmc",
    "n_phcrid", "n_phpoint", "n_mcpnt", "n_phkmc1", "n_phkchrg", "n_phbm", "n_phevcl",
    "n_mcbeam", "n_phkelid", "n_phvxov",
)
"""The counts of the table of contents in stored order (src/PHMTOC.cpp); PHVXOV is last."""
HEADER_BYTES, HIT_BYTES = 16, 80


def _find_once(data, pattern):
    """Offset of the only occurrence of pattern in data, or None."""
    position = data.find(pattern)
    if position < 0 or data.find(pattern, position + 1) >= 0:
        return None
    return position


def _gap_word_patch(handle, index, data):
    """(file offset of the gap word, its offset in the data block), or None."""
    handle[index]
    start = {f["name"]: f for f in handle.getWalkReport()["families"]}["GAP_WORD"]["start"]
    block = bytes(handle.dumpBinary())
    pattern = block[start - CONTEXT_BYTES : start + 4 + CONTEXT_BYTES]
    position = _find_once(data, pattern)
    return None if position is None else (position + CONTEXT_BYTES, start)


def _toc_patch(handle, index, data):
    """(file offset of the PHVXOV count, bytes of the last PHVXOV bank), or None."""
    event = handle[index]
    if len(event.phvxov) == 0:
        return None
    counts = [getattr(handle.toc, name) for name in TOC_COUNTS]
    position = _find_once(data, struct.pack(f"<{len(counts)}i", *counts))
    if position is None:
        return None
    last_bank_bytes = HEADER_BYTES + HIT_BYTES * event.phvxov[len(event.phvxov) - 1].n_hits
    return position + 4 * (len(counts) - 1), last_bank_bytes


@pytest.fixture(scope="module")
def patched_file(jazelle_data_path, tmp_path_factory):
    """A patched copy of the file and what was patched; the copy is removed afterwards."""
    if jazelle_data_path.endswith(".gz"):
        pytest.skip("The patch needs an uncompressed file.")
    with open(jazelle_data_path, "rb") as source:
        data = source.read(SEARCHED_BYTES)
    gap = toc = None
    with jazelle.open(jazelle_data_path) as handle:
        for index in range(min(N_CANDIDATE_EVENTS, handle.getTotalEvents())):
            if gap is None:
                found = _gap_word_patch(handle, index, data)
                gap = None if found is None else (index, *found)
            elif toc is None:
                found = _toc_patch(handle, index, data)
                toc = None if found is None else (index, *found)
    if gap is None or toc is None:
        pytest.skip("No record whose words can be located in the file.")
    path = tmp_path_factory.mktemp("patched") / Path(jazelle_data_path).name
    shutil.copyfile(jazelle_data_path, path)
    with open(path, "r+b") as target:
        target.seek(gap[1])
        target.write(b"\x01")
        target.seek(toc[1])
        count = int.from_bytes(target.read(4), "little")
        target.seek(toc[1])
        target.write((count - 1).to_bytes(4, "little"))
    yield {"path": str(path), "gap_index": gap[0], "gap_offset": gap[2],
           "toc_index": toc[0], "unread_bytes": toc[2]}
    path.unlink()


def test_records_are_complete(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as handle:
        for index in range(min(N_EVENTS, handle.getTotalEvents())):
            assert handle[index].getRecordStatus() == COMPLETE


def test_status_reports_a_nonzero_skipped_byte(patched_file):
    with jazelle.open(patched_file["path"]) as handle:
        index = patched_file["gap_index"]
        expected = {"unread_bytes": 0, "nonzero_skipped_bytes": 1,
                    "first_nonzero_offset": patched_file["gap_offset"], "complete": False}
        assert handle[index].getRecordStatus() == expected
        assert handle.read_batch(index, 1)[0].getRecordStatus() == expected


def test_status_reports_unread_bytes(patched_file):
    with jazelle.open(patched_file["path"]) as handle:
        status = handle[patched_file["toc_index"]].getRecordStatus()
    assert status["unread_bytes"] == patched_file["unread_bytes"]
    assert status["nonzero_skipped_bytes"] == 0 and not status["complete"]


def test_strict_reading_raises_on_incomplete_records(patched_file):
    last_index = max(patched_file["gap_index"], patched_file["toc_index"])
    with jazelle.open(patched_file["path"], strict=True) as handle:
        assert handle.strict
        for index in (patched_file["gap_index"], patched_file["toc_index"]):
            with pytest.raises(RuntimeError, match="not read completely"):
                handle[index]
        with pytest.raises(RuntimeError, match="not read completely"):
            handle.read_batch(0, last_index + 1, num_threads=2)
        assert handle[last_index + 1].getRecordStatus() == COMPLETE
