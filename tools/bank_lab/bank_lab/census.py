"""Census of every record in every raw mini-DST file.

For each record the census keeps the logical record header, the 17 TOC counts,
where the reader's family walk ends and how many bytes of the data buffer it
leaves undecoded. The tables drive the closure checks and the stratified
sampling of the lab.

Usage::

    python -m bank_lab.census [--data-dir DIR ...] [--census-dir DIR] [--overwrite]
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import jazelle
import pandas as pd

from .config import (
    DATA_FILE_MARKER,
    MC_FILE_MARKER,
    RECORD_HEADER_FIELDS,
    TOC_COUNT_FIELDS,
    LabConfig,
    config_with,
)

HASH_BLOCK_BYTES = 8 * 1024 * 1024


def file_sha256(file_path: Path) -> str:
    """Return the SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with open(file_path, "rb") as handle:
        while block := handle.read(HASH_BLOCK_BYTES):
            digest.update(block)
    return digest.hexdigest()


def census_file(file_path: Path) -> pd.DataFrame:
    """Walk every record of one file and tabulate its structure.

    Parameters
    ----------
    file_path : Path
        Raw mini-DST file.

    Returns
    -------
    pandas.DataFrame
        One row per record: ``index``, ``load_error`` (empty if the record
        loaded), the record header fields, ``toc_version``, the TOC counts,
        ``walk_end``, ``walk_error``, ``buffer_size`` and ``leftover`` (bytes
        after the walk end).
    """
    rows = []
    with jazelle.open(str(file_path)) as handle:
        for index in range(handle.getTotalEvents()):
            row: dict[str, object] = {"index": index, "load_error": ""}
            try:
                handle.loadEventBuffer(index)
            except RuntimeError as error:  # e.g. an older TOC layout
                row["load_error"] = str(error)
                rows.append(row)
                continue
            header = handle.getRecordHeader()
            row.update({name: header[name] for name in RECORD_HEADER_FIELDS})
            toc = handle.toc
            if toc is not None:
                row["toc_version"] = toc.version
                row.update({name: getattr(toc, name) for name in TOC_COUNT_FIELDS})
                walk = handle.getWalkReport()
                row["walk_end"] = walk["end_offset"]
                row["walk_error"] = walk["error"]
                row["buffer_size"] = walk["buffer_size"]
                row["leftover"] = walk["buffer_size"] - walk["end_offset"]
            rows.append(row)
    return pd.DataFrame(rows)


def raw_files(data_dirs: tuple[Path, ...]) -> list[Path]:
    """List the raw mini-DST files under the given directories, sorted."""
    files: list[Path] = []
    for data_dir in data_dirs:
        files.extend(p for p in data_dir.rglob("*") if p.is_file() and not p.name.startswith("."))
    return sorted(files)


def file_kind(file_path: Path) -> str:
    """Classify a raw file as 'mc', 'data' or 'other' from its name."""
    name = file_path.name
    if MC_FILE_MARKER in name:
        return "mc"
    return "data" if DATA_FILE_MARKER in name else "other"


def run(config: LabConfig, overwrite: bool = False) -> list[Path]:
    """Write one census table per raw file; return the table paths written."""
    config.census_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for file_path in raw_files(config.data_dirs):
        table_path = config.census_dir / f"{file_path.name}.parquet"
        if table_path.exists() and not overwrite:
            continue
        table = census_file(file_path)
        table.insert(0, "file", file_path.name)
        table.insert(1, "file_sha256", file_sha256(file_path))
        table.to_parquet(table_path, index=False)
        print(f"{file_path.name}: {len(table)} records, "
              f"{(table.get('leftover', pd.Series(dtype=int)) > 0).sum()} with leftover bytes")
        written.append(table_path)
    return written


def main(argv: list[str] | None = None) -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data-dir", action="append", type=Path,
                        help="raw file directory (repeatable); default: LabConfig.data_dirs")
    parser.add_argument("--census-dir", type=Path, help="default: LabConfig.census_dir")
    parser.add_argument("--overwrite", action="store_true", help="redo existing tables")
    args = parser.parse_args(argv)
    config = config_with(data_dirs=tuple(args.data_dir) if args.data_dir else None,
                         census_dir=args.census_dir)
    run(config, overwrite=args.overwrite)


if __name__ == "__main__":
    main()
