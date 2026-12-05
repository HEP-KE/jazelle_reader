---
title: Command line
summary: "The `jazelle` command and its subcommands `inspect`, `read` and `convert`, with every option."
---

Installing jazelle adds the `jazelle` command, which summarises a file, prints one event or
converts a file to another format. This page describes each subcommand and its options.

## Usage

```text
jazelle <subcommand> [options]
```

| Subcommand | Does |
|---|---|
| [`inspect`](#inspect) | Prints the file summary and a table of events. |
| [`read`](#read) | Prints one event. |
| [`convert`](#convert) | Writes events to Parquet, Feather, HDF5 or JSON. |

`jazelle --help` lists the subcommands and `jazelle <subcommand> --help` the options with
their defaults. `python -m jazelle.cli` runs the same command. Without a subcommand,
`jazelle` prints its help and exits with status 1. An error, such as a missing file or an
event index out of range, is printed to standard error and the exit status is 1.

Options that take several values, such as `--banks`, read every word that follows, so put
them after the input file.

## Bank patterns {: #banks }

`--banks` takes one or more bank names or patterns. In a pattern `*` stands for any
characters, `?` for one character and `[...]` for one of the characters inside. Patterns
are matched without regard to case against the names the reader knows: MCHEAD, MCPART,
MCPNT, PHPSUM, PHCHRG, PHKLUS, PHWIC, PHCRID, PHKTRK, PHKELID, PHBM, PHPOINT, PHKCHRG,
PHEVCL and PHWMC. The banks are shown in that order, whatever the order of the patterns.
Quote a pattern so that the shell does not expand it. A pattern that matches no name is
reported with a warning and skipped.

## Display options {: #display-options }

`--display-options` takes a list of `key=value` pairs separated by commas, such as
`"max_rows=50,float_precision=2"`. The keys are those of
[`jazelle.set_display_options()`](reading.md#display): `max_rows`, `max_colwidth`,
`max_columns`, `display_width`, `show_dimensions`, `float_precision`, `show_arrays` and
`max_array_elements`. Every value is an integer, with 0 and 1 for off and on. An unknown
key or a value that is not an integer is reported with a warning and skipped.

## inspect {: #inspect }

=== "Syntax"

    ```text
    jazelle inspect <input> [-n N] [--head | --tail] [-b PATTERN ...] [-t N] [-d OPTIONS]
    ```

=== "Example"

    ```bash
    jazelle inspect events.jazelle -n 20 -b PHCHRG PHKLUS
    ```

Prints the name stored in the file header, the number of events and the creation and
modification dates, then a table with one row per event: the IEVENTH id, run, event, time
and weight, and a column `n_<BANK>` with the number of entries of each bank selected by
`--banks`.

| Option | Default | Meaning |
|---|---|---|
| `input` | | The file to inspect. |
| `-n N`, `--lines N` | 10 | Number of events in the table; 0 prints only the summary. |
| `--head` | on | Show the first `N` events. |
| `--tail` | off | Show the last `N` events instead. |
| `-b PATTERN ...`, `--banks PATTERN ...` | none | [Banks](#banks) whose entries are counted in the table. |
| `-t N`, `--threads N` | one per core | Threads that read the events of the table; 0 also means one per core. |
| `-d OPTIONS`, `--display-options OPTIONS` | none | [Display options](#display-options) of the table. |

The last five events, with the counts of every bank whose name starts with PH:

```bash
jazelle inspect events.jazelle -n 5 --tail -b "PH*"
```

## read {: #read }

=== "Syntax"

    ```text
    jazelle read <input> [-i INDEX] [-b PATTERN ...] [-l N] [-d OPTIONS]
    ```

=== "Example"

    ```bash
    jazelle read events.jazelle -i 42 -b PHCHRG
    ```

Prints one event. Without `--banks` it prints the run, event, type, time and weight, and the
number of entries of each family. With `--banks` it prints the run, event and time, then a
table of the entries of each selected bank. A table of more than `max_rows` entries shows
the first and last ones. PHEVCL matches a pattern such as `"PH*"` but is not decoded, so
`read` prints a warning for it.

| Option | Default | Meaning |
|---|---|---|
| `input` | | The file to read. |
| `-i INDEX`, `--index INDEX` | 0 | Index of the event, counted from 0; a negative index counts from the end. |
| `-b PATTERN ...`, `--banks PATTERN ...` | none | [Banks](#banks) whose entries are printed. |
| `-l N`, `--limit N` | 0 | Print at most `N` lines; 0 prints everything. |
| `-d OPTIONS`, `--display-options OPTIONS` | none | [Display options](#display-options) of the tables. |

In `read`, `-i` is the event index, while in `convert` it is the input file.

Every bank of the last event, with up to 50 entries per table and two decimal places:

```bash
jazelle read events.jazelle -i -1 -b "*" -d "max_rows=50,float_precision=2"
```

## convert {: #convert }

=== "Syntax"

    ```text
    jazelle convert -i <input> -o <output> [--start N] [--count N] [--batch-size N] [-t N]
    ```

=== "Example"

    ```bash
    jazelle convert -i events.jazelle -o events.parquet
    ```

Writes the events of a file to another format, chosen by the extension of the output file,
and prints nothing when it succeeds. [Converting files](converting.md) describes the formats
and the packages they need.

| Option | Default | Meaning |
|---|---|---|
| `-i PATH`, `--input PATH` | required | The file to convert. |
| `-o PATH`, `--output PATH` | required | The output file: `.parquet`, `.feather`, `.arrow`, `.h5`, `.hdf5` or `.json`. |
| `--start N` | 0 | Index of the first event. |
| `--count N` | -1 | Number of events; -1 converts to the end of the file. |
| `--batch-size N` | 1000 | Events read in parallel at a time. |
| `-t N`, `--threads N` | one per core | Reader threads; 0 also means one per core. |

The compression and the other options of each writer are set from Python only.

Events 100 to 1099 to HDF5, read with eight threads:

```bash
jazelle convert -i events.jazelle -o events.h5 --start 100 --count 1000 -t 8
```
