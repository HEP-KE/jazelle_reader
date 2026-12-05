---
title: MCHEAD
summary: The generated event, one bank per record, filled with zeros in data.
---

MCHEAD opens the data block of every record. In MC it holds the number of final-state
particles of the generated event, a bit word of the generated process and the generated
interaction point; in data it is filled with zeros.

MCHEAD has no count in [PHMTOC](../../format/records.md#phmtoc): it is present once in
every record. Its interaction point is the same as that of [MCBEAM](mcbeam.md).

![Byte map of MCHEAD, 20 bytes.](../../figures/bank-mchead.svg)

<!-- generated:bank MCHEAD -->
| # | Offset | Type | Field | Meaning | Basis |
|---|---|---|---|---|---|
| 1 | +0 | int32 | `ntot` | Total number of final-state particles in the generated event | template |
| 2 | +4 | int32 | `origin` | Event-type bit word: the bit of the generated process is set (see bits); bit 0: UUBAR: u ubar event; bit 1: DDBAR: d dbar event; bit 2: SSBAR: s sbar event; bit 3: CCBAR: c cbar event; bit 4: BBBAR: b bbar event; bit 5: TTBAR: t tbar event; bit 6: EE: e+e- event; bit 7: MUMU: mu+mu- event; bit 8: TAUTAU: tau+tau- event; bit 12: TWOPHOT: two-photon event | template |
| 3 | +8 | VAX F float | `ipx` | Generated interaction point x (cm, detector frame) | template |
| 4 | +12 | VAX F float | `ipy` | Generated interaction point y (cm, detector frame) | template |
| 5 | +16 | VAX F float | `ipz` | Generated interaction point z (cm, detector frame) | template |

Table: Fields of MCHEAD.

Caveats:

- `ntot`: Usually several times the number of MCPART entries stored in the mini-DST, so it counts particles the mini-DST did not keep. What exactly it counts has not been checked.
- `origin`: The C++ header defines the template numbers as plain values, but the template calls them bits and the stored words have a single bit set (1, 2, 4, 8, 16), bit n matching the primary quark flavour 501+n. Read them as bit positions.
- `ipx`, `ipy`, `ipz`: The README of jazelle 0.4.0 calls them a primary-vertex momentum; they are a position, equal to MCBEAM ip_x, ip_y and ip_z.

<!-- /generated:bank MCHEAD -->
