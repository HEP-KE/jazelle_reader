---
title: Reading events
summary: Opening a file, indexing and iterating its events, reading bank families and their fields, parallel reading, NumPy and Awkward arrays, and the tables shown in Jupyter.
---

This page shows how to open a mini-DST file in Python, reach single events and ranges of
events, read the entries of a bank family, and load many events at once as NumPy or Awkward
arrays.

## Opening a file

```python
import jazelle

with jazelle.open("events.jazelle") as f:
    print(len(f))
    f.info()
```

`jazelle.open(path, num_threads=None, strict=False)` returns a `JazelleFile`, the same object
that `jazelle.JazelleFile(path)` creates. The `with` block closes the file at its end; outside
one, call `f.close()`. A file that cannot be opened raises `RuntimeError`.

`len(f)` is the number of events. Counting the events, or reaching one by index, first
reads through the whole file once to index the event records, and later calls reuse that
index. Each event is one logical record of the file, as
[Files and records](../format/records.md) describes.

`f.info()` prints the name stored in the file header, the number of events and the
creation and modification dates:

```text
----------------------------------------
JazelleFile Info
----------------------------------------
File         : TAPE0101
Events       : 9994
Created      : 2001-09-21T18:46:07
Modified     : 2003-10-02T16:25:42
----------------------------------------
```

The same values are in `f.metadata`, a dictionary with the keys `filename`,
`creation_date` and `modified_date` (ISO 8601 strings), `last_record_type` and
`last_format`. The properties `f.fileName`, `f.creationDate` and `f.modifiedDate` give
them one at a time, the dates as `datetime` objects.

## Getting events

### By index or slice

```python
first = f[0]
last = f[-1]
first_100 = f[:100]
every_tenth = f[::10]
```

An index finds one event by its position in the file, counted from 0. A negative index
counts from the end, and an index out of range raises `IndexError`. A slice returns a list
of the events it selects, in slice order, read in parallel like `read_batch()`. The list
holds all its events in memory, so a long range is better read in batches with
[`iterate()`](#threads).

### A range of events

`f.read_batch(start=0, count=-1, num_threads=None)` returns a list of `count` events from
`start`, read in parallel. `count=-1` reads to the end of the file, and a count that runs
past the end stops at the last event. A negative `start` raises `IndexError`, so the last
events are read with a slice such as `f[-50:]`.

```python
events = f.read_batch(start=100, count=50)
```

### In order

```python
for event in f:
    print(event.ieventh.run, event.ieventh.event)
```

A `for` loop starts at the first event and reads one event at a time. `f.read()` returns
the event after the last one read, the first event in a file just opened, or `None` at the
end of the file, and `f.rewind()` goes back to the first event. Random access moves the
position too: after `f[5]`, `f.read()` returns the event `f[6]`. A slice, like
`read_batch()`, leaves the position where it was. `f.nextRecord(event)` and `f.readEvent(index, event)` fill an existing
`jazelle.JazelleEvent` instead of creating one, and return `False` at the end of the file
or for an index out of range.

### Record status {: #record-status }

`event.getRecordStatus()` tells how completely the reader read the event's record:

```python
event.getRecordStatus()
# {'unread_bytes': 0, 'nonzero_skipped_bytes': 0, 'first_nonzero_offset': -1, 'complete': True}
```

`unread_bytes` counts the bytes of the record's data block after the last block the reader
read. Some words are 0 in every record of the released files, so the reader skips them.
`nonzero_skipped_bytes` counts the bytes of those words that are not 0 in this record, and
`first_nonzero_offset` gives the offset of the first one in the data block, or -1. Every
record of the released files is complete. With `strict=True` in `jazelle.open()`, reading
a record that is not complete raises `RuntimeError`, in parallel reads too.
[Inspecting a record](../format/event-record.md#walk-report) shows where the reader stopped.

## Bank families

### The event header

`event.ieventh` is the event header IEVENTH, one bank per event, with the run and event
numbers, the event type, the trigger word, the weight and the event time:

```python
header = event.ieventh
print(header.run, header.event, header.evttime)
```

`evttime` is a `datetime` in UTC. The SLD online VAX clock kept US Pacific local time, and
the reader converts its reading with the America/Los_Angeles rules of the tz database, so
the result does not depend on the time zone of the computer that runs the code. On
26 October 1997 the clock was set back about an hour later than those rules say, and the
100 events it read from 02:00 up to the set-back are converted from PDT.
`header.evttime.astimezone(zoneinfo.ZoneInfo("America/Los_Angeles"))` gives the Pacific
time. The [arrays](#numpy) below hold the clock reading itself, as an integer number of
seconds since 1970-01-01 00:00 on that clock, which is 7 h (PDT) or 8 h (PST) behind Unix
time. [Numbers on disk](../format/numbers.md#vax-date) describes the stored form.

### Families

Every other bank belongs to a family, which holds the entries of one bank type in the event.
A family is reached by attribute, by item or by name:

```python
tracks = event.phchrg
tracks = event["PHCHRG"]
tracks = event.getFamily("phchrg")
```

The attribute is the family name in lower case and exists for MCHEAD, MCPART, MCPNT,
PHPSUM, PHCHRG, PHKLUS, PHWIC, PHCRID, PHKTRK, PHKELID, PHPOINT, PHKCHRG, PHKMC1, PHBM,
PHEVCL, MCBEAM, PHVXOV and PHVXOVHIT. Item access and `getFamily()` accept any of these and
PHWMC, in any case.
`event.getFamilies()` returns the families of the event as a tuple, and
`jazelle.JazelleEvent.getKnownBankNames()` lists every name the reader knows. A name it
does not know raises `ValueError`.

A family behaves like a sequence of banks:

| Expression | Value |
|---|---|
| `len(tracks)`, `tracks.size` | number of entries |
| `tracks.name` | family name, such as `"PHCHRG"` |
| `tracks[i]` | entry at position `i`; a negative `i` counts from the end |
| `for track in tracks` | each entry in turn |
| `tracks.find(id)` | entry with that id, or `None` |
| `tracks.to_dict()` | one NumPy array per field |
| `tracks.to_dict(orient="records")` | one dictionary per entry |

### Fields

Most banks give each field as an attribute. For instance, the charge of each reconstructed
track:

```python
for track in event.phchrg:
    print(track.id, track.charge)
```

A field that holds several numbers, such as the helix parameters `hlxpar` of PHCHRG, is
returned as a list. Every bank has an `id`, and `to_dict()` returns all of its fields in a
dictionary. PHBM, PHPOINT and PHKCHRG have no attributes for their fields, so read those
through `to_dict()`.

### Following ids

Banks refer to each other by id, and an id is not a position: the mini-DST compressor
dropped entries of some families, so their ids have gaps
([Ids are names, not positions](../format/relations.md#kept-ids)). Look an entry up with
`find()`, which returns `None` when no entry has that id, as for a pointer that is not set:

```python
for point in event.phpoint:
    ids = point.to_dict()
    cluster = event.phklus.find(ids["phklus_id"])
    if cluster is not None:
        print(ids["id"], cluster.eraw)
```

!!! note "Simulated events"
    jazelle 0.4.0 decodes some MC fields wrongly, among them PHBM, the charge of MCPART and
    the energy of its long-lived particles ([Known issues](known-issues.md)). The run and
    event numbers of an MC record
    do not identify it, because several records carry the label of the same overlaid
    random-trigger event ([MC records and the overlay](../format/mc-records.md#overlay)).

## Reading in parallel {: #threads }

`read_batch()`, `iterate()`, `to_dict()`, `to_arrays()` and the conversions read events
with several threads. The number of threads comes from the first of these that is set:

1. the `num_threads` argument of the call,
2. the file's own setting, from `jazelle.open(path, num_threads=n)` or
   `f.set_num_threads(n)`,
3. the setting for all files, from `jazelle.set_default_num_threads(n)`,
4. one thread for each processor core the system reports.

`num_threads=0` also selects one thread per core. At most 32 threads are used, and never
more than there are events to read. A negative value raises `ValueError`. `f.num_threads`
shows the setting that applies to the file, with 0 for one per core.
`f.set_num_threads(None)` clears the file's own setting, and
`jazelle.get_default_num_threads()` returns the setting for all files, or `None` when it is
not set.

To process a file without holding all of it in memory, iterate over batches:

```python
with jazelle.open("events.jazelle", num_threads=8) as f:
    for batch in f.iterate(batch_size=1000):
        n_tracks = sum(len(event.phchrg) for event in batch)
```

`f.iterate(batch_size=100, num_threads=None)` yields lists of `batch_size` events, each
read in parallel, with whatever remains in the last list. With `batch_size=1` it yields
single events in order from the first, like a `for` loop over the file, and ignores
`num_threads`. [Converting files](converting.md#speed) explains how batch size and thread
count affect speed.

## NumPy arrays {: #numpy }

`f.to_dict(layout="columnar", start=0, count=-1, batch_size=1000, num_threads=None)` reads
a range of events into NumPy arrays, one dictionary per family:

```python
import jazelle
import numpy as np

with jazelle.open("events.jazelle") as f:
    data = f.to_dict(count=1000)

charge = data["PHCHRG"]["charge"]
offsets = data["PHCHRG"]["_offsets"]
charge_of_event_0 = charge[offsets[0]:offsets[1]]
tracks_per_event = np.diff(offsets)
```

Each field of a family is one array that runs over the entries of all the events read, and
a field that holds several numbers is a two-dimensional array, such as `hlxpar` with shape
`(n, 6)`. The array `_offsets` has one element more than there are events: the entries of
event `i` are those from `offsets[i]` up to `offsets[i + 1]`. IEVENTH has one row per event
and no `_offsets`. A family with no entries in any of the events read is left out, and
PHWMC is not included.

`layout="jagged"` splits each field into a list with one array per event. `start` and
`count` select the events as in `read_batch()`, and `batch_size` is the number of events
read in parallel at a time, which must be at least 1.

## Awkward arrays {: #awkward }

`f.to_arrays(start=0, count=-1, batch_size=1000, num_threads=None, metadata=None)` returns
the same data as an [Awkward Array](https://awkward-array.org/), which needs the `awkward`
package ([installation](https://github.com/HEP-KE/jazelle_reader#with-optional-dependencies)). `to_awkward()` is another name for it.

```python
import awkward as ak
import jazelle

with jazelle.open("events.jazelle") as f:
    events = f.to_arrays(count=1000)

tracks_per_event = ak.num(events.PHCHRG)
charge_of_event_0 = events.PHCHRG.charge[0]
```

The array has one record per event and one field per family. IEVENTH is a record, and every
other family is a list of records of varying length. The file metadata are attached as
parameters, which `ak.parameters(events)` returns, and `metadata` replaces them with a
dictionary of your own.

## Display in Jupyter {: #display }

In Jupyter an event, a family and the event tables of `head()`, `tail()` and `display()`
appear as HTML tables, and `print()` gives them as text. A family shows its first and last
entries when it has more than `max_rows`.

| Call | Shows |
|---|---|
| `event` | run, event, type, time and weight, and the number of entries of each family |
| `event.display(banks=["PHCHRG", "PHKLUS"])` | the same, for the named families only |
| `event.phchrg` | the entries of a family, one row each |
| `f.head(n=5, banks=None)` | the first `n` events, one row each |
| `f.tail(n=5, banks=None)` | the last `n` events |
| `f.display(start=0, count=5, banks=None)` | `count` events from `start`; a negative `start` counts from the end |

The tables of events show the IEVENTH id, run, event, time and weight of each event, and a
column `n_<BANK>` with the number of entries for each family named in `banks`:

```python
f.head(3, banks=["PHCHRG", "PHKLUS"])
```

```text
[Events [1 - 3]]
id | run   | event | evttime                   | weight  | n_PHCHRG | n_PHKLUS
---+-------+-------+---------------------------+---------+----------+---------
1  | 37418 | 46    | 1997-07-13 22:53:11+00:00 | 1.00000 | 19       | 55
1  | 37418 | 71    | 1997-07-13 22:54:06+00:00 | 1.00000 | 33       | 50
1  | 37418 | 94    | 1997-07-13 22:55:07+00:00 | 1.00000 | 16       | 38
```

`jazelle.set_display_options()` changes how all later tables look, and `jazelle.display`
holds the current values:

```python
jazelle.set_display_options(max_rows=20, float_precision=3)
```

| Option | Default | Effect |
|---|---|---|
| `max_rows` | 10 | Most entries of a family shown, half from the start and half from the end. |
| `max_colwidth` | 50 | Longest cell of a text table, in characters. |
| `max_columns` | 0 | Most columns of a text table; 0 fits the columns to the width. |
| `display_width` | 0 | Width of a text table in characters; 0 takes the width of the terminal. |
| `show_dimensions` | `True` | Print the numbers of rows and columns under a shortened table. |
| `float_precision` | 5 | Decimal places of a floating-point value. |
| `show_arrays` | `True` | Show the fields that hold several numbers. |
| `max_array_elements` | 3 | Elements of such a field shown before `...`. |
