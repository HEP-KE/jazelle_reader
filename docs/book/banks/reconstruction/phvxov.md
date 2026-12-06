---
title: PHVXOV
summary: The VXD3 hits of each track and of each vertex-detector-only candidate.
references:
  abe1997vxd3: "K. Abe et al., *Design and performance of the SLD vertex detector: a 307 Mpixel tracking system*, Nucl. Instrum. Meth. A **400** (1997) 287, [doi:10.1016/S0168-9002(97)01011-5](https://doi.org/10.1016/S0168-9002(97)01011-5)."
---

PHVXOV holds the VXD3 hits of one track candidate: a 16-byte header, then one 80-byte entry
per hit, mostly three hits, one per layer.

A bank either belongs to a PHCHRG track, whose id is its `link`, or is a
vertex-detector-only candidate with `link` 0. The CCD number runs from 1 to 96 over the 96
CCDs of the detector [@abe1997vxd3]: CCDs 1 to 24 form the inner layer, 25 to 56 the middle
and 57 to 96 the outer one, and an odd number marks the half of a ladder at negative z. The
PHVXOV banks close the record, after the [gap word](../../format/event-record.md#tail). The
reader returns the headers as `PHVXOV` and the hits as `PHVXOVHIT`, numbered 1 to n over the
record, with `phvxov_id` the id of their bank. jazelle 0.4.0 and earlier do not read them
([known issues](../../guide/known-issues.md#tail)).

![Byte map of a PHVXOV bank: the 16-byte header and one 80-byte hit.](../../figures/bank-phvxov.svg)

<!-- generated:bank PHVXOV -->
| # | Offset | Type | Field | Python | Meaning | Basis |
|---|---|---|---|---|---|---|
| 1 | header +0 | int32 | `id` | `id` | bank id: position of the bank in the record, 1..n_phvxov | plausible |
| 2 | header +4 | int32 | `n_hits` | `n_hits` | number of VXD hits in the bank (2..9 in the working sample, 1..11 in the full files); the tail parser steps over n_hits 80-byte hit entries | confirmed |
| 3 | header +8 | int32 | `link` | `phchrg_id` | PHCHRG id of the track the hits belong to; 0 for a VXD-only candidate | confirmed |
| 4 | header +12 | int32 | `n_hits_list` | not read | repeat of n_hits; one copy is the bank attribute and the other the converter's block-length word, and the data cannot tell which | confirmed |
| 5 | hit +0 | int16 | `ccd` | `ccd` | CCD number 1..96: layer 1 = 1..24, layer 2 = 25..56, layer 3 = 57..96; ladder = (ccd + 1) // 2 (12/16/20 ladders), odd = z &lt; 0 half, even = z > 0 half | confirmed |
| 6 | hit +2 | int16 | `mc_particle` | `mcpart_id` | MC: MCPART id of the particle that made the hit; -9999 for data and for MC hits without a generated particle | confirmed |
| 7 | hit +4 | int16 | `n_pixels` | `n_pixels` | cluster size in pixels (data 1..21, MC 1..66) | confirmed |
| 8 | hit +6 | int16 | `pulse_height` | `pulse_height` | cluster pulse height (summed ADC counts, 8..1075 in data) | confirmed |
| 9 | hit +8 | VAX F float | `x` | `x` | global hit x (cm), SLD frame (data: VXD axis at x = 0.03, y = 0.19 like the PHBM IP) | confirmed |
| 10 | hit +12 | VAX F float | `y` | `y` | global hit y (cm) | confirmed |
| 11 | hit +16 | VAX F float | `z` | `z` | global hit z (cm) | confirmed |
| 12 | hit +20 | VAX F float | `u` | `u` | local hit coordinate across the CCD (cm, 0..1.6), increasing with azimuth | confirmed |
| 13 | hit +24 | VAX F float | `v` | `v` | local hit coordinate along the CCD (cm, 0..8.0), measured from the CCD end at z ~ 0 | confirmed |
| 14 | hit +28 | VAX F float | `w` | `w` | local hit coordinate normal to the CCD (cm): the CCD surface height at (u, v); MC flat at -0.0013, data a measured shape map of -105..+190 um | plausible |
| 15 | hit +32 | VAX F float | `var_xx` | `var_xx` | global covariance xx (cm^2) = (2 sigma_u)^2 sin^2(phi_hit): an r-phi error rotated into x | confirmed |
| 16 | hit +36 | VAX F float | `cov_xy` | not read | always 0; xy slot of the packed covariance [xx, xy, xz, yy, yz, zz] | unknown |
| 17 | hit +40 | VAX F float | `cov_xz` | not read | always 0; xz slot of the packed covariance | unknown |
| 18 | hit +44 | VAX F float | `var_yy` | `var_yy` | global covariance yy (cm^2) = (2 sigma_u)^2 cos^2(phi_hit) | confirmed |
| 19 | hit +48 | VAX F float | `cov_yz` | not read | always 0; yz slot of the packed covariance | unknown |
| 20 | hit +52 | VAX F float | `var_zz` | `var_zz` | global covariance zz (cm^2) = (2 sigma_v)^2 | confirmed |
| 21 | hit +56 | VAX F float | `sigma_u` | `sigma_u` | cluster position error across the CCD (cm), 1.4..3.4 um; cap (pitch / sqrt(12)) \* 2^(-3/4) = 3.43295 um (MC) for a cluster one pixel wide in u | confirmed |
| 22 | hit +60 | VAX F float | `sigma_v` | `sigma_v` | cluster position error along the CCD (cm), 0.8..3.4 um (max 55 um); same cap as sigma_u | confirmed |
| 23 | hit +64 | 32 bits | `word_64` | not read | always 0 | unknown |
| 24 | hit +68 | VAX F float | `u_true` | `u_true` | MC: true local u of the hit (cm); 0 when mc_particle = -9999 and in all data | confirmed |
| 25 | hit +72 | VAX F float | `v_true` | `v_true` | MC: true local v of the hit (cm); 0 when mc_particle = -9999 and in all data | confirmed |
| 26 | hit +76 | VAX F float | `w_true` | `w_true` | MC: true local w (cm), constant -0.001195; 0 when there is no MC particle and in all data | plausible |

Table: Fields of PHVXOV.

Caveats:

- `link`: VXD-only candidates (link 0) can share hits with other banks and need not be distinct particles.
- `n_hits_list`: The label covers the value. The data cannot tell which of the two copies is the bank attribute and which the length word.
- `mc_particle`: About 3 in 10,000 MC hits carry an id that MCPART does not hold.
- `w`: Derived from the data alone. In data it is a fixed surface map of each CCD, and no physics check reaches it.
- `w_true`: A constant, so no physics check reaches it. 0 in all data.

<!-- /generated:bank PHVXOV -->

!!! warning "The stored hit errors are not unit pulls"
    The covariance diagonal of a hit is four times its squared cluster error, the error of
    a one-pixel cluster is capped below the measured residual, and the error along the CCD
    ignores the inclination of the track. Neither the stored errors nor the covariance can
    enter a track fit without calibration against the simulation truth. Where the factors
    come from, and how the inclination should enter the error along a CCD, is open.

<!-- generated:evidence PHVXOV -->
??? note "Evidence for each field"
    Header:

    - `id`, plausible: exact data identity, no physics test: id = entry + 1 and the per-record maximum id = n_phvxov in all 459,359 working and all 87,350 holdout banks; hi16 is 0 everywhere (upheld by all three final checks)
    - `n_hits`, confirmed: the tail parser steps over n_hits x 80 B in every bank; = PHCHRG nhitv of the linked track in 100% of linked banks (r=1.000, shuffled -0.002; holdout the same); popcount(vxdhit & 0xFFF) = n_hits in 99.92% data / 99.97% MC (holdout 99.91/99.97%); physics: n_hits &lt;= number of CCDs the linked helix crosses in 99.8%/99.9% (holdout 99.7%/99.9%), r=0.73/0.63 against 0.001 shuffled, and follows the layers in z acceptance (r=0.33, holdout 0.34, shuffled 0.002) (upheld by all three final checks)
    - `link`, confirmed. PHCHRG id of the track the hits belong to; 0 for a VXD-only candidate not attached to any stored track (in MC 45% hold only hits no generated particle made, and about 30% share a hit with another bank): nonzero links are unique PHCHRG ids and every nhitv > 0 track has exactly one bank; the hits lie on the helix hlxpar[link - 1] (\|dz\| median 3.2 um data / 2.1 um MC against 2.8 cm shuffled and 1.9 cm for another VXD-linked track of the event; shifting the index by +-1 leaves 2.5% of hits within 0.5 mm in z, against 99.8%) and on CCDs it crosses (99.9% against 3.5% for shuffled banks); the linked track is the nearest VXD-linked track for 99.98% of hits; all reproduced on the holdout. link = 0 banks are VXD-only candidates, not distinct particles: 97% are straight lines to the IP, but 29% (data) / 32% (MC) share a hit with another bank and 45% of MC link = 0 banks hold only hits without an MC particle (upheld by all three final checks)
    - `n_hits_list`, confirmed: identical to n_hits in every working and holdout bank, so the hit-count evidence carries over: = PHCHRG nhitv of the linked track (100%) and follows the layers in z acceptance (r=0.33, holdout 0.34, shuffled 0.002); the label covers the value only, nothing in the data tells which of +4 and +12 is the converter's length word (upheld by all three final checks)

    Hit:

    - `ccd`, confirmed: the CCD range gives the layer radius band in 100% of hits; CCDs (2k-1, 2k) share an azimuth (median gap 0.005 rad, (2k, 2k+1) are 0.38 rad apart) and the ladder steps are 2pi/12, 2pi/16, 2pi/20; parity agrees with sign(z_track - z_c) for 100% of linked hits more than 2 mm from the centre (r=0.785, shuffled 0.000; holdout 0.784); the even CCD sits 1.37 mm (data) / 1.15 mm (MC) further out; 99.9% of linked hits are on a CCD whose plane the linked helix crosses inside the active area, against 3.5% for shuffled banks; layer and face set in the track's vxdhit for 100%; all reproduced on the holdout (upheld by all three final checks)
    - `mc_particle`, confirmed: data -9999 everywhere; MC -9999 exactly when the truth words are zero; 99.97% (holdout 99.99%) are MCPART ids, and the hit lies on that particle's truth line (15 um median, 1.3 cm for id +-1); = linked imc in 99.3% (r=0.968, shuffled -0.002) and the vxdhit truth bit follows it in 99.94% (r=0.979); where it differs from imc the hit is 40 um from the mc_particle truth line and 580 um from the imc line, and the particle species predicts the hit charge as Bethe-Bloch requires (p 5.1x, K 2.0x the MIP level at 0.3-0.5 GeV, pi flat); -9999 MC hits are a separate low-charge population (1-pixel median PH 10, holdout 8, against 46 with a particle) (upheld by all three final checks)
    - `n_pixels`, confirmed: grows with \|tan(lambda)\| of the linked track (r=0.290, holdout 0.297, shuffled 0.001; median 2 -> 4 from \|tanl\| &lt; 0.25 to > 2); 1-pixel clusters sit at pixel centres in u and v (coherence 0.97 data with the pitch from the hit's own cap, 0.995-0.998 MC) with sigma_u = sigma_v = cap (100%), clusters of 4+ pixels do not (0.09-0.27); bounding-box area and maximum extent are refuted by the error patterns of 3-pixel and 2-pixel clusters (upheld by all three final checks)
    - `pulse_height`, confirmed: rises with path length sqrt(1+tan^2 lambda) of the linked track (log-log r=0.225 working and holdout, shuffled 0.000); MC charge per path length follows Bethe-Bloch for the hit's own particle (proton median 484 -> 54 from p 0.1-0.3 to 1.5-3 GeV, kaon 206 -> 53, pion flat, MIP level about 50); the minimum rises with n_pixels (working data 8, 10, 13, 19, 25 for 1..5 pixels, holdout 3-pixel minimum 10), as for a sum over pixels above threshold and not the maximum pixel; pulse_height >= 3.3 n_pixels in every hit of both samples (upheld by all three final checks)
    - `x`, confirmed: cos(phi_hit) against the linked straight-line azimuth r=1.000 (shuffled 0.001); \|r dphi\| after the 0.60 T bend median 7.1 um data / 4.0 um MC against 5.7 cm shuffled and 5.4 cm for another track of the event (holdout 7.2/4.0 um); MC azimuth agrees with the MCPART truth line to 14 um; (f12, f8) or a flipped y give 1.55 rad, so order and sign are unique; data VXD axis (0.034, 0.192) working, (0.026, 0.190) holdout (upheld by all three final checks)
    - `y`, confirmed: as x, since the azimuth tests use both coordinates; layer circles r=2.82/3.83/4.83 cm (data), holdout 2.807/3.821/4.830 (data) and 2.773/3.840/4.852 (MC); var_xx/(var_xx+var_yy) = sin^2 atan2(f12, f8) to 1.5e-8 pins the slot (upheld by all three final checks)
    - `z`, confirmed: = the linked straight-line z at the hit radius: \|dz\| median 3.2 um data / 2.1 um MC against 2.8 cm shuffled and 1.9 cm for another track of the event, r=1.000 (holdout 3.2/2.2 um, 99.8% below 0.5 mm); MC z agrees with the mc_particle truth line to 15 um; MC link = 0 hits follow their particle's truth line (r=0.988, holdout 0.992); v follows \|z - z_c\| on every CCD (r >= 0.9999) (upheld by all three final checks)
    - `u`, confirmed: follows the linked track's tangential position on the CCD (r=0.996, shuffled -0.001; holdout the same); the PHCHRG vxdhit sub-layer bit, an independent bank, splits at u_nom = 0.8 cm of the design geometry (r=-0.845, holdout -0.849; data misclassification 1.5% against 8.9% with the stored u; predicted 12-bit mask = vxdhit in 95.8%/98.2% of banks against 3-4% shuffled); 1-pixel and u-capped 2-pixel clusters at pixel centres; helix-plane intersection agrees to 5.2 um data / 4.0 um MC (fitted planes, so mostly a re-test of x, y, z); u rises with azimuth and falls with radius on all 96 CCDs in both kinds; (x, y, z) is an exact unit-gradient affine function of (u, v, w) per (run, CCD), not per file (some 1996 files break it by 18-361 um) (upheld by all three final checks)
    - `v`, confirmed: MC v = z + 0.05 (even CCD) and -z + 0.05 (odd CCD) exactly; follows +-z of the linked track (r=1.000 after per-CCD centring, shuffled 0.000; holdout the same); helix-plane intersection agrees to 6.9 um data / 2.0 um MC; 1-pixel clusters on the pixel grid (MC 0.998 against 0.28 for v_true; data 0.63 at 20 um and 0.97 with the pitch from the hit's cap, 0.99977 x 20 um in 1997-98); v follows \|z - z_c\| on every CCD (min r 0.9999), so it runs from the end near the VXD centre on both faces (upheld by all three final checks)
    - `w`, plausible: data-derived only: MC w = -0.0013 in every hit; data w is a fixed surface map (rms 0.37 um within 0.5 mm cells per file, 0.6 um across periods, against 20 um across a CCD), and the holdout data w equals the working cell-mean map to 0.93 um rms (r=0.9993, shuffled -0.002); needed for the exact per-(run, CCD) affine map (13 um residual without it); w does not move with the per-file alignment, which rules out an alignment-derived coordinate; no physics check reaches it, the bows (rms 18.5 um) show no gravity sag (p=0.86, 0.73) (upheld by all three final checks)
    - `var_xx`, confirmed: var_xx/(var_xx+var_yy) = sin^2 of the hit azimuth about the SLD origin to 1.5e-8 (2.2e-2 about the data VXD axis, 8.7e-2 for the CCD u direction); share against sin^2(phi0) of the linked track r=0.983 (shuffled 0.001, holdout 0.983); var_xx + var_yy = 4 sigma_u^2 exactly; MC truth: r(\|x - x_true\|, sqrt(var_xx)) = 0.482 against 0.002 and rms dx follows sqrt(var_xx) across sin^2 phi bins, with pull width 0.48 from the factor 4; lower-triangle packing is ruled out (upheld by all three final checks)
    - `cov_xy`, unknown: zero in every working and holdout hit, data and MC; the slot name follows from the upper-triangle packing of the nonzero diagonal (not assessed in the final checks, as an unknown field)
    - `cov_xz`, unknown: zero in every working and holdout hit, data and MC; the slot name follows from the upper-triangle packing (not assessed in the final checks, as an unknown field)
    - `var_yy`, confirmed: complement of var_xx: var_yy/(var_xx+var_yy) = cos^2 of the hit azimuth about the SLD origin; share against cos^2(phi0) of the linked track r=0.983 (shuffled 0.001, holdout 0.983); MC truth: r(\|y - y_true\|, sqrt(var_yy)) = 0.482 against -0.001, rms dy follows sqrt(var_yy) across sin^2 phi bins, pull width 0.47 (upheld by all three final checks)
    - `cov_yz`, unknown: zero in every working and holdout hit, data and MC; the slot name follows from the upper-triangle packing (not assessed in the final checks, as an unknown field)
    - `var_zz`, confirmed: var_zz = 4 sigma_v^2 exactly (var_zz/sigma_u^2 spreads by 6), so it inherits sigma_v's evidence; MC truth: r(\|z - z_true\|, sqrt(var_zz)) = 0.163 against 0.002, pull width 0.63; against \|tan lambda\| of the linked track r=-0.355 working and -0.325 holdout (threshold 0.3, shuffled 0.000), weaker in data (holdout -0.23, 1996 -0.10) (upheld by all three final checks)
    - `sigma_u`, confirmed: MC pull width of (u - u_true)/sigma_u 0.92-1.06 across \|tan lambda\| bins (holdout the same); r(\|u - u_true\|, sigma_u) = 0.351 (holdout 0.356, shuffled -0.002), and the true residual width rises with the sigma_u tercile in every \|tan lambda\| bin; MC 1-pixel cap = (20 um/sqrt 12) 2^-0.75 to 8e-8; data caps 0.999765-0.999828 of it, one value per layer and calibration epoch, reproduced on the holdout; u-capped 2-pixel clusters have u on a pixel centre (0.98-0.995) and v not (0.49-0.55); caveat: 1-pixel clusters have a true rms \|u - u_true\| of 4.99 um against the 3.43 um cap (upheld by all three final checks)
    - `sigma_v`, confirmed: MC pull width of (v - v_true)/sigma_v 0.91 for \|tan lambda\| &lt; 0.3 (holdout 0.91), rising to 1.96 and 3.4 at \|tan lambda\| 0.8-1.5 and > 1.5, so it understates the v error of inclined tracks; falls with \|tan lambda\| of the linked track (r=-0.477 working, -0.481 holdout, shuffled 0.000; holdout -0.44 data / -0.52 MC); v-capped 2-pixel clusters have v on a pixel centre (0.98-0.999) and u not (0.41-0.52); var_zz = 4 sigma_v^2 exactly (outcome of the final checks not recorded; label from the working-sample tests, and every expectation on it passes on the holdout)
    - `word_64`, unknown: zero in every working and holdout hit, data and MC (outcome of the final checks not recorded)
    - `u_true`, confirmed: follows the linked track's tangential position like u (r=0.997 working and holdout, shuffled -0.002); \|u - u_true\| &lt; 50 um in 99.998% of MC truth hits, 68% half-width 2.7 um; mapped through the per-CCD MC affine map it gives an x_true whose distance to x follows sqrt(var_xx) (r=0.482); zero exactly when mc_particle = -9999 and in all data (outcome of the final checks not recorded; label from the working-sample tests, and every expectation on it passes on the holdout)
    - `v_true`, confirmed: the true z it implies, +-(v_true - 0.05), equals MCHEAD ipz + R pz/pt of the MCPART particle mc_particle (r=0.994 working and holdout, shuffled 0.002, median 15 um; MCPART id +-1 gives 1.3 cm); off the pixel grid (coherence 0.28 against 0.999 for v), as a true position should be; zero exactly when there is no MC particle (outcome of the final checks not recorded; label from the working-sample tests, and every expectation on it passes on the holdout)
    - `w_true`, plausible: data-derived only: takes the values -0.001195 and 0, zero together with u_true and v_true except in 6 of 568k working and 2 of 149k holdout MC hits; a constant, so no physics check reaches it (outcome of the final checks not recorded; label from the working-sample tests, and every expectation on it passes on the holdout)

<!-- /generated:evidence PHVXOV -->
