---
title: The data block
summary: The order of the bank families in an event, the size of one entry of each, the record tail after PHKCHRG and how to inspect a record's layout.
references:
  junk1995compress: "T. Junk, *The Compressed MiniDST*, SLD web documentation (December 1995), [web.archive.org copy](https://web.archive.org/web/20000417071834/http://www-sld.slac.stanford.edu:80/sldwww/compress.html)."
  strauss1994mdst: "M. Strauss, *The SLD Mini-DST, Version 1.0*, SLD web documentation (March 1994), [web.archive.org copy](https://web.archive.org/web/20000119035549/http://www-sld.slac.stanford.edu:80/sldwww/mdst/mdst.html)."
  cheng2026aiready: "C. L. Cheng, S. Corrodi, T. J. Hobbs, A. S. Mete and B. Nachman, *An AI-ready, polarized electron-positron collision dataset*, Mach. Learn.: Sci. Technol. **7** (2026) 050602, [doi:10.1088/2632-2153/aea5d7](https://doi.org/10.1088/2632-2153/aea5d7)."
---

The families of an event follow each other in the data block back to back, without
delimiters and without bank headers. A reader finds a family only by adding up the sizes of
everything stored before it, so one wrong field width misaligns every family that follows
[@junk1995compress; @cheng2026aiready].

## Stream order {: #stream-order }

The data block holds nineteen blocks in a fixed order. MC records add five families of
simulation truth and relations; MCHEAD is present in data records as well, with zero
content. The number of entries of each family is a count in [PHMTOC](records.md#phmtoc),
and the size of one entry is fixed or, for a few families, read from the entry itself.

| # | Block | Entry size | Number of entries | Records | Read by jazelle 0.4.0 |
|---|---|---|---|---|---|
| 1 | [MCHEAD](../banks/truth/mchead.md) | 20 B | always one | data and MC | yes |
| 2 | [MCPART](../banks/truth/mcpart.md) | 36 or 40 B | `n_mcpart` | MC | yes |
| 3 | [PHPSUM](../banks/reconstruction/phpsum.md) | 4 + 32 B | `n_phpsum` | data and MC | yes |
| 4 | [PHCHRG](../banks/reconstruction/phchrg.md) | 4 + 236 B | `n_phchrg` | data and MC | yes |
| 5 | [PHKLUS](../banks/reconstruction/phklus.md) | 4 + 96 B | `n_phklus` | data and MC | yes |
| 6 | [PHWIC](../banks/reconstruction/phwic.md) | 4 + 140 B | `n_phwic` | data and MC | yes |
| 7 | [PHCRID](../banks/reconstruction/phcrid.md) | 24, 56 or 88 B | `n_phcrid` | data and MC | yes |
| 8 | PHKTRK | 0 B | always 0 | none | yes |
| 9 | [PHKELID](../banks/reconstruction/phkelid.md) | 96 B | `n_phkelid` | data and MC | yes |
| 10 | [PHPOINT](../banks/reconstruction/phpoint.md) | 4 + 4 ceil(k/2) B | `n_phpoint` | data and MC | yes |
| 11 | [PHWMC](../banks/truth/phwmc.md) | 20 + 8k B | `n_phwmc` | MC | yes |
| 12 | [MCPNT](../banks/truth/mcpnt.md) | 16 + 4 B | `n_mcpnt` | MC | yes |
| 13 | [PHKCHRG](../banks/reconstruction/phkchrg.md) | 16 + 4 B | `n_phkchrg` | data and MC | yes |
| 14 | [PHKMC1](../banks/truth/phkmc1.md) | 20 + 4 B | `n_phkmc1` | MC | no |
| 15 | [PHBM](../banks/event/phbm.md) | 60 B | `n_phbm`, one | data and MC | yes, wrongly in MC |
| 16 | [PHEVCL](../banks/event/phevcl.md) | 72 B | `n_phevcl`, one | data and MC | no |
| 17 | [MCBEAM](../banks/truth/mcbeam.md) | 76 B | `n_mcbeam`, one | MC | no |
| 18 | [gap word](#gap-word) | 4 B | always one | data and MC | no |
| 19 | [PHVXOV](../banks/reconstruction/phvxov.md) | 16 + 80k B | `n_phvxov` | data and MC | no |

Table: The blocks of the data block in stream order. In a size 4 + n B the 4 bytes are the word that holds the id; the two terms of a relation table (MCPNT, PHKCHRG, PHKMC1) are its pass-1 and pass-2 rows; k is the number of set mask bits (PHPOINT), of pairs (PHWMC) or of hits (PHVXOV).

The counts in PHMTOC come in another order, so PHKELID, the ninth block on disk, is the
sixteenth count. Every record holds exactly one PHBM and one PHEVCL, an MC record holds one
MCBEAM and a data record none. PHKTRK, the electron-identification bank of the 1994
mini-DST with one entry per charged track [@strauss1994mdst], was replaced by PHKELID as a
PHPOINT pointer [@junk1995compress], and its count is 0 in every readable record.

## The record tail {: #tail }

jazelle 0.4.0 stops after PHBM. The bytes after PHKCHRG were decoded from the data, and
their structure is the same in every record:

| Records | Blocks after PHKCHRG |
|---|---|
| data | PHBM (60 B), PHEVCL (72 B), the gap word (4 B), the PHVXOV banks |
| MC | PHKMC1 (24 B per relation), PHBM (60 B), PHEVCL (72 B), MCBEAM (76 B), the gap word (4 B), the PHVXOV banks |

Each PHVXOV bank is a 16-byte header followed by 80 bytes per hit, mostly three hits, one
per VXD3 layer. With this layout the walk ends exactly at `datsiz`, the size the record
header declares, in all 919,189 readable records of the released files.

The **gap word** follows PHEVCL in data and MCBEAM in MC, before the PHVXOV banks. It is 0
in every record, present also when there are no PHVXOV banks, and the last word of every
record with the older table of contents, version 3.0, which has no PHVXOV. It is therefore
a word of the older format: a reserved word or, untested, the count of a block that is
always empty.
{: #gap-word }

<!-- generated:bank GAP_WORD -->
| # | Offset | Type | Field | Meaning | Basis |
|---|---|---|---|---|---|
| 1 | +0 | uint32 | `reserved_end_word` | reserved word, always 0, that closes a TOC v3.0 record; in TOC v4.0 the PHVXOV banks follow it | plausible |

Table: The word after PHEVCL in data and after MCBEAM in MC.

Caveats:

- `reserved_end_word`: An untested candidate from the archived documents is the count (0 or 1) of MCPQRK, a compressed bank without a count in PHMTOC.

<!-- /generated:bank GAP_WORD -->

Because jazelle 0.4.0 and earlier skip PHKMC1 in MC records, they read the MC PHBM from the
bytes where PHKMC1 begins. The [known issues](../guide/known-issues.md#mc-phbm) list the
effects.

## Compression {: #compression }

The compressed format, described in a memo of December 1995, was written to make the
mini-DSTs fit on disk and read faster. Before compression an MC event took 40 kB and 100 ms
to read on a VAX 4000. The compressor stores MC events in about half and data events in
about three quarters of their former size, and reading became about five times faster
[@junk1995compress]. The uncompressed mini-DST it replaced was defined in 1994 with targets
of about 10 kB per data event and 20 kB per MC event [@strauss1994mdst].

The compressor keeps every family of a record but only some entries of three of them,
MCPART, PHKLUS and PHKMC1. [Ids, pointers and relation tables](relations.md) explains how
the kept entries are found.

## Inspecting a record {: #walk-report }

`JazelleFile.getWalkReport()` returns the byte extent of each family the reader decoded in
the last record read, in stream order with its count, together with the offset where the
walk stopped and the size of the data block. `getBankFamilyOffsets()` takes its offsets
from the same walk, and `getRecordHeader()` returns the [record header](records.md#record-header).
Both calls are newer than jazelle 0.4.0, so they need a
[build from source](../development/building.md).

```python
import jazelle

f = jazelle.JazelleFile("qf1065.qf1065.5nrec97v18_mdst_1.7b1.jazelle")
f.nextRecord(jazelle.JazelleEvent())
report = f.getWalkReport()
report["families"][-3:]
# [{'name': 'PHBM', 'start': 14416, 'end': 14476, 'count': 1},
#  {'name': 'PHEVCL', 'start': 14476, 'end': 14548, 'count': 1},
#  {'name': 'MCBEAM', 'start': 14548, 'end': 14548, 'count': 0}]
report["end_offset"], report["buffer_size"]
# (14548, 18968)
f.getRecordHeader()["datsiz"]
# 18968
```

In this 1997 data record the reader stops at byte 14548. The remaining 4420 bytes hold
the gap word and the PHVXOV banks.
