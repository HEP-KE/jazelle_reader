---
title: Known issues
summary: What jazelle 0.4.0 and earlier read wrongly or not at all, the Zenodo files affected, how to correct for it, and where its Python interface differs from this guide.
references:
  zenodo: "C. L. Cheng et al., *SLD reconstructed mini-DSTs from the 1996-1998 SLC runs and documentation corpus*, Zenodo (2026), version 3 [doi:10.5281/zenodo.22732257](https://doi.org/10.5281/zenodo.22732257), version 2 [doi:10.5281/zenodo.21199778](https://doi.org/10.5281/zenodo.21199778)."
---

The errors below affect jazelle 0.4.0 and earlier, and the Parquet files on Zenodo that
were converted with those versions [@zenodo]. The Jazelle files on Zenodo hold the original
bytes and are not affected. The [last section](#interface) lists where the Python interface
of 0.4.0 differs from the one this guide describes.

## Summary

| Issue | Records | Zenodo files affected |
|---|---|---|
| [Events lost in parallel reads](#lost-events) | data and MC | none |
| [Event times](#event-times) | data and MC | `evttime` in all Parquet files |
| [MC PHBM read from the wrong bytes](#mc-phbm) | MC | version 3 MC Parquet |
| [MCPART charge](#mcpart-charge) | MC | version 3 MC Parquet |
| [MCPART energy of long-lived particles](#mcpart-energy) | MC | version 3 MC Parquet |
| [PHKCHRG and PHWMC field names](#relation-names) | data and MC | PHKCHRG column names in all Parquet files |
| [PHKLUS width fields](#phklus-widths) | data and MC | none (descriptions only) |
| [Banks not read](#tail) | data and MC | not in any Parquet file |
| [Version 3.0 table of contents](#toc-v3) | two unreleased files | none |

## Events lost in parallel reads {: #lost-events }

Each reader thread passes its events to a queue that it shares with the other threads.
When a thread had to wait for room in the queue, the event it held was lost, and an empty
event took its place: run 0, event 0 and no banks. `read_batch()`, `iterate()` with
batches, `to_dict()`, `to_arrays()` and every conversion read in parallel and were
affected. `read()` and `f[i]` were not. The number of events lost varies from one read to
the next and grows with the number of threads. In one test, `to_dict()` of the 65 data
files returned 2,096 of their 623,903 events empty. Files converted with jazelle 0.4.0 or
earlier can therefore contain empty rows. The Parquet files on Zenodo have none: each of their
919,189 rows holds the run, the event and the number of bank entries of the Jazelle record at
the same position.

*Correction:* drop the rows with run 0 and event 0. To recover the lost events, convert the
Jazelle file with a newer version.

## Event times {: #event-times }

Two errors affect `evttime` of IEVENTH, and the first also the file dates:

- A VMS time counts from 17 November 1858 ([Times](../format/numbers.md#vax-date)). The
  reader took the gap to 1970-01-01 00:00 as 0.73 s longer than it is, as the original Java
  reader does, so every time is 0.73 s early, and its whole second is one less for about
  73% of the events.
- The SLD online VAX clock kept US Pacific local time. The integer `evttime` of the arrays
  and of the Parquet files is that clock reading, in seconds since 1970-01-01 00:00 on the
  clock, although the reader described it as UTC. The `evttime` property of an IEVENTH
  bank took the reading as UTC and returned it as a `datetime` without a time zone, in the
  time zone of the computer that read the file.

*Correction:* the integer times are correct to within one second, early by 0 or 1 s. To
get UTC, add 7 h during daylight saving time (PDT) and 8 h otherwise (PST), by the
America/Los_Angeles rules of the tz database ([The event header](reading.md#the-event-header)).

## MC PHBM read from the wrong bytes {: #mc-phbm }

In MC records PHKMC1 is stored just before PHBM ([the data block](../format/event-record.md#tail)).
The reader did not step over PHKMC1, so it decoded PHBM from the bytes where PHKMC1 begins.
Every MC PHBM field (centre-of-mass energy, interaction point, polarisation and their
errors) was therefore meaningless. Data PHBM is read correctly: its energy, position and
polarisation reproduce the published measurements.

*Correction:* do not use MC PHBM from these files, or convert the Jazelle file with a newer
version. The generated beams, the interaction point and the beam helicity are also stored
in MCBEAM, which newer versions read.

## MCPART charge {: #mcpart-charge }

The charge is stored as a 4-bit code: bits 0 to 2 index the magnitudes 0, 1/3, 2/3, 1, 2,
3, 4 and 5, and bit 3 set means negative. The reader read the set bit as positive and
used the magnitudes 0, 2/3, 1/3, 1 and 2, followed by three zeros. So every charge had the
wrong sign, 1/3 and 2/3 were swapped, and charges of 3 and more read as 0. A u quark came
out as -1/3 and a pi+ as -1.

*Correction:* negate the charge, and replace a magnitude of 1/3 by 2/3 and of 2/3 by 1/3,
or convert the Jazelle file with a newer version. With the corrected charges, the generated
particle matched to a reconstructed track has the track's charge in about 98.6% of tracks.

## MCPART energy of long-lived particles {: #mcpart-energy }

The compressor omits the energy of the long-lived particles
([entries of variable size](../format/numbers.md#variable-size)), and the reader rebuilds it
from the momentum and a mass. The particle codes follow the numbering of JETSET 6
([MC records](../format/mc-records.md#truth)), but the reader's mass table used another
numbering:

| Particle | Code | Mass used by the reader |
|---|---|---|
| photon | 1 | electron mass |
| electron | 7 | charged kaon mass |
| electron neutrino | 8 | neutral kaon mass |
| muon | 9 | proton mass |
| muon neutrino | 10 | neutron mass |
| pions, kaons, proton, neutron | 17, 18, 19, 23, 37, 38, 41, 42 | 0 |

Table: Masses jazelle 0.4.0 and earlier used to rebuild an omitted energy.

A proton with a momentum of 1 GeV, for example, came out with an energy 27% too low. The energies the
compressor did store, for all other particles, are read correctly.

*Correction:* for the particle codes above, recompute the energy as
$E = \sqrt{p^2 + m^2}$ from the momentum and the particle's mass, or convert the Jazelle file
with a newer version. The two-body decays in MCPART check the result: pi0 to two photons
gives 0.1350 GeV, K0S to pi+ pi- 0.4977 GeV and Lambda to p pi- 1.1156 GeV.

## PHKCHRG and PHWMC field names {: #relation-names }

jazelle 0.4.0 gives some fields of the relation table PHKCHRG and of PHWMC names that do
not match what they hold:

| Bank | Name in jazelle 0.4.0 | Current name | What it holds |
|---|---|---|---|
| PHKCHRG | `match_distance` | `match_probability` | the probability of the track-cluster match |
| PHKCHRG | `delta_phi` | `polar_pull` | the pull of the match in the polar angle |
| PHKCHRG | `delta_theta` | `azimuthal_pull` | the pull of the match in the azimuth |
| PHWMC | `word2` | `phwic_id` | the id of the PHWIC bank whose hits the bank attributes |
| PHWMC | `total_count` | `total_hits` | the number of hits of the PHWIC cluster |
| PHWMC pair | `id` | `contribution_code` | a code for how the particle contributed |
| PHWMC pair | `count` | `n_hits` | the number of hits the particle contributed |
| PHWMC pair | `value` | `mcpart_id` | the MCPART id of the particle |

Table: Field names of jazelle 0.4.0 and their current names. The phi and theta names of
0.4.0 are swapped.

The values are read correctly, and only the names mislead. Newer versions use only the
current names.

*Correction:* rename the PHKCHRG columns of the Parquet files as in the table.

## PHKLUS width fields {: #phklus-widths }

The PHKLUS fields `wcth` and `wphi`, and their sub-cluster variants ending in 2 and 3, are
cluster widths, not energy-weighted directions as their descriptions in the reader say. The values are read correctly.

## Banks not read {: #tail }

jazelle 0.4.0 and earlier stop after PHBM. They skip PHKMC1 and do not read PHEVCL, MCBEAM
or the VXD3 hit banks PHVXOV, although they count them in the table of contents.
jazelle 0.5.0 reads every block of the record; [the data block](../format/event-record.md#tail)
gives their order. Its `JazelleFile.getWalkReport()` shows where the reader stops in each
record.

## Version 3.0 table of contents {: #toc-v3 }

jazelle 0.5.0 and earlier expect the 72-byte table of contents of version 4.0 and cannot
read a file whose records carry the 68-byte version 3.0, which has no count for PHVXOV.
Later versions read both. Of the files known, a reconstruction-14 Bhabha MC file and the
1994 mini-DST sample of the offline workbook use version 3.0, and neither is part of any
release.

## Python interface of 0.4.0 {: #interface }

This guide describes the reader as it is now. jazelle 0.4.0 differs in these calls:

| Call | jazelle 0.4.0 |
|---|---|
| `f[10:20]` and other slices | Raise `TypeError`. Read a range with `read_batch()`. |
| `f.read_batch(start, count)` past the end of the file | Fills the list up to `count` with empty events. |
| `jazelle.from_json("events.json")` | Reads the string as JSON text. Pass `pathlib.Path("events.json")` to read the file. |
| `jazelle.to_hdf5()` of a filtered Awkward Array | Writes an empty file. Write selections to Parquet or Feather. |
| `jazelle.set_default_num_threads()` | Not in the `jazelle` namespace. Import it from `jazelle.jazelle_cython`. |
| `event.getRecordStatus()` and `jazelle.open(path, strict=True)` | Not available. |
| `event.phwmc`, `event.phwmcpair` and PHWMC in the arrays | Not available. Each PHWMC bank, from `event.getFamily("PHWMC")`, holds its pairs as a list of dicts in `pairs`. |

Table: Calls that behave differently in jazelle 0.4.0.
