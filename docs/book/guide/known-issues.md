---
title: Known issues
summary: Fields that jazelle 0.4.0 and earlier decode wrongly or not at all, the Zenodo files they affect, and how to correct for them.
references:
  zenodo: "C. L. Cheng et al., *SLD reconstructed mini-DSTs from the 1996-1998 SLC runs and documentation corpus*, Zenodo (2026), version 3 [doi:10.5281/zenodo.22732257](https://doi.org/10.5281/zenodo.22732257), version 2 [doi:10.5281/zenodo.21199778](https://doi.org/10.5281/zenodo.21199778)."
---

The errors below affect jazelle 0.4.0 and earlier, and the Parquet files on Zenodo that
were converted with those versions [@zenodo]. The Jazelle files on Zenodo hold the original
bytes and are not affected. Most issues concern MC records. Recorded data are affected by
the PHKCHRG field names, the PHKLUS descriptions and the banks the reader does not read.

## Summary

| Issue | Records | Zenodo files affected |
|---|---|---|
| [MC PHBM read from the wrong bytes](#mc-phbm) | MC | version 3 MC Parquet |
| [MCPART charge](#mcpart-charge) | MC | version 3 MC Parquet |
| [MCPART energy of long-lived particles](#mcpart-energy) | MC | version 3 MC Parquet |
| [PHKCHRG and PHWMC field names](#relation-names) | data and MC | column names in all Parquet files |
| [PHKLUS width fields](#phklus-widths) | data and MC | none (descriptions only) |
| [Banks after PHBM not read](#tail) | data and MC | not in any Parquet file |
| [Version 3.0 table of contents](#toc-v3) | one unreleased file | none |

## MC PHBM is read from the wrong bytes {: #mc-phbm }

In MC records PHKMC1 is stored just before PHBM ([the data block](../format/event-record.md#tail)).
The reader does not step over PHKMC1, so it decodes PHBM from the bytes where PHKMC1 begins.
Every MC PHBM field (centre-of-mass energy, interaction point, polarisation and their
errors) is therefore meaningless. Data PHBM is read correctly: its energy, position and
polarisation reproduce the published measurements.

*Correction:* do not use MC PHBM. The generated beams, the interaction point and the beam
helicity are stored in MCBEAM, which the reader does not decode yet.

## MCPART charge {: #mcpart-charge }

The charge is stored as a 4-bit code: bits 0 to 2 index the magnitudes 0, 1/3, 2/3, 1, 2,
3, 4 and 5, and bit 3 set means negative. The reader reads the set bit as positive and
uses the magnitudes 0, 2/3, 1/3, 1 and 2, followed by three zeros. So every charge has the
wrong sign, 1/3 and 2/3 are swapped, and charges of 3 and more read as 0. A u quark comes
out as -1/3 and a pi+ as -1.

*Correction:* negate the charge, and replace a magnitude of 1/3 by 2/3 and of 2/3 by 1/3.
With the corrected charges, the generated particle matched to a reconstructed track has the
track's charge in about 98.6% of tracks.

## MCPART energy of long-lived particles {: #mcpart-energy }

The compressor omits the energy of the long-lived particles
([entries of variable size](../format/numbers.md#variable-size)), and the reader rebuilds it
from the momentum and a mass. The particle codes follow the numbering of JETSET 6
([MC records](../format/mc-records.md#truth)), but the reader's mass table uses another
numbering:

| Particle | Code | Mass used by the reader |
|---|---|---|
| photon | 1 | electron mass |
| electron | 7 | charged kaon mass |
| electron neutrino | 8 | neutral kaon mass |
| muon | 9 | proton mass |
| muon neutrino | 10 | neutron mass |
| pions, kaons, proton, neutron | 17, 18, 23, 37, 38, 41, 42 | 0 |

Table: Masses the reader of jazelle 0.4.0 uses to rebuild an omitted energy.

A proton with a momentum of 1 GeV, for example, comes out with an energy 27% too low. The energies the
compressor did store, for all other particles, are read correctly.

*Correction:* for the particle codes above, recompute the energy as
$E = \sqrt{p^2 + m^2}$ from the momentum and the particle's mass. The two-body decays in
MCPART check the result: pi0 to two photons gives 0.1350 GeV, K0S to pi+ pi- 0.4977 GeV and
Lambda to p pi- 1.1156 GeV.

## PHKCHRG and PHWMC field names {: #relation-names }

The fields of the relation table PHKCHRG and of PHWMC carry provisional names that do not
match what the data show:

| Bank | Field in jazelle 0.4.0 | What it holds |
|---|---|---|
| PHKCHRG | `match_distance` | the probability of the track-cluster match |
| PHKCHRG | `delta_phi` | the pull of the match in the polar angle |
| PHKCHRG | `delta_theta` | the pull of the match in the azimuth |
| PHWMC pair | `id` | a code for how the particle contributed |
| PHWMC pair | `count` | the number of hits the particle contributed |
| PHWMC pair | `value` | the MCPART id of the particle |

Table: Provisional field names and their meanings. The phi and theta names are swapped.

The values are read correctly; only the names mislead.

## PHKLUS width fields {: #phklus-widths }

The PHKLUS fields `wcth` and `wphi`, and their sub-cluster variants ending in 2 and 3, are
cluster widths, not energy-weighted directions as their descriptions in the reader say. The values are read correctly.

## Banks after PHBM are not read {: #tail }

The reader stops after PHBM. It does not decode PHKMC1, PHEVCL, MCBEAM or the VXD3 hit
banks PHVXOV, although it counts them in the table of contents. Their layouts were
decoded from the data; [the data block](../format/event-record.md#tail) gives their place in
the record. `JazelleFile.getWalkReport()`, newer than jazelle 0.4.0, shows where the reader
stops in each record.

## Version 3.0 table of contents {: #toc-v3 }

The reader expects the 72-byte table of contents of version 4.0. A file whose records carry
the 68-byte version 3.0, which has no count for PHVXOV, cannot be read. Of the files known,
only one reconstruction-14 Bhabha MC file uses it, and it is not part of any release.
