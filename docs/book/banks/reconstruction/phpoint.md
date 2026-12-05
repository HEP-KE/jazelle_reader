---
title: PHPOINT
summary: For each particle, the ids of its PHPSUM, PHCHRG, PHKLUS, PHKELID, PHWIC and PHCRID entries.
references:
  junk1995compress: "T. Junk, *The Compressed MiniDST*, SLD web documentation (December 1995), [web.archive.org copy](https://web.archive.org/web/20000417071834/http://www-sld.slac.stanford.edu:80/sldwww/compress.html)."
---

PHPOINT ties the pieces of one particle together. It has one entry per PHPSUM particle,
holding the ids of the particle's PHPSUM, PHCRID, PHCHRG, PHKLUS, PHKELID and PHWIC entries
where they exist.

A mask in the high half of the first word says which ids follow, one 16-bit id per set bit,
in the order of the bits, and the entry is padded to a multiple of 4 bytes
[@junk1995compress]. The PHPSUM id is stored only when it differs from the PHPOINT id. The
reader returns an id of 0 for a pointer that is not stored.

Where a track and a cluster belong to one particle, the pairing follows the track-cluster
relation table [PHKCHRG](phkchrg.md): the cluster goes to the track of its relation with
the largest match probability, without exception in the 228,286 relations checked.

![Byte map of a PHPOINT entry: a word with the id and the mask, then one 16-bit pointer per set mask bit.](../../figures/bank-phpoint.svg)

<!-- generated:bank PHPOINT -->
| # | Offset | Type | Field | Python | Meaning | Basis |
|---|---|---|---|---|---|---|
| 1 | +0 | uint32 | `header` | `id` | PHPOINT id (bits 0-15) and mask of stored pointers (bits 16-31); bits 0-15: id; bits 16-31: mask | memo |
| 2 | +4 | int16, one per set mask bit | `pointers` | `phpsum_id`, `phcrid_id`, `phchrg_id`, `phklus_id`, `phkelid_id`, `phwic_id` | 16-bit bank ids of the linked entries, stored only for set mask bits; bit 0: PHPSUM id, and when clear the PHPSUM id equals the PHPOINT id; bit 1: PHCRID: CRID (Cherenkov) entry; bit 2: PHCHRG: charged-track entry; bit 3: PHKLUS: calorimeter-cluster entry; bit 4: PHKELID: electron-identification (calorimeter hypothesis) entry; bit 5: PHWIC: muon-system (WIC) entry | memo |

Table: Fields of PHPOINT.

Caveats:

- `header`: The memo says the id and the pointer mask share one word but gives no bit positions. The split at bit 16 is the reader's (PHPOINT.cpp).
- `pointers`: The mask-bit assignments in the table are the reader's, and their order differs from the template's pointer order. The memo says the PHPSUM pointer is omitted when the PHPSUM id equals the PHPOINT id, flagged by one bit, and that zero pointers are not stored. A data check supports bits 2 and 3: under this order every charged PHPSUM entry has a PHCHRG pointer and every neutral one a PHKLUS pointer. Bits 1, 4 and 5 are not checked.

<!-- /generated:bank PHPOINT -->
