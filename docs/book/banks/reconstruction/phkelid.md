---
title: PHKELID
summary: Electron identification from the calorimeter, one entry per evaluated track.
references:
  strauss1994mdst: "M. Strauss, *The SLD Mini-DST, Version 1.0*, SLD web documentation (March 1994), [web.archive.org copy](https://web.archive.org/web/20000119035549/http://www-sld.slac.stanford.edu:80/sldwww/mdst/mdst.html)."
  junk1995compress: "T. Junk, *The Compressed MiniDST*, SLD web documentation (December 1995), [web.archive.org copy](https://web.archive.org/web/20000417071834/http://www-sld.slac.stanford.edu:80/sldwww/compress.html)."
---

PHKELID identifies electrons from their showers. It has one entry per charged track that
was evaluated: the angular and momentum match between the track and its cluster, the
energies of the electromagnetic layers and the first hadronic layer, and energy sums in
windows of towers around the track.

Its first word holds its own id in the low half and the id of its PHCHRG track in the high
half, which the reader returns as `phchrg_id`. PHKELID replaced PHKTRK, the
electron-identification bank of the 1994 mini-DST, as a PHPOINT pointer
[@strauss1994mdst; @junk1995compress], and the PHKTRK count is 0 in every readable record
([the data block](../../format/event-record.md#stream-order)).

![Byte map of a PHKELID entry, 96 bytes.](../../figures/bank-phkelid.svg)

<!-- generated:bank PHKELID -->
| # | Offset | Type | Field | Python | Meaning | Basis |
|---|---|---|---|---|---|---|
| 1 | +0 | uint32 | `header` | `id`, `phchrg_id` | Bits 0-15 entry id; bits 16-31 id of the evaluated PHCHRG track; bits 0-15: id; bits 16-31: PHCHRG id | reader only |
| 2 | +4 | int16 | `idstat` | `idstat` | Electron-identification status code of the track. | reader only |
| 3 | +6 | int16 | `prob` | `prob` | Probability or confidence level of the electron hypothesis, as a 16-bit integer. | reader only |
| 4 | +8 | VAX F float | `phi` | `phi` | Azimuth at the calorimeter, of the extrapolated track or of the cluster; radians. | reader only |
| 5 | +12 | VAX F float | `theta` | `theta` | Polar angle at the calorimeter, of the extrapolated track or of the cluster; radians. | reader only |
| 6 | +16 | VAX F float | `qp` | `qp` | Charge over momentum of the track, 1/GeV. | reader only |
| 7 | +20 | VAX F float | `dphi` | `dphi` | Uncertainty of the phi match, or track-cluster phi difference; radians. | reader only |
| 8 | +24 | VAX F float | `dtheta` | `dtheta` | Uncertainty of the theta match, or track-cluster theta difference; radians. | reader only |
| 9 | +28 | VAX F float | `dqp` | `dqp` | Uncertainty of qp, 1/GeV. | reader only |
| 10 | +32 | VAX F float | `tphi` | `tphi` | Azimuth from the track extrapolation, or of the cluster centroid; radians. | reader only |
| 11 | +36 | VAX F float | `ttheta` | `ttheta` | Polar angle from the track extrapolation, or of the cluster centroid; radians. | reader only |
| 12 | +40 | VAX F float | `isolat` | `isolat` | Isolation of the candidate, the energy around the cluster; units undocumented. | reader only |
| 13 | +44 | VAX F float | `em1` | `em1` | Energy in LAC EM1 associated with the track. | reader only |
| 14 | +48 | VAX F float | `em12` | `em12` | Energy in LAC EM1 plus EM2 associated with the track. | reader only |
| 15 | +52 | VAX F float | `dem12` | `dem12` | Uncertainty of em12. | reader only |
| 16 | +56 | VAX F float | `had1` | `had1` | Energy in LAC HAD1, used to reject hadrons. | reader only |
| 17 | +60 | VAX F float | `emphi` | `emphi` | Azimuth of the EM shower centroid, or the shower width in phi. | reader only |
| 18 | +64 | VAX F float | `emtheta` | `emtheta` | Polar angle of the EM shower centroid, or the shower width in theta. | reader only |
| 19 | +68 | VAX F float | `phiwid` | `phiwid` | Width of the EM shower in phi; units undocumented. | reader only |
| 20 | +72 | VAX F float | `thewid` | `thewid` | Width of the EM shower in theta; units undocumented. | reader only |
| 21 | +76 | VAX F float | `em1x1` | `em1x1` | EM energy in the single tower at the track. | reader only |
| 22 | +80 | VAX F float | `em2x2a` | `em2x2a` | EM energy in a 2x2 tower window, variant a. | reader only |
| 23 | +84 | VAX F float | `em2x2b` | `em2x2b` | EM energy in a 2x2 tower window, variant b. | reader only |
| 24 | +88 | VAX F float | `em3x3a` | `em3x3a` | EM energy in a 3x3 tower window, variant a. | reader only |
| 25 | +92 | VAX F float | `em3x3b` | `em3x3b` | EM energy in a 3x3 tower window, variant b. | reader only |

Table: Fields of PHKELID.

Caveats:

- `idstat`: Codes are undocumented; in the data checked it equals PHCHRG estat of the same track.
- `prob`: Integer scale undocumented; -32768 occurs as a sentinel.
- `phi`: The C++ header gives the track azimuth at the calorimeter face, the C++ source the measured cluster azimuth. A data check of theta favours the track.
- `theta`: The C++ header gives the track polar angle at the calorimeter face, the C++ source the measured cluster polar angle. In data it follows the track closely.
- `dphi`, `dtheta`: The C++ header calls them the errors of the phi and theta match, the C++ source the track-cluster differences. Values are small and positive, as for errors.
- `tphi`: The C++ header gives the cluster centroid azimuth, the C++ source the expected azimuth from the track extrapolation. In data it is not the cluster centroid.
- `ttheta`: The C++ header gives the cluster centroid polar angle, the C++ source the expected value from the track extrapolation. In data it matches the track.
- `isolat`: -1 occurs as a sentinel; the window and units are not documented.
- `em1`: Units and summation region undocumented; it differs from PHKLUS elayer EM1 of the matched cluster.
- `em12`: Units and summation region undocumented.
- `emphi`: The C++ header gives a phi width, the C++ source the centroid azimuth. Values span 0 to 2pi near the cluster azimuth, as for a centroid.
- `emtheta`: The C++ header gives a theta width, the C++ source the centroid polar angle. Values lie near the cluster polar angle, as for a centroid.
- `phiwid`: Values reach several units, so probably not radians.
- `thewid`: Values reach several units and are occasionally negative; definition unclear.
- `em1x1`: Layer undocumented; in data it behaves as an EM1 sum.
- `em2x2a`, `em2x2b`, `em3x3a`, `em3x3b`: The C++ header calls the 2x2 windows configurations A and B and the 3x3 windows the shower core and an extended block; the C++ source calls both pairs offsets A and B. In data the a sums follow EM1 and the b sums EM2.

<!-- /generated:bank PHKELID -->
