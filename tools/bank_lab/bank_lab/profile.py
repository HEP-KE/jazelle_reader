"""Assumption-free profile of every word in a block.

For each 4-byte word of a block the profile reports how its bits look under
every plausible reading: VAX F-float (with validity flags), int32, two int16
halves and ASCII, plus how constant the word is within a record, a run and a
file. The profile is the starting point for a layout hypothesis and does not
use any template.

Usage::

    python -m bank_lab.profile BLOCK [--kind data|mc] [--sample-dir DIR] [--out PATH]
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from . import vax
from .blocks import BLOCK_SIZES, Entries, entries, load_sample, run_key, words
from .config import MIN_FRACTION_FOR_LABEL, RECORD_KINDS, config_with

PRINTABLE = (32, 126)


def _constancy(values: np.ndarray, groups: pd.Series) -> float:
    """Fraction of groups (with >1 entry) in which the value never changes."""
    frame = pd.DataFrame({"v": values, "g": groups.to_numpy()})
    sizes = frame.groupby("g")["v"].size()
    multi = sizes[sizes > 1].index
    if len(multi) == 0:
        return float("nan")
    return float((frame[frame.g.isin(multi)].groupby("g")["v"].nunique() == 1).mean())


def _label(row: dict[str, object]) -> str:
    """Short reading of a word, from the profile numbers."""
    def number(key: str) -> float:
        return float(row[key])  # type: ignore[arg-type]

    if number("zero") == 1.0:
        return "always 0"
    if number("n_unique") == 1:
        return f"constant {row['top']}"
    if number("ascii") >= MIN_FRACTION_FOR_LABEL:
        return "ascii"
    nonzero = 1.0 - number("zero")
    if nonzero and number("valid_f") / nonzero >= MIN_FRACTION_FOR_LABEL:
        return "VAX float"
    if number("int_small") >= MIN_FRACTION_FOR_LABEL:
        return "small int"
    if number("halves_small") >= MIN_FRACTION_FOR_LABEL:
        return "2 x small int16"
    return "bits / mixed"


def profile(ent: Entries) -> pd.DataFrame:
    """Profile every 4-byte word of a block; one row per word offset."""
    rows = []
    record = ent.keys["row"]
    run = run_key(ent.keys)
    file = ent.keys["file"]
    for offset in range(0, ent.data.shape[1] - 3, 4):
        w = words(ent.data, offset)
        values, flags = vax.decode_f(w)
        lo = words(ent.data, offset, 2)
        hi = words(ent.data, offset + 2, 2)
        raw = ent.data[:, offset:offset + 4]
        uniques, counts = np.unique(w, return_counts=True)
        top = uniques[np.argsort(-counts)[:3]]
        valid = flags == vax.FLAG_VALID
        row: dict[str, object] = {
            "offset": offset,
            "zero": float(np.mean(w == 0)),
            "valid_f": float(np.mean(valid)),
            "f_min": float(values[valid].min()) if valid.any() else np.nan,
            "f_med": float(np.median(values[valid])) if valid.any() else np.nan,
            "f_max": float(values[valid].max()) if valid.any() else np.nan,
            "i32_min": int(w.min()) if len(w) else 0,
            "i32_max": int(w.max()) if len(w) else 0,
            "n_unique": len(uniques),
            "top": ", ".join(str(int(t)) for t in top),
            "int_small": float(np.mean(np.abs(w) < 65536)),
            "lo16": f"{int(lo.min())}..{int(lo.max())}" if len(lo) else "",
            "hi16": f"{int(hi.min())}..{int(hi.max())}" if len(hi) else "",
            "halves_small": float(np.mean((np.abs(lo) < 4096) & (np.abs(hi) < 4096))),
            "ascii": float(np.mean(np.all((raw >= PRINTABLE[0]) & (raw <= PRINTABLE[1]), axis=1))),
            "const_record": _constancy(w, record),
            "const_run": _constancy(w, run),
            "const_file": _constancy(w, file),
        }
        row["reading"] = _label(row)
        rows.append(row)
    return pd.DataFrame(rows)


def to_markdown(table: pd.DataFrame, title: str) -> str:
    """Format a profile as a markdown table."""
    columns = ["offset", "reading", "zero", "valid_f", "f_min", "f_med", "f_max", "i32_min",
               "i32_max", "n_unique", "top", "lo16", "hi16", "const_record", "const_run",
               "const_file"]
    formatted = table[columns].copy()
    for column in ("zero", "valid_f", "const_record", "const_run", "const_file"):
        formatted[column] = formatted[column].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
    for column in ("f_min", "f_med", "f_max"):
        formatted[column] = formatted[column].map(lambda x: "" if pd.isna(x) else f"{x:.6g}")
    return f"## {title}\n\n" + formatted.to_markdown(index=False) + "\n"


def main(argv: list[str] | None = None) -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("block", choices=sorted(BLOCK_SIZES))
    parser.add_argument("--sample", default="working", choices=("working",),
                        help="profiles use the working sample only")
    parser.add_argument("--kind", choices=RECORD_KINDS)
    parser.add_argument("--sample-dir", type=Path, help="default: LabConfig.sample_dir")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    config = config_with(sample_dir=args.sample_dir)
    ent = entries(load_sample(args.sample, config, families=()), args.block, args.kind)
    skipped = f", {ent.n_skipped} past the record end left out" if ent.n_skipped else ""
    title = f"{args.block} ({args.kind or 'all'}, {len(ent.data)} entries{skipped}, {ent.data.shape[1]} bytes)"
    text = to_markdown(profile(ent), title)
    if args.out:
        args.out.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
