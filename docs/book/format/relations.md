---
title: Ids, pointers and relation tables
summary: How each family stores its own ids, how banks point to each other, why entries must be found by id, and how two-pass relation tables are joined.
references:
  junk1995compress: "T. Junk, *The Compressed MiniDST*, SLD web documentation (December 1995), [web.archive.org copy](https://web.archive.org/web/20000417071834/http://www-sld.slac.stanford.edu:80/sldwww/compress.html)."
  issue50: "jazelle_reader issue 50, *Which MCPART, PHKLUS and PHKMC1 entries does the mini-DST compressor drop?* (2026), [github.com/HEP-KE/jazelle_reader/issues/50](https://github.com/HEP-KE/jazelle_reader/issues/50)."
---

Banks refer to each other through their ids. In memory, Jazelle turned the ids into
pointers; on disk they stay ids, so every link in a mini-DST is resolved by looking an id up
in the family it names.

## Own ids {: #own-ids }

A bank's own id is stored in one of five ways:

| Families | Where the id is |
|---|---|
| PHPSUM, PHCHRG, PHKLUS, PHWIC | a separate 4-byte word before each entry |
| PHCRID, PHKELID, PHPOINT | the low 16 bits of the entry's first word |
| MCPART | packed with the parent's id and the charge into one word of the entry |
| MCPNT, PHKCHRG, PHKMC1 | the high 16 bits of the first word of each row, in both passes |
| PHWMC, PHVXOV | the first 4-byte word of the header |

MCHEAD, PHBM, PHEVCL and MCBEAM, present at most once in a record, store no id. PHKTRK holds
no entry in any readable record, so its id layout is not known.

## Pointers {: #pointers }

A **pointer** from one bank to another is the other bank's id, usually a 16-bit integer.
Because the record holds ids, a bank that is pointed to must exist when the record is
written, and Jazelle sometimes deletes a bank that points to a deleted one, as it does for
MCPART [@junk1995compress]. [MC records](mc-records.md#truth) explains what this means for
the simulation truth.

PHPOINT ties the pieces of one reconstructed particle together. A mask in its first word
says which pointers are stored, and one 16-bit id follows for every set bit
[@junk1995compress]. Bits 0 to 5 of the mask stand for PHPSUM, PHCRID, PHCHRG, PHKLUS,
PHKELID and PHWIC, and a clear PHPSUM bit means that the PHPSUM entry has the PHPOINT's own
id.

## Ids are names, not positions {: #kept-ids }

The compressor keeps every family of a record but only some entries of three of them,
MCPART, PHKLUS and PHKMC1. The entries it keeps carry their ids from the full DST, so the
gaps in the numbering show what was removed. About a fifth of the simulated particles and a
quarter of the calorimeter clusters survive, in recorded data as in MC, while the tracks, the
reconstructed particles and the muon-system tracks are kept whole.

| Family | MC | Data |
|---|---|---|
| MCPART | 19.8% | |
| PHKLUS | 26.7% | 22.0% |
| PHKMC1 | 69.4% | |
| PHCHRG, PHPSUM, PHWIC | 100% | 100% |

Table: Share of ids kept in a record: the number of stored entries divided by the highest id, summed over the first 2,000 readable records of one 1996 MC file and one 1997 data file. For PHKMC1 the ids are the relation ids [@issue50].

Every entry must therefore be found by its id, never by its index in the family. Which
entries were kept, and by what rule, is not documented. The compressor's source would
settle it but is not available [@issue50].

## Relation tables {: #relation-tables }

A many-to-many link is a **relation table**. The compressor writes it in two passes
[@junk1995compress]: first one row per relation with the first key and the payload, then
one row per relation with the second key, each row also carrying the relation's own id.

!!! definition "Two-pass relation table"
    A family of relations between two other families A and B, stored as *n* rows of
    (A id, own id, payload) followed by *n* rows of (B id, own id). A relation is the pair
    of rows, one from each pass, that share an own id.

| Table | Links | Pass-1 row | Pass-2 row |
|---|---|---|---|
| MCPNT | generated particles (MCPART) to reconstructed particles (PHPOINT) | 16 B | 4 B |
| PHKCHRG | tracks (PHCHRG) to calorimeter clusters (PHKLUS) | 16 B | 4 B |
| PHKMC1 | generated particles (MCPART) to calorimeter clusters (PHKLUS) | 20 B | 4 B |

The two passes are stored in different orders, so they must be joined on the relation id,
never by position.
