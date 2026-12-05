---
title: PHPSUM
summary: One entry per reconstructed particle, charged or neutral, with its momentum, origin and charge.
references:
  strauss1994mdst: "M. Strauss, *The SLD Mini-DST, Version 1.0*, SLD web documentation (March 1994), [web.archive.org copy](https://web.archive.org/web/20000119035549/http://www-sld.slac.stanford.edu:80/sldwww/mdst/mdst.html)."
---

PHPSUM is the particle summary: one entry per reconstructed particle, a charged track or a
neutral calorimeter cluster, with its momentum, the point at which the momentum is given and
its charge.

It is the family an analysis reads first, since every track and every neutral cluster
appears in it once. The 1994 mini-DST defined it as the list of particles for physics
analysis [@strauss1994mdst]. [PHPOINT](phpoint.md) links each entry to the track, cluster
and identification entries of the same particle. Besides the stored fields, the reader
returns `ptot`, the magnitude of the momentum.

![Byte map of a PHPSUM entry, 32 bytes after its id word.](../../figures/bank-phpsum.svg)

<!-- generated:bank PHPSUM -->
| # | Offset | Type | Field | Meaning | Basis |
|---|---|---|---|---|---|
| 1 | +0 | VAX F float | `px` | x momentum (GeV) of the particle at its track origin | template |
| 2 | +4 | VAX F float | `py` | y momentum (GeV) of the particle at its track origin | template |
| 3 | +8 | VAX F float | `pz` | z momentum (GeV) of the particle at its track origin | template |
| 4 | +12 | VAX F float | `x` | x position (cm) at which the momentum is given | template |
| 5 | +16 | VAX F float | `y` | y position (cm) at which the momentum is given | template |
| 6 | +20 | VAX F float | `z` | z position (cm) at which the momentum is given | template |
| 7 | +24 | VAX F float | `charge` | particle charge, stored as a real number | template |
| 8 | +28 | int32 | `status` | status bits, bit 0 (CUTFLAG) excludes the particle from jet and shape finding | template |

Table: Fields of PHPSUM.

Caveats:

- `px`: The 1994 memo speaks of a four-momentum, but the bank stores only the 3-momentum. The energy follows from a mass hypothesis. The template gives no unit. GeV is supported by the dilepton mass peak at M_Z in the dataset paper, whose event four-vectors come from PHPSUM.
- `x`: The README of jazelle 0.4.0 calls x, y, z a geometric event-vertex summary, which contradicts the template's per-particle position. The template gives no unit. The cm is supported by the impact-parameter cuts of the sld-resurrect analysis, set in cm.
- `charge`: The README of jazelle 0.4.0 calls it the total measured charge, which contradicts the template.
- `status`: CUTFLAG is a user flag set during analysis. Other bits are not documented.

<!-- /generated:bank PHPSUM -->
