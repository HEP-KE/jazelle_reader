---
title: PHCRID
summary: Particle identification from the Cherenkov ring imaging detector, with a block for each radiator.
references:
  junk1995compress: "T. Junk, *The Compressed MiniDST*, SLD web documentation (December 1995), [web.archive.org copy](https://web.archive.org/web/20000417071834/http://www-sld.slac.stanford.edu:80/sldwww/compress.html)."
---

PHCRID carries the identification from the Cherenkov ring imaging detector (CRID) for one
charged track: a 16-byte head, then one block for the liquid radiator and one for the gas
radiator.

A radiator block is stored in its full 36-byte form, with log-likelihoods for the electron,
muon, pion, kaon and proton hypotheses and photon counts, when the radiator's return code is
not negative, and otherwise in a 4-byte form. Two bits of the first word say which forms
follow [@junk1995compress], so an entry has 24, 56 or 88 bytes. The combined log-likelihood
of a hypothesis is the sum of the two blocks' values and the normalization
[@junk1995compress].

The reader returns the blocks as `liq` and `gas`, each a CRIDHYP whose log-likelihoods are a
PIDVEC with the fields `e`, `mu`, `pi`, `k` and `p`, and the combined log-likelihoods as
`llik`.

![Byte map of the PHCRID head, 16 bytes, which two radiator blocks follow.](../../figures/bank-phcrid.svg)

<!-- generated:bank PHCRID -->
| # | Offset | Type | Field | Meaning | Basis |
|---|---|---|---|---|---|
| 1 | +0 | int32 | `ctlword` | Bits 0-15 entry id; bit 16 liquid block full; bit 17 gas block full; bits 0-15: id; bit 16: liquid block present; bit 17: gas block present | reader only |
| 2 | +4 | VAX F float | `norm` | Normalisation added equally to the five combined log-likelihoods. | memo |
| 3 | +8 | int16 | `rc` | Return code of the CRID reconstruction for this track. | reader only |
| 4 | +10 | int16 | `geom` | Geometry region or geometry version flag; the C++ header and source disagree. | reader only |
| 5 | +12 | int16 | `trkp` | Track pointer or index, or a momentum bin; the C++ header and source disagree. | reader only |
| 6 | +14 | int16 | `nhits` | Number of Cherenkov photon hits associated with the track. | reader only |

Table: Fields of PHCRID.

Caveats:

- `rc`: Bit meanings undocumented.
- `geom`: The C++ header gives the barrel or endcap region, the C++ source a geometry version or status. Values look like bit flags.
- `trkp`: In data it is neither the track id nor correlated with the track momentum.
- `nhits`: The C++ header says liquid plus gas hits, but in data it is mostly not the sum of the two block counts.

<!-- /generated:bank PHCRID -->

## Radiator blocks {: #cridhyp }

Each radiator block has the layout below, in its full or its reduced form.

![Byte map of a radiator block (CRIDHYP) in its full and reduced forms.](../../figures/bank-cridhyp.svg)

<!-- generated:bank CRIDHYP -->
| # | Offset | Type | Field | Meaning | Basis |
|---|---|---|---|---|---|
| 1 | full form +0 | 5 x VAX F float | `llik` | Log-likelihoods of the e, mu, pi, K and p hypotheses for this radiator. | memo |
| 2 | full form +20 | int16 | `rc` | Radiator return code; negative means no likelihoods are stored (reduced form). | memo |
| 3 | full form +22 | int16 | `nhits` | Number of Cherenkov photon hits associated with the track in this radiator. | reader only |
| 4 | full form +24 | int32 | `besthyp` | Best particle hypothesis. | reader only |
| 5 | full form +28 | int16 | `nhexp` | Expected number of hits for the best hypothesis. | reader only |
| 6 | full form +30 | int16 | `nhfnd` | Number of expected hits that were found. | reader only |
| 7 | full form +32 | int16 | `nhbkg` | Number of hits attributed to background. | reader only |
| 8 | full form +34 | int16 | `mskphot` | Mask of photons masked out or shared with other tracks. | reader only |
| 9 | reduced form +0 | int16 | `rc` | Radiator return code; negative means no likelihoods are stored (reduced form). | memo |
| 10 | reduced form +2 | int16 | `nhits` | Number of Cherenkov photon hits associated with the track in this radiator. | reader only |

Table: Fields of a CRID radiator block.

Caveats:

- `llik`: The memo speaks of five particle hypotheses without naming them; the names and their order are the reader's.
- `besthyp`: The encoding in the C++ header reads like a guess; the field is zero in all data examined.
- `nhexp`: Stored values are far larger than plausible photon counts; scale or meaning unknown.
- `mskphot`: Reader comment reads like a guess; encoding undocumented.

<!-- /generated:bank CRIDHYP -->
