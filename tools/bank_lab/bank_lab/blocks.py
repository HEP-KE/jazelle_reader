"""Slice bank entries out of a sample into byte matrices.

A *block* is one fixed-size entry type: for example every MCBEAM entry (76
bytes) or every PHVXOV hit (80 bytes). :func:`entries` returns the bytes of all
entries of one block in a sample as an ``(n_entries, size)`` uint8 matrix,
with keys that tie each entry back to its record, its position in the record
and, for child entries, its parent entry.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from .config import OTHER_BLOCK_SIZES, TAIL_SIZES, LabConfig
from .tail import tail_blocks

TAIL_BLOCKS = tuple(TAIL_SIZES)
PARENT_BLOCK = {"PHVXOV_HIT": "PHVXOV_HEADER", "PHWMC_PAIR": "PHWMC_HEADER"}
BLOCK_SIZES = {**TAIL_SIZES, **OTHER_BLOCK_SIZES}


@dataclass
class Entries:
    """All entries of one block in a sample."""

    block: str
    data: np.ndarray       # (n_entries, size) uint8
    keys: pd.DataFrame     # row, entry, parent, file, kind, run, event, index
    n_skipped: int = 0     # entries that run past their record's bytes, left out of data


BASE_COLUMNS = ("file", "kind", "index", "run", "event", "evttype", "trigger", "tail",
                "phwmc_bytes", "phkchrg_bytes")
"""Columns every analysis needs: record keys and the raw bytes (plus all n_* counts)."""
CONTEXT_FAMILIES = ("mchead", "phpsum", "phchrg", "phklus", "mcpart")
"""Families whose decoded per-record lists are stored as ``<family>_<attribute>`` columns."""


def load_sample(name: str, config: LabConfig | None = None,
                families: tuple[str, ...] | None = None) -> pd.DataFrame:
    """Load a sample built by :mod:`bank_lab.sample`.

    Parameters
    ----------
    name : str
        Sample name, ``'working'`` or ``'holdout'``.
    config : LabConfig, optional
        Lab locations.
    families : tuple of str, optional
        Context families to load (a subset of :data:`CONTEXT_FAMILIES`). The
        default loads every column (about 2.6 GB for the working sample);
        ``()`` loads only keys, counts and raw bytes.
    """
    config = config or LabConfig()
    path = config.sample_dir / f"{name}.parquet"
    if families is None:
        return pd.read_parquet(path)
    names = pq.ParquetFile(path).schema_arrow.names
    columns = [c for c in names if c in BASE_COLUMNS or c.startswith("n_")
               or any(c.startswith(f"{family}_") for family in families)]
    return pd.read_parquet(path, columns=columns)


def _record_spans(row: pd.Series, block: str) -> list[tuple[bytes, int, int, int]]:
    """Return ``(source bytes, offset, size, parent)`` for each entry of a block in one record."""
    if block in TAIL_BLOCKS:
        counts = SimpleNamespace(**{name: int(row[name]) for name in (
            "n_phkmc1", "n_phbm", "n_phevcl", "n_mcbeam", "n_phvxov")})
        tail = row["tail"]
        return [(tail, off, size, parent) for off, size, parent in tail_blocks(tail, 0, counts)[block]]
    if block.startswith("PHKCHRG"):
        source, n = row["phkchrg_bytes"], int(row["n_phkchrg"])
        if block == "PHKCHRG_PASS1":
            return [(source, 16 * i, 16, -1) for i in range(n)]
        return [(source, 16 * n + 4 * i, 4, -1) for i in range(n)]
    source, n = row["phwmc_bytes"], int(row["n_phwmc"])
    spans, offset = [], 0
    for bank in range(n):
        n_pairs = struct.unpack_from("<i", source, offset + 16)[0]
        if block == "PHWMC_HEADER":
            spans.append((source, offset, 20, -1))
        offset += 20
        for _ in range(max(n_pairs, 0)):
            if block == "PHWMC_PAIR":
                spans.append((source, offset, 8, bank))
            offset += 8
    return spans


def entries(sample: pd.DataFrame, block: str, kind: str | None = None) -> Entries:
    """Collect every entry of ``block`` in ``sample``.

    Parameters
    ----------
    sample : pandas.DataFrame
        A sample from :func:`load_sample`.
    block : str
        Block name, a key of :data:`BLOCK_SIZES`.
    kind : {'data', 'mc'}, optional
        Restrict to records of one kind.
    """
    size = BLOCK_SIZES[block]
    rows = sample if kind is None else sample[sample["kind"] == kind]
    chunks, keys = [], []
    n_skipped = 0
    for row_index, row in rows.iterrows():
        for entry, (source, offset, entry_size, parent) in enumerate(_record_spans(row, block)):
            chunk = source[offset:offset + entry_size]
            if len(chunk) != size:
                n_skipped += 1
                continue
            chunks.append(np.frombuffer(chunk, dtype=np.uint8))
            keys.append((row_index, entry, parent, row["file"], row["kind"], row["run"],
                         row["event"], row["index"]))
    data = np.vstack(chunks) if chunks else np.zeros((0, size), dtype=np.uint8)
    key_frame = pd.DataFrame(keys, columns=["row", "entry", "parent", "file", "kind", "run",
                                            "event", "index"])
    return Entries(block=block, data=data, keys=key_frame, n_skipped=n_skipped)


def run_key(keys: pd.DataFrame) -> pd.Series:
    """Run of each entry, as ``file:run`` so that equal run numbers in different files differ."""
    return keys["file"] + ":" + keys["run"].astype(str)


def words(data: np.ndarray, offset: int, width: int = 4, signed: bool = True) -> np.ndarray:
    """Little-endian integers at ``offset`` of every entry (width 2 or 4 bytes)."""
    dtype = {(2, True): "<i2", (2, False): "<u2", (4, True): "<i4", (4, False): "<u4"}[(width, signed)]
    return np.ascontiguousarray(data[:, offset:offset + width]).view(dtype).ravel()
