"""Build a stratified sample of records for field decoding.

Each row is one record: its keys, the TOC counts, the raw bytes of the tail
(from the end of PHKCHRG to the end of the buffer), the raw PHWMC and PHKCHRG
regions, and decoded context from the banks the reader already handles. Rows
are taken at evenly spaced indices in every file, so every run period and file
is represented.

Usage::

    python -m bank_lab.sample working|holdout [--data-dir DIR ...] [--holdout-dir DIR]
                                              [--sample-dir DIR]
"""

from __future__ import annotations

import argparse
from pathlib import Path

import jazelle
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from .census import file_kind, raw_files
from .config import (
    HOLDOUT_RECORDS_PER_DATA_FILE,
    HOLDOUT_RECORDS_PER_MC_FILE,
    RECORDS_PER_DATA_FILE,
    RECORDS_PER_MC_FILE,
    config_with,
)

SAMPLE_COUNT_FIELDS = ("n_mcpart", "n_phchrg", "n_phklus", "n_phwmc", "n_mcpnt", "n_phkmc1",
                       "n_phkchrg", "n_phbm", "n_phevcl", "n_mcbeam", "n_phvxov")
"""TOC counts copied into the sample, a subset of :data:`bank_lab.config.TOC_COUNT_FIELDS`."""
CONTEXT_FIELDS = {
    "mchead": ("ntot", "origin", "ipx", "ipy", "ipz"),
    "phpsum": ("id", "px", "py", "pz", "charge"),
    "phchrg": ("id", "charge", "hlxpar", "nhitv", "vxdhit", "imc", "bnorm", "b3norm"),
    "phklus": ("id", "eraw", "cth", "phi", "wcth", "wphi", "status", "elayer"),
    "mcpart": ("id", "ptype", "charge", "px", "py", "pz", "e", "parent_id", "origin"),
}
"""Decoded banks and attributes copied into the sample as per-record lists."""


def _plain(value: object) -> object:
    """Convert numpy scalars and arrays to plain Python for Arrow."""
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


def record_row(handle, file_path: Path, index: int) -> dict[str, object] | None:
    """Decode one record and return its sample row, or None if it is unusable."""
    try:
        event = handle[index]
    except RuntimeError:
        return None
    walk = handle.getWalkReport()
    extents = {f["name"]: f for f in walk["families"]}
    if walk["error"] or "PHBM" not in extents:
        return None
    buffer = handle.dumpBinary()
    toc = handle.toc
    tail_start = extents["PHKCHRG"]["end"]
    row: dict[str, object] = {
        "file": file_path.name, "kind": file_kind(file_path), "index": index,
        "run": event.ieventh.run, "event": event.ieventh.event,
        "evttype": event.ieventh.evttype, "trigger": event.ieventh.trigger,
        "tail": buffer[tail_start:],
        "phwmc_bytes": buffer[extents["PHWMC"]["start"]:extents["PHWMC"]["end"]],
        "phkchrg_bytes": buffer[extents["PHKCHRG"]["start"]:extents["PHKCHRG"]["end"]],
    }
    row.update({name: getattr(toc, name) for name in SAMPLE_COUNT_FIELDS})
    for family, attributes in CONTEXT_FIELDS.items():
        banks = list(getattr(event, family))
        for attribute in attributes:
            row[f"{family}_{attribute}"] = [_plain(getattr(b, attribute)) for b in banks]
    return row


def build(files: list[Path], per_data_file: int, per_mc_file: int) -> pa.Table:
    """Sample evenly spaced records from every data and MC file."""
    rows = []
    for file_path in files:
        kind = file_kind(file_path)
        if kind == "other":
            continue
        per_file = per_mc_file if kind == "mc" else per_data_file
        with jazelle.open(str(file_path)) as handle:
            n_records = handle.getTotalEvents()
            indices = np.unique(np.linspace(0, n_records - 1, min(per_file, n_records)).astype(int))
            kept = 0
            for index in indices:
                row = record_row(handle, file_path, int(index))
                if row is not None:
                    rows.append(row)
                    kept += 1
        print(f"{file_path.name}: {kept} of {len(indices)} records sampled "
              f"({len(indices) - kept} unreadable or not walked to PHBM)", flush=True)
    return pa.Table.from_pylist(rows)


def main(argv: list[str] | None = None) -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("name", choices=("working", "holdout"))
    parser.add_argument("--data-dir", action="append", type=Path,
                        help="raw file directory (repeatable); default: LabConfig.data_dirs")
    parser.add_argument("--holdout-dir", type=Path, help="default: LabConfig.holdout_dir")
    parser.add_argument("--sample-dir", type=Path, help="default: LabConfig.sample_dir")
    args = parser.parse_args(argv)
    config = config_with(data_dirs=tuple(args.data_dir) if args.data_dir else None,
                         holdout_dir=args.holdout_dir, sample_dir=args.sample_dir)
    if args.name == "working":
        table = build(raw_files(config.data_dirs), RECORDS_PER_DATA_FILE, RECORDS_PER_MC_FILE)
    else:
        table = build(raw_files((config.holdout_dir,)),
                      HOLDOUT_RECORDS_PER_DATA_FILE, HOLDOUT_RECORDS_PER_MC_FILE)
    config.sample_dir.mkdir(parents=True, exist_ok=True)
    out_path = config.sample_dir / f"{args.name}.parquet"
    pq.write_table(table, out_path)
    print(f"wrote {out_path}: {table.num_rows} records")


if __name__ == "__main__":
    main()
