---
title: PHWIC
summary: Muon identification in the warm iron calorimeter, one entry per charged track.
---

PHWIC identifies muons in the warm iron calorimeter (WIC), the instrumented flux return.
Each entry belongs to one charged track and holds the hit pattern in the iron, the number
of layers the track was expected to reach and how far beyond it went, a fit of the track in
the iron, and the match between that fit and the drift-chamber track.

The last two bytes of an entry are not read. In MC, [PHWMC](../truth/phwmc.md) attributes
the hits of each PHWIC track to simulated particles.

![Byte map of a PHWIC entry, 140 bytes after its id word; the last two bytes are not read.](../../figures/bank-phwic.svg)

<!-- generated:bank PHWIC -->
| # | Offset | Type | Field | Meaning | Basis |
|---|---|---|---|---|---|
| 1 | +0 | int16 | `idstat` | Muon-identification status code. | reader only |
| 2 | +2 | int16 | `nhit` | WIC hits, or WIC layers hit, associated with the track. | reader only |
| 3 | +4 | int16 | `nhit45` | Hits in the 45-degree stereo strips. | reader only |
| 4 | +6 | int16 | `npat` | Number of WIC hit patterns found. | reader only |
| 5 | +8 | int16 | `nhitpat` | Number of hits in the chosen WIC pattern. | reader only |
| 6 | +10 | int16 | `syshit` | WIC subsystem hit flags (barrel, endcap). | reader only |
| 7 | +12 | VAX F float | `qpinit` | Track charge over momentum on entering the WIC, 1/GeV. | reader only |
| 8 | +16 | VAX F float | `t1` | x component of the unit track direction in the WIC. | reader only |
| 9 | +20 | VAX F float | `t2` | y component of the unit track direction in the WIC. | reader only |
| 10 | +24 | VAX F float | `t3` | z component of the unit track direction in the WIC. | reader only |
| 11 | +28 | int32 | `hitmiss` | Bit mask of hit and missed WIC layers along the track. | reader only |
| 12 | +32 | VAX F float | `itrlen` | Material traversed by the track, probably in interaction lengths. | reader only |
| 13 | +36 | int16 | `nlayexp` | Number of WIC layers the track is expected to reach. | reader only |
| 14 | +38 | int16 | `nlaybey` | Number of layers hit beyond the expected penetration depth. | reader only |
| 15 | +40 | VAX F float | `missprob` | Misidentification probability, that a non-muon gives this pattern. | reader only |
| 16 | +44 | int32 | `phwicid` | WIC cluster id, or a link to the PHCHRG track; the C++ header and source disagree. | reader only |
| 17 | +48 | int16 | `nhitshar` | Number of WIC hits shared with another track. | reader only |
| 18 | +50 | int16 | `nother` | Number of other nearby hits or clusters not assigned to the track. | reader only |
| 19 | +52 | int32 | `hitsused` | Hits used in the WIC track fit, as a mask or count. | reader only |
| 20 | +56 | 3 x VAX F float | `pref1` | Reference vector of the WIC track; the reader calls it a point (x, y, z). | reader only |
| 21 | +68 | 4 x VAX F float | `pfit` | Parameters of the track fit within the WIC. | reader only |
| 22 | +84 | 10 x VAX F float | `dpfit` | Error matrix of pfit, the 10 elements of a symmetric 4x4 matrix. | reader only |
| 23 | +124 | VAX F float | `chi2` | Chi-squared of the WIC track fit. | reader only |
| 24 | +128 | int16 | `ndf` | Degrees of freedom of the WIC track fit. | reader only |
| 25 | +130 | int16 | `punfit` | Points left out of the WIC fit, as a count or status. | reader only |
| 26 | +132 | VAX F float | `matchChi2` | Chi-squared of the match between the drift-chamber track and the WIC track. | reader only |
| 27 | +136 | int16 | `matchNdf` | Degrees of freedom of the track-WIC match. | reader only |

Table: Fields of PHWIC.

Caveats:

- `idstat`: Codes are undocumented; in the data checked it equals PHCHRG mustat of the matched track.
- `nhit`: The C++ header counts layers hit, the C++ source hits.
- `nhit45`: The C++ source comment ('e.g., 45-degree') reads like a guess.
- `syshit`: The C++ header gives a barrel/endcap/octant mask, the C++ source 'flag or counter'. Both read like guesses.
- `qpinit`: The C++ source says 'from tracking'. In data the sign matches the track and \|q/p\| exceeds the vertex value.
- `t1`, `t2`, `t3`: The vector (t1, t2, t3) has unit length and follows the MC particle direction (decoding check).
- `itrlen`: The C++ header says interaction length, the C++ source 'interaction length/track length'. Units unclear.
- `missprob`: Definition undocumented; the C++ header specifies hadron punch-through.
- `phwicid`: In data it is a small integer, neither the entry id nor the track id.
- `nother`: The comments of the C++ header and source differ in detail.
- `hitsused`: Encoding undocumented; its bit count is not nhitpat or nhit.
- `pref1`: It has unit length in data, so it is not a position in cm.
- `pfit`: Parametrisation undocumented.
- `dpfit`: Element order undocumented.
- `punfit`: Values in data are too large for a count of discarded points; meaning unclear.

<!-- /generated:bank PHWIC -->
