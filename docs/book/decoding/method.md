---
title: Method
summary: How the structure of the record tail and the meanings of its fields were decided from the data, how the field specs test them, and how to replay the checks.
references:
  cheng2026aiready: "C. L. Cheng, S. Corrodi, T. J. Hobbs, A. S. Mete and B. Nachman, *An AI-ready, polarized electron-positron collision dataset*, Mach. Learn.: Sci. Technol. **7** (2026) 050602, [doi:10.1088/2632-2153/aea5d7](https://doi.org/10.1088/2632-2153/aea5d7)."
---

The bank families after PHKCHRG, and the two relation banks whose field names were
provisional, were decoded from the data alone. Archived templates and memos suggested
names and types to test, but none of them decided a layout or raised a label.

The templates that survive were last revised between 1988 and 1996, and the banks the
reader already decodes show how far the files drifted from them: PHPSUM lost a pointer,
MCPART reordered its fields and made the energy optional, the bits of the PHPOINT mask
follow another order than the pointers of its template, and the PHEVCL template describes
30 bytes of a 72-byte bank.
The work therefore separates two questions. The **structure**, the order and size of every
block, is decided by deterministic walks over every record. The **meaning** of each field
is tested against the physics the detector and the generator must obey.

## Structure {: #structure }

A **census** walks every record of every file and records the record header, the version
and counts of the table of contents, where the reader's walk ends and how many bytes
remain after it. A walker then steps over a hypothesised order of blocks, each sized by
its count in [PHMTOC](../format/records.md#phmtoc) and, for the PHVXOV hits, by the hit
count in each bank's header. A hypothesis is accepted only if every record ends exactly at
`datsiz`, the size its header declares. With PHKMC1, PHBM, PHEVCL, MCBEAM, a 4-byte word
and the PHVXOV banks in that order, all 919,189 readable records close
([the record tail](../format/event-record.md#tail)).

Closure fixes the entry size of a block whose count varies independently of the others,
but only the total of blocks that always occur together. Three further tests split those
totals:

- **Start signatures.** A block that begins with known content marks its own start: every
  MCBEAM begins with the text `XBEAM` and three spaces, 72 bytes after PHEVCL starts.
- **Anchors.** Fields already validated by physics stay fixed while others move. The data
  PHBM energy, interaction point and polarization reproduce the published measurements,
  among them the left-right asymmetry [@cheng2026aiready], so a layout that changed them
  was rejected and PHBM keeps its 60 bytes.
- **Two-pass rows.** The 24 bytes of a PHKMC1 relation split into rows of 20 and 4 bytes,
  the [two-pass layout](../format/relations.md#relation-tables) of the other relation
  tables.

The structure also explains a fault of jazelle 0.4.0 and earlier. In MC records their PHBM
energy error equals the energy of the first PHKMC1 relation, because they start PHBM where
PHKMC1 starts ([known issues](../guide/known-issues.md#mc-phbm)).

## Word profiles {: #profiles }

Inside a block, every 4-byte word is read without a template: as a VAX float with flags
for invalid values, as a 32-bit integer, as two 16-bit integers and as text. The word is
then classed as always zero, constant, text, float, small integer, a pair of small 16-bit
integers or mixed bits. It counts as text, a small integer or a pair when at least 99% of
its entries read so, and as a float when at least 99% of its nonzero entries are valid
VAX floats. Field boundaries and types are proposed from these profiles, not from the
templates.

## Field specs and expectations {: #specs }

Each block is described by a spec in
[`tools/bank_lab/specs`](https://github.com/HEP-KE/jazelle_reader/tree/main/tools/bank_lab/specs).
It lists every field with its offset, type, label, meaning and the evidence for it, and
every byte of the block belongs to exactly one field. Below the fields, the spec lists
**expectations** that the data must meet: a range, a set of allowed values, two
expressions that agree within a tolerance, a value constant within a record, run or file,
a relation that every entry satisfies, or a correlation.

An exact expectation passes when at least 99.9% of the entries satisfy it, unless the spec
sets another share. A correlation passes when its magnitude reaches a minimum, 0.5 unless
the spec sets another, and is at least five times the magnitude left after shuffling one
side across entries. A check therefore cannot pass on a coincidence of two distributions.

!!! definition "Shuffled null"
    The value a check gives when the link it tests is destroyed, for example by pairing
    each entry's field with another entry's context. A physics check counts as evidence
    only if it beats its shuffled null by a wide margin.

## Labels {: #labels }

Each field's label follows from the checks it passes, as the
[help page](../help.md#basis) defines. What makes a field **confirmed** is a physics check
independent of the field's own definition: one that compares the field with something
measured another way, such as the MCBEAM beam energies with the generated primaries, or a
PHVXOV hit with the helix of its track. An identity that holds by construction, such as a
count that equals the number of entries after it, makes a field **plausible**. Agreement
with a template is recorded but never raises a label, and a field supported by a template
alone stays **unknown**. Where the data cannot name a bit of a decoded word, the field
table keeps the template's name and says that it rests on the template, as for most bits
of [PHEVCL](../banks/event/phevcl.md#evtclass).

Alternative layouts are tested in the same way, and the data decide between them.

!!! example "A refuted alternative"
    One alternative swapped the MCBEAM words at +32 and +36. The generated final state
    decides. Its energy minus the word at +36 grows as $p_z^2/2E$, the difference between
    the energy and the mass of a system moving along the beam, with a slope of 1, while
    its energy minus the word at +32 does not grow at all. The swap was rejected: +32 is
    the total energy and +36 the invariant mass.

## Samples and holdout {: #samples }

Meanings were worked out on a working sample of 300 evenly spaced records from each data
file and 1,500 from each MC file, about 31,500 records in all. One data file of each year,
1996 to 1998, and one MC file were set aside before the work began as a holdout, sampled
with 1,000 records per data file and 3,000 from the MC file. The holdout entered only the
final checks, and the physics check that confirms a field must pass on it too. Structural
results, such as closure and the [scan of the zero words](results.md#zero-words), cover
every readable record of all files, holdout included.

## Replaying the checks {: #replay }

The lab tools under
[`tools/bank_lab`](https://github.com/HEP-KE/jazelle_reader/tree/main/tools/bank_lab) run
the census, draw the samples, profile the words of a block and replay the expectations of
a spec. They read the raw files of the Zenodo release
([doi:10.5281/zenodo.19925959](https://doi.org/10.5281/zenodo.19925959)). For example,
from `tools/bank_lab`:

```bash
python -m bank_lab.sample working
python -m bank_lab.sample holdout
python -m bank_lab.verify specs/MCBEAM.yaml --sample holdout
```

The lab's [README](https://github.com/HEP-KE/jazelle_reader/tree/main/tools/bank_lab#readme)
documents every command and the syntax of the expectations. The notes behind the evidence,
with the measurements and sources for each bank, are kept at the tag
[`bank-lab-notes-2026-11`](https://github.com/HEP-KE/jazelle_reader/tree/bank-lab-notes-2026-11/tools/bank_lab/notes).
