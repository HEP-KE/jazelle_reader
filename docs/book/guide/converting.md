---
title: Converting files
summary: Writing events to Parquet, Feather, HDF5 or JSON from Python or the command line, choosing the events, batch size and threads, and reading the files back.
---

jazelle writes the events of a mini-DST file to Parquet, Feather, HDF5 or JSON, with one
call in Python or one command. This page lists the formats, the options that select the
events and set the speed, and how to read the output back.

## Formats

The extension of the output file chooses the format, in upper or lower case:

| Format | Extensions | Packages | Content |
|---|---|---|---|
| Parquet | `.parquet` | `awkward`, `pyarrow` | One row per event and one nested column per family, compressed with zstd. |
| Feather | `.feather`, `.arrow` | `awkward`, `pyarrow` | The same columns in an Arrow IPC file, compressed with zstd. |
| HDF5 | `.h5`, `.hdf5` | `h5py`, `awkward` | A group `jazelle_events` with one group per family and one dataset per field, compressed with gzip. |
| JSON | `.json` | `awkward` | An array with one object per event. |

Parquet and Feather hold the [Awkward Array](reading.md#awkward) of the events and
HDF5 holds the [NumPy arrays](reading.md#numpy), each family with its `_offsets` dataset.
All three keep the file metadata (`f.metadata`): Parquet and Feather as parameters of the
array, HDF5 as attributes of the root group. JSON leaves them out. Any other extension
raises `ValueError`. [Installing](install.md#optional-packages) lists the packages.

## From Python

`save()` writes the events of a file, choosing the format from the extension:

```python
import jazelle

with jazelle.open("events.jazelle") as f:
    f.save("events.parquet")
```

`to_parquet()`, `to_feather()`, `to_hdf5()` and `to_json()` write one format whatever the
extension. All five take the same arguments:

| Argument | Default | Meaning |
|---|---|---|
| `filename` | | Output file. |
| `start` | 0 | Index of the first event. |
| `count` | -1 | Number of events; -1 writes to the end of the file. |
| `batch_size` | 1000 | Events read in parallel at a time. |
| `num_threads` | `None` | Reader threads; `None` takes the file's setting ([Reading in parallel](reading.md#threads)). |
| `metadata` | `None` | Dictionary stored in place of `f.metadata`. |

Other keyword arguments go to the writer:

| Method | Writer | Example |
|---|---|---|
| `to_parquet()` | `awkward.to_parquet` | `compression="snappy"` |
| `to_feather()` | `awkward.to_feather` | `compression="lz4"` |
| `to_hdf5()` | `h5py` `create_dataset`, for each field | `compression="lzf"`, or `compression_opts=9` for the gzip level |
| `to_json()` | `awkward.to_json` | `line_delimited=True` for one event per line |
| `save()` | the writer of the format | |

```python
with jazelle.open("events.jazelle") as f:
    f.to_hdf5("events.h5", compression_opts=9)
```

### Writing a selection

`jazelle.to_parquet()`, `jazelle.to_feather()`, `jazelle.to_hdf5()` and
`jazelle.to_json()` write data that are already in memory: the dictionary from `to_dict()`
or an Awkward Array from `to_arrays()`. They take the output file, an optional `metadata`
dictionary and the writer's keyword arguments. This writes the events with at least two
tracks:

```python
import awkward as ak
import jazelle

with jazelle.open("events.jazelle") as f:
    events = f.to_arrays()

selected = events[ak.num(events.PHCHRG) >= 2]
jazelle.to_parquet(selected, "selected.parquet")
```

`jazelle.to_hdf5()` writes the dictionary from `to_dict()` or the array from
`to_arrays()` as it comes, but writes a filtered array such as `selected` as an empty
file. Write selections to Parquet or Feather.

## From the command line

```bash
jazelle convert -i events.jazelle -o events.parquet
```

`jazelle convert` calls `save()`, with options for the events, the batch size and the
threads ([Command line](cli.md#convert)). The writers' own options, such as the
compression, are available only from Python.

## Choosing the events

`start` is the index of the first event, counted from 0, and `count` the number of events.
A range that runs past the end of the file stops at the last event, and a negative `start`
is taken as 0. Events 1000 to 1999:

```python
with jazelle.open("events.jazelle") as f:
    f.save("part2.parquet", start=1000, count=1000)
```

```bash
jazelle convert -i events.jazelle -o part2.parquet --start 1000 --count 1000
```

## Batch size and threads {: #speed }

A conversion reads `batch_size` events at a time with `num_threads` threads, takes the
columns out of each batch, and joins the columns of all batches before it writes the file.
The columns of every selected event are therefore in memory at once, whatever the batch
size. To convert a file larger than the memory allows, convert it in ranges.

The speed depends on both settings, as the benchmark scripts show
([Benchmarks](../development/building.md#benchmarks)):

- **Batch size.** `batch_size=1` reads one event at a time without parallel reading and
  is far slower than any larger value. Speed rises steeply up to a few hundred events per
  batch and levels off by about 500 to 1000. The default of 1000 is close to the best,
  and larger batches gain little.
- **Threads.** Speed rises with the number of threads up to a moderate count, around eight,
  and then falls, because more threads compete for the file and for memory. The default of
  one thread per core may be past that point on a machine with many cores. Try a few values
  on the machine at hand.
- **Format.** Writing Feather costs little more than building the arrays. Parquet is a few
  times slower and HDF5, with its gzip compression, slower again. JSON is about a hundred
  times slower than Feather and gives much larger files, so keep it for a few events to
  look at.

## Reading the files back

`jazelle.from_parquet()`, `jazelle.from_feather()`, `jazelle.from_hdf5()` and
`jazelle.from_json()` return an Awkward Array like the one from `to_arrays()`, with the
file metadata as its parameters where the format kept them. Keyword arguments go to the
reader, so Parquet can load only some families:

```python
import pathlib
import jazelle

events = jazelle.from_parquet("events.parquet")
tracks = jazelle.from_parquet("events.parquet", columns=["IEVENTH", "PHCHRG"])
sample = jazelle.from_json(pathlib.Path("events.json"))
```

`from_json()` reads a file only when given a `pathlib.Path`, because Awkward reads a
string as JSON text. A file written with `line_delimited=True` is read with the same
argument. `from_hdf5()` reads the groups under `jazelle_events`.

The output files are ordinary Parquet, Arrow and HDF5 files, so other programs read them
too. In `h5py`, for instance:

```python
import h5py

with h5py.File("events.h5", "r") as h5:
    charge = h5["jazelle_events/PHCHRG/charge"][:]
    offsets = h5["jazelle_events/PHCHRG/_offsets"][:]
```
