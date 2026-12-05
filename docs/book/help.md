---
title: Help
summary: Conventions of the field tables, how to cite the reader and the data, and where to report a problem.
---

## Field tables {: #field-tables }

A field table lists the fields of one bank in the order they are stored. The byte map
above it draws one box per field, numbered as in the table where the name does not fit,
and coloured by the basis of the field's meaning.

| Column | Meaning |
|---|---|
| # | Position of the field in the bank. |
| Offset | Byte offset from the start of the entry, written `+n`, after the separate id word where there is one. For a bank of several blocks, such as the two passes of a relation table, the block comes first. For the record header the offset counts from the start of the physical record. |
| Type | How the bytes are read (see below). |
| Field | Name of the field. |
| Python | The keys under which the reader returns the field, or "not read". The column appears only where the reader's names differ from the field names. |
| Meaning | What the field holds, followed by the meaning of each bit or group of bits of a packed word. |
| Basis | Where the meaning comes from, or how strongly the data support it (see below). |

The caveats under a table qualify the meanings of the fields they name. For a bank decoded
from the data, a collapsible box under the table gives the evidence for each field, from
the field specs of the bank lab in
[`tools/bank_lab/specs`](https://github.com/HEP-KE/jazelle_reader/tree/main/tools/bank_lab/specs).

### Types {: #types }

| Type | Bytes | Encoding |
|---|---|---|
| int16, int32 | 2, 4 | Signed little-endian integer. |
| uint16, uint32 | 2, 4 | Unsigned little-endian integer. |
| 16 bits, 32 bits | 2, 4 | A word of separate flags; bit 0 is the least significant. |
| VAX F float | 4 | VAX F_floating number, converted to IEEE single precision ([numbers on disk](format/numbers.md#vax-f)). |
| VAX date | 8 | VMS system time, 100 ns intervals since 17 November 1858 ([numbers on disk](format/numbers.md#vax-date)). |
| 8 characters | 8 | ASCII name padded with spaces. |

An array is written `n x T`, n values of type T, and an array whose length varies names
its count after the type, as in `int16, one per set mask bit`.

### Basis {: #basis }

Fields whose layout and meaning were [decoded from the data](decoding/method.md) carry a
label for the strength of the evidence:

| Label | The data show |
|---|---|
| confirmed | The type fits, and at least one physics check independent of the field's own definition beats a shuffled null on files kept out of the decoding. |
| plausible | The type and range fit, and a consistency check holds: an exact identity, a count relation or a constant value. |
| unknown | Only the type is established. |

Agreement with a template or a memo is noted but never raises a label. A word that is
always zero tests no type, so its label often means only that the word is always zero.

Other fields are marked by where their meaning is documented:

| Basis | The meaning comes from |
|---|---|
| template | an SLD data-dictionary template of the bank, dated 1988 to 1996 |
| memo | the 1995 memo on the compressed mini-DST |
| reader only | the reader's own code, with no archived source |
| not documented | nowhere; only the position and type are known |

Templates are dated hints: several banks on disk differ from their templates, so a
template meaning is not proof.

## Data and MC records {: #data-mc }

"Data" means recorded events and "MC" simulated ones. Both use the same format, and MC
records add the families of the simulation truth ([MC records](format/mc-records.md)).
Where a table says a field is 0 in data or in MC, it was found so in every readable
record of the released files.

## Citing {: #citing }

Please cite the dataset paper and the Zenodo record when you use the data, and the
reader when you use the software:

- C. L. Cheng, S. Corrodi, T. J. Hobbs, A. S. Mete and B. Nachman, *An AI-ready, polarized
  electron-positron collision dataset*, Mach. Learn.: Sci. Technol. **7** (2026) 050602,
  [doi:10.1088/2632-2153/aea5d7](https://doi.org/10.1088/2632-2153/aea5d7).
- *SLD reconstructed mini-DSTs from the 1996-1998 SLC runs and documentation corpus*,
  Zenodo, [doi:10.5281/zenodo.19925959](https://doi.org/10.5281/zenodo.19925959) (all
  versions).
- C. L. Cheng, *jazelle_reader: a modern Python reader for SLD Jazelle files*,
  [github.com/HEP-KE/jazelle_reader](https://github.com/HEP-KE/jazelle_reader).

## Reporting a problem {: #issues }

Report errors in the reader or on this site, and questions about the format, as
[GitHub issues](https://github.com/HEP-KE/jazelle_reader/issues). Each page also has a link
to edit its source.
