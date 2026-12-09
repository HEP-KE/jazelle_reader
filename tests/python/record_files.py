"""Helpers that take records from a Jazelle file to build test files from them."""

import struct

CONTINUES_NEXT = 1
"""Bit of the continuation word that marks a record continued in the next physical record."""
RECLEN = 0
DATSIZ, DATOFF = 68, 84
"""Offsets of record header fields from the start of the physical record."""


def single_record_events(path, n_events):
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


def insert_data_bytes(record, data_offset, inserted):
    """The record with bytes inserted at an offset of its data block, sizes updated."""
    datoff = struct.unpack_from("<i", record, DATOFF)[0]
    position = datoff + data_offset
    out = bytearray(record[:position] + inserted + record[position:])
    struct.pack_into("<h", out, RECLEN, len(out))
    struct.pack_into("<i", out, DATSIZ, struct.unpack_from("<i", out, DATSIZ)[0] + len(inserted))
    return out
