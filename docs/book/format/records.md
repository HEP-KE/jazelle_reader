---
title: Files and records
summary: Physical and logical records, the record header, the event header IEVENTH and the table of contents PHMTOC.
references:
  johnson1989jiohead: "T. Johnson and D. Sherden, *JIOHEAD: the first record of all Jazelle datasets*, version 3.00, SLD DUCS bank template (November 1989)."
  johnson1991jiohdr: "T. Johnson and D. Sherden, *JIOHDR: Jazelle IO header (one per open device)*, version 3.22, SLD DUCS bank template (July 1991)."
  johnson1988ijevhd: "T. Johnson and T. Burnett, *IJEVHD: segment header bank*, version 0.00, SLD DUCS bank template (May 1988)."
  johnson1990ieventh: "T. Johnson and G. Word, *IEVENTH: SLD event header*, version 0.10, SLD DUCS bank template (August 1990)."
  jazellehelp: "*Jazelle help library*, entries JZIORH (read Jazelle record header) and JIOWLO (write logical record to IO device), SLD online documentation."
  junk1995compress: "T. Junk, *The Compressed MiniDST*, SLD web documentation (December 1995), [web.archive.org copy](https://web.archive.org/web/20000417071834/http://www-sld.slac.stanford.edu:80/sldwww/compress.html)."
  vmsconcepts: "Compaq Computer Corporation, *OpenVMS Programming Concepts Manual*, OpenVMS V7.3, Sec. 27.1, *System Time Format*."
  vmsfiles: "*Guide to OpenVMS File Applications*, OpenVMS documentation (revision of July 2002), Sec. 2.1.2.2, *Variable-Length Record Format*."
---

A mini-DST file is a Jazelle dataset, the data-structure system SLD used for all its event
data. Each event is one logical record that holds a record header, an event header, a
table of counts and a packed block of banks.

## Physical and logical records

Jazelle stores events as **banks**: fixed-format records whose fields are defined by
templates in the collaboration's data dictionary. All banks of one type in an event form a
**family**, and every bank of a family has an integer **id**, unique within that family and
that event.

!!! definition "Family, bank and entry"
    A *family* is the set of banks of one type in one event, such as all reconstructed
    tracks (PHCHRG). A *bank*, or *entry*, is one member of a family: one track, one
    calorimeter cluster, one generated particle. The number of entries of a family varies
    from event to event and is recorded in the event's table of contents.

A file is a sequence of **physical records**, blocks of at most 32752 bytes. The JIOHEAD
template defines four 16-bit words at the start of a file's first record: the physical
record length, a reserved word, the logical record length and a continuation word
[@johnson1989jiohead]. The same four words open every physical record. In the mini-DST
files the logical record length is 0, and the reader ignores it.

A file copied from VMS as variable-length records has one more 16-bit word before each
physical record: the byte count of the VMS record, which equals the physical record length.
A record of odd length is followed by a pad byte [@vmsfiles]. The reader recognizes such a
file from its first record and skips the counts and the pad bytes.

A **logical record** is the unit a program sees, one event in a mini-DST, and it may be
split over several physical records. Bit 0 of the continuation word marks a segment that
continues in the next physical record and bit 1 a segment that continues the previous one,
so a record spread over three physical records carries the values 1, 3 and 2.

The first logical record of a file is a file header with the check word `JAZELLE`, a
byte-order flag, the creation and modification times, a modification count and the file
name [@johnson1989jiohead]. The second is an input/output control record, not an event,
and the reader skips it. Every later record is an event.

## The record header {: #record-header }

Every logical record opens with a header of 4-byte integers and 8-character names, 112
bytes after the four record words. Its offsets count from the start of the physical record,
so the header proper starts at byte 8 [@johnson1989jiohead]. For a mini-DST event it gives
the record type `EVENT`, the format `MINIDST` and two sizes:

- `tocsiz`, 104 bytes in version 4.0, the event header plus the table of contents;
- `datsiz`, the size of the data block.

The offsets `usroff`, `tocoff1` and `datoff` locate the event header, the table of contents
and the data block. When the record header fills its physical record, the event header
starts in the next one, and `usroff` counts from the start of that record. When the data
block does not fit after the table of contents, `datrec` is nonzero and the block starts in
a later physical record.
`JazelleFile.getRecordHeader()` returns these fields for the last record read. It needs
jazelle 0.5.0 or later.

![Byte map of the logical record header, with offsets from the start of the physical record.](../figures/bank-record-header.svg)

<!-- generated:bank RECORD_HEADER -->
| # | Offset | Type | Field | Meaning | Basis |
|---|---|---|---|---|---|
| 1 | +0 | int16 | `prlen` | Physical record length (bytes). | template |
| 2 | +2 | int16 | `prres` | Reserved. | template |
| 3 | +4 | int16 | `lrlen` | Logical record length. | template |
| 4 | +6 | 16 bits | `lrcnt` | Continuation bits: 1 continued on next physical record, 2 continued from previous. | template |
| 5 | +8 | int32 | `recno` | Logical record number within the file. | reader only |
| 6 | +12 | int32 | `t1` | not documented | not documented |
| 7 | +16 | int32 | `t2` | not documented | not documented |
| 8 | +20 | int32 | `target` | not documented | not documented |
| 9 | +24 | 8 characters | `recordType` | Record type name; EVENT for event records, EOF ends the file. | reader only |
| 10 | +32 | int32 | `p1` | not documented | not documented |
| 11 | +36 | int32 | `p2` | not documented | not documented |
| 12 | +40 | 8 characters | `format` | Record format name; MINIDST marks a compressed mini-DST record. | reader only |
| 13 | +48 | 8 characters | `context` | not documented | not documented |
| 14 | +56 | int32 | `tocrec` | not documented | not documented |
| 15 | +60 | int32 | `datrec` | Nonzero when the data block starts in a later physical record. | reader only |
| 16 | +64 | int32 | `tocsiz` | Declared size of the table-of-contents section (bytes). | reader only |
| 17 | +68 | int32 | `datsiz` | Size of the compressed data block (bytes). | reader only |
| 18 | +72 | int32 | `tocoff1` | Byte offset of the PHMTOC table of contents. | reader only |
| 19 | +76 | int32 | `tocoff2` | not documented | not documented |
| 20 | +80 | int32 | `tocoff3` | not documented | not documented |
| 21 | +84 | int32 | `datoff` | Byte offset where the data block starts in its physical record. | reader only |
| 22 | +88 | 8 characters | `segname` | Segment name; MINIDST in mini-DST event records. | reader only |
| 23 | +96 | 8 characters | `usrnam` | Name of the user-header bank at usroff; IJEVHD, the event header. | reader only |
| 24 | +104 | int32 | `usroff` | Byte offset of the user-header bank (the event header). | reader only |
| 25 | +108 | int32 | `lrecflgs` | not documented | not documented |
| 26 | +112 | int32 | `spare1` | Spare word, unused. | reader only |
| 27 | +116 | int32 | `spare2` | Spare word, unused. | reader only |

Table: Fields of the logical record header.

Caveats:

- `prlen`: The template documents these four words for a file's first record; they are found at the start of every physical record.
- `lrlen`: Holds 0 in the event records checked, and the reader ignores it.
- `recno`: The JIOHDR template [@johnson1991jiohdr] defines RECNO as the current logical record number of an open device, an in-memory field. The stored values count the file's logical records from 1.
- `t1`: Read with t2 as the high longword, it decodes as a VMS time that increases record by record within a file, plausibly the write time. Untested.
- `t2`: Constant over long stretches of a file; see t1.
- `recordType`: The reader tests only for EOF. EVENT is the value read in event records. The Jazelle help on JZIORH calls this word the record name [@jazellehelp].
- `p1`: Position and type fit the two application-defined parameters (PARAM) that the Jazelle help on JZIORH lists after the record name [@jazellehelp]; untested. Holds 1 in event records.
- `p2`: Second of the two PARAM words; see p1. Holds 1 in event records.
- `format`: The 1995 memo says Jazelle detects the compressed mini-DST format by itself but does not name this field [@junk1995compress].
- `context`: Holds JAZELLE in event records.
- `tocrec`: The physical-record position of the table of contents, inferred from the data: 0 when the event header follows the record header, and 2 when the record header fills its physical record and the event header and table of contents open the next one.
- `datrec`: The reader only tests it for nonzero. Its value grows with the data size like the number of physical records the block fills; inferred, not documented.
- `tocsiz`: Equals the 32-byte event header plus the 72-byte (version 4.0) or 68-byte (version 3.0) PHMTOC, so the section runs from usroff to the end of the table of contents.
- `tocoff2`: Equals the end of the PHMTOC in event records. The Jazelle routine JIOWLO writes up to three table-of-contents blocks, the second and third zero if unused [@jazellehelp], so this may locate an empty second block; untested.
- `tocoff3`: Equals tocoff2 in event records; possibly the empty third block, see tocoff2.
- `segname`: MINIDST is the value read in event records. The Jazelle help on JZIORH lists a segment name among the record-header contents [@jazellehelp], and the 1995 memo writes compressed records through an output segment list named MINIDST [@junk1995compress].
- `lrecflgs`: The name suggests logical-record flags; 0 in event records.

<!-- /generated:bank RECORD_HEADER -->

## The event header IEVENTH {: #ieventh }

The event header holds the run and event numbers, the time, the weight, the event type and
the trigger word [@johnson1990ieventh]. On disk it is stored, 32 bytes at `usroff`, in the
layout of the segment header IJEVHD, which carries the same fields after a pointer to the
header bank [@johnson1988ijevhd]. The event type separates recorded data (0) from Monte
Carlo truth (1), fast simulation (2), full GEANT simulation (3) and a fast swim with full
simulation (4). The time is a VMS system time, a 64-bit count of 100 ns intervals since
17 November 1858 [@vmsconcepts]. In MC records the run and event numbers are those of the
overlaid random-trigger event, as [MC records](mc-records.md) explains.

![Byte map of the 32-byte event header IEVENTH.](../figures/bank-ieventh.svg)

<!-- generated:bank IEVENTH -->
| # | Offset | Type | Field | Meaning | Basis |
|---|---|---|---|---|---|
| 1 | +0 | int32 | `header` | Pointer to the header bank in this segment, internal to Jazelle. | template |
| 2 | +4 | int32 | `run` | Run number. | template |
| 3 | +8 | int32 | `event` | Event number. | template |
| 4 | +12 | VAX date | `evttime` | Time when the event was created. | template |
| 5 | +20 | VAX F float | `weight` | Event weight (1.0 for real data). | template |
| 6 | +24 | int32 | `evttype` | Event type: 0 PHYSICS (real data), 1 TRUTH, 2 FASTMC, 3 SLOWMC (GEANT), 4 MIDMC. | template |
| 7 | +28 | int32 | `trigger` | Trigger mask of the event. | template |

Table: Fields of IEVENTH.

Caveats:

- `header`: Holds 0 in event records, so it carries no event information on disk.
- `run`: In MC it is the label of the overlaid random-trigger data event, shared by several MC records, so the MC (run, event) pair does not identify the event.
- `event`: In MC it is the overlaid random-trigger event's number; see run.
- `evttime`: The template gives no encoding. It is a VMS time read from the SLD online VAX clock, which kept US Pacific local time: within run 39803 the times go back from 03:01:34 to 02:05:07 on 26 October 1997, the night daylight saving time ended. The reader returns it in UTC ([The event header](../guide/reading.md#the-event-header)).
- `trigger`: Bit assignments are not documented (the template says TBA). In data, PHEVCL bits 18 (random), 23 (energy), 17 (luminosity Bhabha), 21 (track) and 19 (laser) follow trigger bits 0, 2, 3, 4 and 25. MC trigger words use another layout, with MC bit 18 in the role of data bit 2.

<!-- /generated:bank IEVENTH -->

## The table of contents PHMTOC {: #phmtoc }

The table of contents follows at `tocoff1`. In version 4.0 it holds a format version,
written as a VAX floating-point number, and 17 counts of 4 bytes, one per family, for 72
bytes in all. The older version 3.0 has 68 bytes and no count for the VXD3 hit banks. The
reader takes the size from the version, gives a version 3.0 record no PHVXOV banks, and
refuses any other version.

The counts are all the record says about its contents. Their order is not the order of the
families in the data block, which [the data block](event-record.md) gives, and three
compressed banks have no count: MCHEAD, present once in every record, MCPQRK, and PHEVNT,
which is not stored but rebuilt on reading [@junk1995compress]. The memo calls the table an
incomplete list of the compressed banks.

![Byte map of the table of contents PHMTOC, version 4.0.](../figures/bank-phmtoc.svg)

<!-- generated:bank PHMTOC -->
| # | Offset | Type | Field | Meaning | Basis |
|---|---|---|---|---|---|
| 1 | +0 | VAX F float | `version` | TOC format version (VAX F-float): 4.0 with 17 counts, 3.0 with 16. | memo |
| 2 | +4 | int32 | `n_mcpart` | Number of MCPART banks (generated particles); 0 in data. | reader only |
| 3 | +8 | int32 | `n_phpsum` | Number of PHPSUM banks (reconstructed particles). | reader only |
| 4 | +12 | int32 | `n_phchrg` | Number of PHCHRG banks (charged tracks). | reader only |
| 5 | +16 | int32 | `n_phklus` | Number of PHKLUS banks (calorimeter clusters). | reader only |
| 6 | +20 | int32 | `n_phktrk` | Number of PHKTRK banks; always 0. | reader only |
| 7 | +24 | int32 | `n_phwic` | Number of PHWIC banks (WIC muon-system entries). | reader only |
| 8 | +28 | int32 | `n_phwmc` | Number of PHWMC banks (MC truth of WIC muon-system clusters); 0 in data. | reader only |
| 9 | +32 | int32 | `n_phcrid` | Number of PHCRID banks (CRID particle identification). | reader only |
| 10 | +36 | int32 | `n_phpoint` | Number of PHPOINT banks (per-particle cross-references). | reader only |
| 11 | +40 | int32 | `n_mcpnt` | Number of MCPNT relations (reconstructed particles to MC particles); 0 in data. | reader only |
| 12 | +44 | int32 | `n_phkmc1` | Number of PHKMC1 relations (calorimeter clusters to MC particles); 0 in data. | reader only |
| 13 | +48 | int32 | `n_phkchrg` | Number of PHKCHRG relations (tracks to calorimeter clusters). | reader only |
| 14 | +52 | int32 | `n_phbm` | Number of PHBM banks; one per record. | reader only |
| 15 | +56 | int32 | `n_phevcl` | Number of PHEVCL banks; one per record. | reader only |
| 16 | +60 | int32 | `n_mcbeam` | Number of MCBEAM banks; one in MC, 0 in data. | reader only |
| 17 | +64 | int32 | `n_phkelid` | Number of PHKELID banks (calorimeter electron identification). | reader only |
| 18 | +68 | int32 | `n_phvxov` | Number of PHVXOV banks (VXD3 hit lists); version 4.0 only. | reader only |

Table: Fields of PHMTOC.

Caveats:

- `version`: The memo documents the version as the format switch; the values 4.0 and 3.0 are observed.
- `n_phktrk`: PHKTRK carries no bytes in these files. The 1995 memo records that PHKELID replaced PHKTRK in PHPOINT.

<!-- /generated:bank PHMTOC -->
