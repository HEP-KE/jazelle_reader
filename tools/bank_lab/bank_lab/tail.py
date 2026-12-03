"""Walker for the undecoded tail of a mini-DST record.

The reader decodes families up to PHKCHRG and then reads PHBM. This module
walks everything from the end of PHKCHRG to the end of the buffer under the
current structural hypothesis, so the hypothesis can be checked on every record
before any decoder is written::

    data: PHBM, PHEVCL, gap word, PHVXOV banks
    MC:   PHKMC1, PHBM, PHEVCL, MCBEAM, gap word, PHVXOV banks

Sizes come from :data:`bank_lab.config.TAIL_SIZES`. A PHVXOV bank is a 16-byte header
``[id, n_hits, link, n_hits]`` followed by ``n_hits`` entries.

Usage::

    python -m bank_lab.tail [--data-dir DIR ...] [--max-records N]
"""

from __future__ import annotations

import argparse
import struct
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import jazelle

from .census import file_kind, raw_files
from .config import MCBEAM_SIGNATURE, TAIL_SIZES, LabConfig, config_with


def tail_blocks(buffer: bytes, start: int, toc) -> dict[str, list[tuple[int, int, int]]]:
    """Locate every bank entry of the tail under the structural hypothesis.

    Parameters
    ----------
    buffer : bytes
        The record's full data buffer.
    start : int
        Offset where PHKCHRG ends.
    toc : jazelle PHMTOC
        Bank counts of the record.

    Returns
    -------
    dict
        Block name -> list of ``(offset, size, parent)`` per entry, with
        offsets absolute in ``buffer``. ``parent`` is the 0-based PHVXOV bank
        index for ``PHVXOV_HIT`` entries and -1 otherwise. Block names:
        ``PHKMC1_PASS1``, ``PHKMC1_PASS2``, ``PHBM``, ``PHEVCL``, ``MCBEAM``,
        ``GAP_WORD``, ``PHVXOV_HEADER``, ``PHVXOV_HIT``.
    """
    blocks: dict[str, list[tuple[int, int, int]]] = {name: [] for name in TAIL_SIZES}
    offset = start

    def take(name: str, count: int, parent: int = -1) -> None:
        nonlocal offset
        size = TAIL_SIZES[name]
        for _ in range(count):
            blocks[name].append((offset, size, parent))
            offset += size

    take("PHKMC1_PASS1", toc.n_phkmc1)
    take("PHKMC1_PASS2", toc.n_phkmc1)
    take("PHBM", toc.n_phbm)
    take("PHEVCL", toc.n_phevcl)
    take("MCBEAM", toc.n_mcbeam)
    take("GAP_WORD", 1)
    for bank in range(toc.n_phvxov):
        if offset + TAIL_SIZES["PHVXOV_HEADER"] > len(buffer):
            break
        n_hits = struct.unpack_from("<i", buffer, offset + 4)[0]
        take("PHVXOV_HEADER", 1, bank)
        take("PHVXOV_HIT", max(n_hits, 0), bank)
    return blocks


@dataclass
class TailWalk:
    """Outcome of walking one record's tail."""

    end: int
    closes: bool
    mcbeam_signature_ok: bool | None
    gap_word: int
    vxov_headers_consistent: bool
    vxov_ids_sequential: bool
    hits_per_bank: list[int] = field(default_factory=list)
    links: list[int] = field(default_factory=list)


def walk_tail(buffer: bytes, start: int, toc) -> TailWalk:
    """Walk a record's tail from the end of PHKCHRG under the hypothesis.

    Parameters
    ----------
    buffer : bytes
        The record's full data buffer.
    start : int
        Offset where PHKCHRG ends (the reader's PHBM start).
    toc : jazelle PHMTOC
        Bank counts of the record.
    """
    blocks = tail_blocks(buffer, start, toc)
    end = max(offset + size for entries in blocks.values() for offset, size, _ in entries)

    signature_ok = None
    if blocks["MCBEAM"]:
        mcbeam = blocks["MCBEAM"][0][0]
        signature_ok = buffer[mcbeam:mcbeam + len(MCBEAM_SIGNATURE)] == MCBEAM_SIGNATURE
    gap = blocks["GAP_WORD"][0][0]
    gap_word = struct.unpack_from("<i", buffer, gap)[0] if gap + 4 <= len(buffer) else -1

    headers = blocks["PHVXOV_HEADER"]
    consistent = len(headers) == max(toc.n_phvxov, 0)  # tail_blocks stops at a header past the end
    sequential = True
    hits_per_bank, links = [], []
    for bank, (offset, _, _) in enumerate(headers):
        bank_id, n_hits, link, n_hits_again = struct.unpack_from("<4i", buffer, offset)
        consistent &= n_hits == n_hits_again and n_hits >= 0
        sequential &= bank_id == bank + 1
        hits_per_bank.append(n_hits)
        links.append(link)

    return TailWalk(end=end, closes=end == len(buffer), mcbeam_signature_ok=signature_ok,
                    gap_word=gap_word, vxov_headers_consistent=consistent,
                    vxov_ids_sequential=sequential, hits_per_bank=hits_per_bank, links=links)


def run(config: LabConfig, max_records: int | None = None) -> dict[str, object]:
    """Walk the tail of every record and return summary statistics."""
    totals: Counter[str] = Counter()
    gap_words: Counter[int] = Counter()
    hits: Counter[int] = Counter()
    failures: list[tuple[str, int, str]] = []
    for file_path in raw_files(config.data_dirs):
        kind = file_kind(file_path)
        with jazelle.open(str(file_path)) as handle:
            n_records = handle.getTotalEvents()
            for index in range(n_records if max_records is None else min(n_records, max_records)):
                try:
                    handle.loadEventBuffer(index)
                except RuntimeError:
                    totals[f"{kind}:unreadable"] += 1
                    continue
                walk_report = handle.getWalkReport()
                families = {f["name"]: f for f in walk_report["families"]}
                if walk_report["error"] or "PHBM" not in families:
                    totals[f"{kind}:walk_failed"] += 1
                    continue
                buffer = handle.dumpBinary()
                walk = walk_tail(buffer, families["PHBM"]["start"], handle.toc)
                totals[f"{kind}:records"] += 1
                totals[f"{kind}:closes"] += walk.closes
                totals[f"{kind}:headers_ok"] += walk.vxov_headers_consistent
                totals[f"{kind}:ids_sequential"] += walk.vxov_ids_sequential
                if walk.mcbeam_signature_ok is not None:
                    totals[f"{kind}:mcbeam_records"] += 1
                    totals[f"{kind}:mcbeam_signature_ok"] += walk.mcbeam_signature_ok
                gap_words[walk.gap_word] += 1
                hits.update(walk.hits_per_bank)
                if not (walk.closes and walk.vxov_headers_consistent) and len(failures) < 20:
                    failures.append((file_path.name, index, f"end {walk.end} vs {len(buffer)}"))
    return {"totals": dict(totals), "gap_words": dict(gap_words.most_common(10)),
            "hits_per_bank": dict(sorted(hits.items())), "failures": failures}


def main(argv: list[str] | None = None) -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data-dir", action="append", type=Path,
                        help="raw file directory (repeatable); default: LabConfig.data_dirs")
    parser.add_argument("--max-records", type=int, default=None, help="records per file")
    args = parser.parse_args(argv)
    config = config_with(data_dirs=tuple(args.data_dir) if args.data_dir else None)
    summary = run(config, max_records=args.max_records)
    for key, value in summary.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
