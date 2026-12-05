# bank_lab

Development tools for decoding the bank families of SLD mini-DST records that the
reader does not decode yet. They are not part of the `jazelle` wheel.

The lab tests layout hypotheses against the raw files. A census records how far the
reader's walk gets in every record, the tail walker checks the layout of the bytes after
PHKCHRG on every record, and the profiler and the spec verifier test field meanings on a
stratified sample of records.

```
raw mini-DST files --+--> census --> one table per file: header, TOC counts, leftover bytes
                     +--> tail ----> how many records the tail layout closes exactly
                     +--> sample --> working and holdout samples
                                       +--> profile --> how every word of a block reads
                                       +--> verify ---> results of a spec's expectations
```

## Setup

Install the reader from the repository root as the main README describes, then the
lab's dependencies:

```bash
pip install numpy pandas pyarrow pyyaml tabulate
```

Run the modules from `tools/bank_lab`, so that Python finds the `bank_lab` package.

## Configuration

`bank_lab/config.py` holds the defaults: the data locations in `LabConfig`, the format
constants, the sample sizes and the thresholds of the checks. The command line options
below override the locations.

| `LabConfig` field | Default | Contents |
|---|---|---|
| `data_dirs` | `~/data/sld/minidst_raw` | Raw mini-DST files used for decoding |
| `holdout_dir` | `~/data/sld/holdout` | Whole files kept for the final check |
| `census_dir` | `~/data/sld/census` | Census tables |
| `sample_dir` | `~/data/sld/lab/samples` | `working.parquet` and `holdout.parquet` |

A file whose name contains `mc74` is Monte Carlo and one whose name contains `rec9` is
data. Other files are skipped by the sampler.

## Usage

| Command | Output |
|---|---|
| `python -m bank_lab.census [--data-dir DIR ...] [--census-dir DIR] [--overwrite]` | One parquet table per raw file, one row per record: the header fields, the TOC counts, where the reader's walk ends and the bytes left after it |
| `python -m bank_lab.tail [--data-dir DIR ...] [--max-records N]` | Counts of records whose tail closes at the buffer end, the gap words and the hits per PHVXOV bank |
| `python -m bank_lab.sample {working,holdout} [--data-dir DIR ...] [--holdout-dir DIR] [--sample-dir DIR]` | A sample of evenly spaced records of every file, with the raw tail, PHWMC and PHKCHRG bytes and decoded context |
| `python -m bank_lab.profile BLOCK [--kind {data,mc}] [--sample-dir DIR] [--out PATH]` | A markdown table of how every 4-byte word of a block reads |
| `python -m bank_lab.verify SPEC [--sample {working,holdout}] [--sample-dir DIR] [--out PATH]` | A markdown report of a spec's fields and expectations |

`BLOCK` is one of the block names in `config.TAIL_SIZES` and `config.OTHER_BLOCK_SIZES`,
for example `MCBEAM` or `PHVXOV_HIT`. Profiles use the working sample only. Specs are
refined on the working sample, and the holdout sample is kept for the final check.

## Specs

A spec in `specs/<BLOCK>.yaml` describes one block. Each field has a name, a byte offset, a
type, a label, a meaning and the evidence for it. For example:

```yaml
bank: MCBEAM
block: MCBEAM
kinds: [mc]
fields:
  - {name: ip_x, offset: 8, type: f4, label: confirmed, meaning: "...", evidence: "..."}
expectations:
  - {id: ip, kind: equals, left: "f.ip_x", right: "ctx.mchead_ipx", tol: 0}
```

`kinds` restricts the spec to data or MC records. A field whose meaning is too long for a
table may add a `summary`, which the field tables of the documentation site show in its
place. The field types are:

| Type | Bytes | Reading |
|---|---|---|
| `i2`, `u2` | 2 | Signed or unsigned little-endian integer |
| `i4`, `u4` | 4 | Signed or unsigned little-endian integer |
| `bits16`, `bits32` | 2, 4 | Unsigned integer holding bit flags |
| `f4` | 4 | VAX F-float |
| `asciiN` | N | N characters, decoded as latin-1 |

The label says how far a field's meaning is established. Agreement with an archived bank
template never raises it.

| Label | Requirement |
|---|---|
| `confirmed` | The type fits, and at least one physics check that does not depend on the field's own definition beats a shuffled null on the holdout sample |
| `plausible` | The type and range fit, and a consistency check drawn from the data holds: an exact identity, a count relation or constancy |
| `unknown` | Only the type is known |

An expectation passes when at least `min_pass` of the entries satisfy it (default 0.999):

| `kind` | Keys | Satisfied when |
|---|---|---|
| `range` | `field`, `min`, `max` | `min <= value <= max` |
| `allowed` | `field`, `values` | the value is one of `values` |
| `equals` | `left`, `right`, `tol` | `abs(left - right) <= tol` (default 0) |
| `constant_within` | `field`, `group` | the value does not change within a `record`, `run` or `file` |
| `relation` | `expr` | `expr` is true |
| `correlation` | `x`, `y`, `min_abs_r` | Pearson `abs(r) >= min_abs_r` (default 0.5) and at least five times `abs(r)` after shuffling `y`; it applies to all entries at once |

`left`, `right`, `expr`, `x` and `y` are Python expressions over these names:

| Name | Value |
|---|---|
| `np` | numpy |
| `f` | the decoded fields plus the entry keys (`row`, `entry`, `parent`, `file`, `kind`, `run`, `event`, `index`) |
| `ctx` | record context per entry: the record keys and TOC counts, the MCHEAD values (`mchead_ipx`, ...), the validated PHBM fields (`phbm_ecm`, `phbm_pol`, ...) and, when an expression names it, the thrust axis and value |
| `lookup(column, ids)` | the value of a per-record list column, such as `phklus_cth`, at the bank whose id equals `ids` |
| `record_list(column)` | the per-record list column itself, one list per entry |
| `parent_raw(offset, type)` | a field of the entry's parent: the PHVXOV header of a hit, the PHWMC header of a pair |

The verifier runs these expressions as code, so verify only specs you trust.

The specs in `specs/` cover the blocks of the record tail (PHKMC1, PHBM, PHEVCL, MCBEAM,
the gap word and PHVXOV) and the relation tables PHKCHRG and PHWMC. The notes behind their
evidence, with the measurements and the sources for each bank, and a review of the results
are kept at the tag
[`bank-lab-notes-2026-11`](https://github.com/HEP-KE/jazelle_reader/tree/bank-lab-notes-2026-11/tools/bank_lab/notes).
The header of each spec names its note.

## Tests

From the repository root:

```bash
python -m pytest tools/bank_lab/tests
```

Besides the lab code, the tests check every spec in `specs/`: its fields fill the block
exactly, without overlaps, and each field has a known label, a meaning and evidence.
