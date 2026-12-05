---
title: PHKLUS
summary: One entry per stored cluster of the liquid argon calorimeter, with its energy, direction, widths and energy per layer.
---

PHKLUS holds one entry per stored cluster of the liquid argon calorimeter (LAC): the raw
cluster energy, its energy-weighted direction and widths, the energy in each layer, and the
direction and widths of the cluster in the first two electromagnetic layers, EM1 and EM2.

The fields `wcth` and `wphi` and their EM1 and EM2 versions are RMS widths, not
energy-weighted directions, and the two sub-clusters are the EM1 and EM2 layers, not the
electromagnetic and hadronic sections. The C++ header states both wrongly, while the C++
source has them right ([known issues](../../guide/known-issues.md#phklus-widths)). A sub-cluster is
present exactly when its layer holds energy. An empty EM1 sub-cluster is common: a scan of
one 1997 data file and one 1996 MC file finds it in 15.1% and 11.5% of the stored clusters.
The EM1 direction and widths are what the track-cluster match of [PHKCHRG](phkchrg.md)
compares with the track, and only 1.1% of its relations involve a cluster with an empty
EM1 sub-cluster.

Only about a quarter of the cluster ids survive in a record, 22% in recorded data and 27%
in MC, and the clusters that remain keep their full-DST ids
([ids are names, not positions](../../format/relations.md#kept-ids)). Why the compressor
removed the others is not known
([issue 50](https://github.com/HEP-KE/jazelle_reader/issues/50)).

![Byte map of a PHKLUS entry, 96 bytes after its id word.](../../figures/bank-phklus.svg)

<!-- generated:bank PHKLUS -->
| # | Offset | Type | Field | Meaning | Basis |
|---|---|---|---|---|---|
| 1 | +0 | int32 | `status` | Cluster status bits; the CUTFLAG bit excludes the cluster from jet and shape finding. | memo |
| 2 | +4 | VAX F float | `eraw` | Raw cluster energy before e/pi correction, in GeV at the minimum-ionising (MIP) scale. | template |
| 3 | +8 | VAX F float | `cth` | Energy-weighted mean cos(theta) of the cluster. | template |
| 4 | +12 | VAX F float | `wcth` | Width (RMS) of the cluster energy in cos(theta). | template |
| 5 | +16 | VAX F float | `phi` | Energy-weighted mean azimuth of the cluster, radians. | template |
| 6 | +20 | VAX F float | `wphi` | Width (RMS) of the cluster energy in phi, radians; one tower gives 2pi/192/sqrt(12). | template |
| 7 | +24 | 8 x VAX F float | `elayer` | Layer energies (MIP scale): luminosity-monitor EM1/EM2, LAC EM1/EM2/HAD1/HAD2, WIC pads 1/2. | template |
| 8 | +56 | int32 | `nhit2` | Number of towers hit in LAC EM1. | template |
| 9 | +60 | VAX F float | `cth2` | Energy-weighted mean cos(theta) of the cluster in LAC EM1. | template |
| 10 | +64 | VAX F float | `wcth2` | Width (RMS) of the cluster energy in cos(theta) in LAC EM1. | template |
| 11 | +68 | VAX F float | `phi2` | Energy-weighted mean azimuth of the cluster in LAC EM1, radians. | template |
| 12 | +72 | VAX F float | `whphi2` | Width (RMS) of the cluster energy in phi in LAC EM1, radians. | template |
| 13 | +76 | int32 | `nhit3` | Number of towers hit in LAC EM2. | template |
| 14 | +80 | VAX F float | `cth3` | Energy-weighted mean cos(theta) of the cluster in LAC EM2. | template |
| 15 | +84 | VAX F float | `wcth3` | Width (RMS) of the cluster energy in cos(theta) in LAC EM2. | template |
| 16 | +88 | VAX F float | `phi3` | Energy-weighted mean azimuth of the cluster in LAC EM2, radians. | template |
| 17 | +92 | VAX F float | `wphi3` | Width (RMS) of the cluster energy in phi in LAC EM2, radians. | template |

Table: Fields of PHKLUS.

Caveats:

- `status`: No other bit is documented; the C++ header's barrel/endcap reading has no source.
- `eraw`: The SLD Workbook labels its example bank fictitious, so the template origin of eraw, cth, wcth, phi and wphi is inferred. GeV and MIP scale are inferred: eraw equals the elayer sum.
- `elayer`: The MIP-scale wording comes from the fictitious example bank and an example macro of the SLD Workbook; the layer order comes from the Workbook's description of PHKLUS.

<!-- /generated:bank PHKLUS -->
