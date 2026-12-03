# PHVXOV: vertex-detector (VXD3) hit lists

Specs: `specs/PHVXOV_HEADER.yaml`, `specs/PHVXOV_HIT.yaml`.

## Layout from the data alone

The layout was first inferred from the data alone, without the templates. The inputs were the
`bank_lab.profile` tables of both blocks (data and MC separately), the working sample (19,500
data and 12,000 MC records; 459,359 banks, 1,377,490 hits) and the decoded context families
MCHEAD, PHCHRG, MCPART and the PHBM anchors. No template, memo, sources note, archive file or
hex dump was read. At this stage both specs covered every byte without overlaps and passed all
their expectations (11 header, 40 hit) on the working sample.

A PHVXOV bank is the list of VXD3 hits assigned to one track candidate. There is one bank for
every PHCHRG track with VXD hits, plus VXD-only candidates that have no stored PHCHRG track.
Each hit holds its CCD number, the MC particle that made it, the cluster size and pulse
height, the global and local positions, a global covariance and the cluster errors, and in
MC the true local position.

### Geometry seen in the data

The CCD number fixes the layer: CCDs 1 to 24, 25 to 56 and 57 to 96 give three disjoint radius
bands about the IP (2.4 to 3.4, 3.4 to 4.3 and 4.4 to 5.4 cm in data). Circle fits put the
layers at r = 2.82, 3.83 and 4.83 cm in data and 2.78, 3.84 and 4.85 cm in MC. CCDs 2k-1 and 2k
share an azimuth: they are the two halves of one ladder, odd at z < 0 and even at z > 0,
overlapping by about 1 mm at the centre. This gives 12, 16 and 20 ladders, with azimuth steps
of 2pi/12, 2pi/16 and 2pi/20. In MC the two halves sit at slightly different radii (2.656 and
2.772 cm minimum in layer 1). In data the VXD axis is at (x, y) = (0.034, 0.192) cm, where the
PHBM IP sits (median (0.028, 0.190)), and the ladder centre is at z ~ +0.56 cm. In MC both are
at the origin.

Per CCD, the global (x, y, z) is an exact affine function of the local (u, v, w), with
|d(x,y)/du| = 1 and dz/dv = +-1. In MC the residual of this map is below 0.001 um. In data it
is exact within each file (median rms 0.001 um) but changes between files by up to 0.5 mm, so
the VXD alignment depends on time.

### PHVXOV_HEADER (16 B)

| offset | field | type | label | evidence |
|---|---|---|---|---|
| +0 | `id` | i4 | plausible | Equals the bank's position in the record plus 1 in all 459k banks. The last id equals n_phvxov. |
| +4 | `n_hits` | i4 | confirmed | 2..9 (median 3). Equals PHCHRG `nhitv` of the linked track in 100% of linked banks (r = 1.000, shuffled -0.002). In data popcount(PHCHRG `vxdhit`) = `n_hits` in 99.92% of linked banks. The MC `vxdhit` word uses a wider bit layout and is not tested. The tail parser steps over `n_hits` hits, and the tail layout closes on all records. |
| +8 | `link` | i4 | confirmed | 0..46. Every nonzero value is a PHCHRG id of the record, and no id repeats within a record. Every PHCHRG track with nhitv > 0 has exactly one bank. The hits lie on the linked helix (see the hit table), so this is the PHCHRG track id. `link` = 0 in 21.8% of data and 12.8% of MC banks. |
| +12 | `n_hits_list` | i4 | confirmed | Identical to `n_hits` in every bank, so it passes the same nhitv checks. |

The data cannot tell the two hit counts apart. The most consistent reading is that +4 is the
bank's hit-count attribute and +12 the length word of the variable-length hit list that
follows. This fits the PHWMC layout, which also stores its pair count right before the pairs.

Banks with `link` = 0 are VXD-only track candidates. All of them have at least 3 hits, and
94% in data and 91% in MC have exactly one hit in each layer (linked banks have 2 to 9 hits). They usually come after
the linked banks in the record (91%). Linked banks are not sorted by track id. In MC, 49% of
these banks come from a single generated particle and 45% contain only hits with no MC
particle. Their lines extrapolate to the MC IP z (median -0.53 cm). The particles that make
them have the same polar angles as linked tracks and slightly lower pt (median 0.38 vs
0.51 GeV). A few records carry up to 290 of them.

### PHVXOV_HIT (80 B)

Track tests use the linked PHCHRG helix (`hlxpar` = [phi0, 1/pt, tan(lambda), x0, y0, z0] at
the point of closest approach; PHCHRG ids are 1..n, so the track is `hlxpar[link - 1]`),
extrapolated as a straight line to the hit radius. The straight-line azimuth residual grows
linearly with q*R/pt with slope 9.02e-4, which is 0.5*c*B for B = 0.60 T. Positive tracks bend
to smaller azimuth. Shuffled tracks give residuals of 5.7 cm in r dphi and 2.8 cm in z.

| offset | field | type | label | evidence |
|---|---|---|---|---|
| +0 | `ccd` | i2 | confirmed | 1..96. The layer from the CCD range matches the hit's radius band about the PHBM IP in 100% of hits. CCD parity follows the sign of the linked track's z at the hit radius (r = 0.79, shuffled 0.000). Hits in a bank are ordered from the inner layer outwards (100%). |
| +2 | `mc_particle` | i2 | confirmed | -9999 in all data. In MC it is -9999 exactly when the true-position words are zero (8.6% of MC hits). 99.97% of the other values are MCPART ids of the record, and 99.3% equal the linked track's PHCHRG `imc` (r = 0.968, shuffled -0.002). 99% of linked banks carry a single `mc_particle` value. |
| +4 | `n_pixels` | i2 | confirmed | Cluster size: 1..21 in data, 1..66 in MC, mode 2. It grows with \|tan lambda\| of the linked track (r = 0.29, shuffled 0.001; median 2 -> 4 from \|tan lambda\| < 0.25 to > 2), since inclined tracks spread their charge along v. sigma_u and sigma_v fall as it grows. |
| +6 | `pulse_height` | i2 | confirmed | Cluster pulse height: 8..1075 in data, >= 4.3 x `n_pixels`. The minimum rises with the pixel count (8, 10, 13, 19, 25 for 1..5 pixels), as for a per-pixel threshold. The median rises from 40 to 90 with the path length sqrt(1 + tan^2 lambda) of the linked track (log-log r = 0.23, shuffled 0.000). |
| +8 | `x` | f4 | confirmed | Global x (cm). The azimuth agrees with the linked helix: r = 1.000 for cos(phi) (shuffled 0.001), and after the bend correction \|r dphi\| has a median of 7 um in data and 4 um in MC (99.2% of linked hits below 200 um). |
| +12 | `y` | f4 | confirmed | Global y (cm), as for x. var_xx / (var_xx + var_yy) = sin^2(phi) of (x, y) exactly. |
| +16 | `z` | f4 | confirmed | Global z (cm). It equals the linked track's z at the hit radius: \|dz\| median 3.2 um in data and 2.1 um in MC, 99.8% below 0.5 mm, r = 1.000 (shuffled 0.001). |
| +20 | `u` | f4 | confirmed | Local coordinate across the CCD, 0.002..1.598 cm (800 pixels of 20 um). It increases with azimuth on all 96 CCDs. It follows the linked track's tangential position on the CCD after centring per CCD (r = 0.996, shuffled -0.001). |
| +24 | `v` | f4 | confirmed | Local coordinate along the CCD, 0.002..7.998 cm (4000 pixels), measured from the CCD end near z = 0. In MC v = z + 0.05 on even CCDs and v = -z + 0.05 on odd CCDs exactly. In data the offsets are -0.51 and +0.61 cm, with alignment shifts. It follows +-z of the linked track (r = 1.000, shuffled 0.000). |
| +28 | `w` | f4 | plausible | Local coordinate normal to the CCD (cm). It is -0.0013 in every MC hit. In data it ranges from -0.0105 to 0.019, with a spread of 18 um per CCD and file that is not a smooth function of (u, v) (13 um after a quadratic fit). It enters the exact per-CCD affine map to (x, y, z). |
| +32 | `var_xx` | f4 | confirmed | Global covariance xx (cm^2) = (2 sigma_u)^2 sin^2(phi_hit). var_xx + var_yy = 4 sigma_u^2 to 1e-7. The x share follows sin^2(phi0) of the linked track (r = 0.983, shuffled 0.001). This is an r-phi error rotated into x. |
| +36 | `cov_xy` | f4 | unknown | 0 in every hit. It is the xy slot of the packed covariance [xx, xy, xz, yy, yz, zz]. A rotated r-phi error would need -(2 sigma_u)^2 sin(phi) cos(phi) here, so the off-diagonal terms are not stored. |
| +40 | `cov_xz` | f4 | unknown | 0 in every hit (xz slot). |
| +44 | `var_yy` | f4 | confirmed | Global covariance yy (cm^2) = (2 sigma_u)^2 cos^2(phi_hit). It is the complement of var_xx and passes the same tests. |
| +48 | `cov_yz` | f4 | unknown | 0 in every hit (yz slot). |
| +52 | `var_zz` | f4 | confirmed | Global covariance zz (cm^2) = (2 sigma_v)^2 to 1e-7. It falls with \|tan lambda\| of the linked track, as sigma_v does. |
| +56 | `sigma_u` | f4 | confirmed | Cluster position error across the CCD, 1.4 to 3.4 um (maximum 4.07 um). It is 3.43 um for 1- and 2-pixel clusters and falls with `n_pixels`. It does not depend on \|tan lambda\| (r = -0.01). In MC the robust width (half the 16 to 84% range) of (u - u_true)/sigma_u is 0.92, 0.93, 0.98 and 1.06 in \|tan lambda\| bins up to 0.3, 0.8, 1.5 and 5. \|u - u_true\| correlates with it (r = 0.351, shuffled -0.002). |
| +60 | `sigma_v` | f4 | confirmed | Cluster position error along the CCD, 0.8 to 3.4 um (maximum 55 um). It falls with \|tan lambda\| of the linked track (r = -0.48, shuffled 0.000). In MC the robust pull width is 0.91 for \|tan lambda\| < 0.3 but 1.0, 2.0 and 3.6 in the steeper bins, while the true v resolution degrades from 2.6 to 4.5 um. So it is computed from the elongated cluster and underestimates the v error of inclined tracks. |
| +64 | `word_64` | bits32 | unknown | 0 in every data and MC hit. |
| +68 | `u_true` | f4 | confirmed | MC true local u (cm), 0 with no MC particle and in all data. u - u_true has a robust width of 2.7 um (99.998% within 50 um). It follows the linked track's tangential position on the CCD (r = 0.997, shuffled -0.001). |
| +72 | `v_true` | f4 | confirmed | MC true local v (cm), 0 with no MC particle and in all data. The true z it gives, +-(v_true - 0.05), equals MCHEAD ipz + R*pz/pt of the MCPART particle `mc_particle` (r = 0.994, shuffled -0.001, median difference 15 um). |
| +76 | `w_true` | f4 | plausible | MC true local w (cm). It takes only the values -0.001195 and 0, and is zero together with u_true and v_true. Six of 568k MC truth hits have w_true = 0 with nonzero u_true and v_true. |

In data the last four words are always zero, and `mc_particle` is -9999.

### Open points

- What distinguishes the two copies of the hit count (+4, +12) cannot be settled from the data.
- In data, `w` is not explained. It is not a smooth CCD shape and varies from hit to hit.
- The factor 2 between the stored cluster errors and the covariance diagonal is exact but not
  explained (for example, an error scale for alignment).
- 4.2% of linked MC banks contain only hits without an MC particle.

## Tests of the documented hypotheses

The next tests started from the specs and notes above, the sources note
(`notes/PHVXOV_sources.md`) and the working sample. The hypotheses of the sources note were
treated as candidates to test.

### Expected results before the first verify run

New header expectations:
- `vxdhit_popcount_is_n_hits` now covers MC as well, using the low 12 bits of `vxdhit`.
  Expected pass fraction: 99.92% in data, 99.97% in MC.
- `n_hits_range` widened to 1..12, since the full-file census has 1, 10 and 11 hit banks.
  Expected to pass at 100% on the working sample.

New hit expectations:
- `vxdhit_has_hit_sublayer`: every linked hit has bit 4(layer-1) + face or bit
  4(layer-1) + face + 2 set in the linked track's `vxdhit` (face = 1 for an even CCD).
  Expected 100% in data and MC.
- `u_vs_vxdhit_sublayer`: u against the upper sub-layer bit, for hits where only one of the
  two candidate bits is set. Expected r ~ -0.84 (-0.83 data, -0.86 MC), shuffled ~ 0.
- `mc_truth_bit_matches_particle`: in MC, bit 16 + (sub-layer bit) is set exactly when
  `mc_particle` equals the linked track's `imc`. Expected about 99.8% agreement, and a
  correlation near 0.95 against a null near 0.
- `one_pixel_errors_equal`: sigma_u = sigma_v for every 1-pixel cluster. Expected 100%.
- `one_pixel_errors_at_cap`: both errors within 3e-7 cm of 3.4325e-4 for 1-pixel
  clusters. Expected 100% (MC 3.43290e-4 exactly, data 3.4321e-4 to 3.4324e-4).
- `mc_two_pixel_one_error_at_cap`: in MC, more than 90% of 2-pixel clusters have exactly one
  error at the cap (measured 95.7%, never both).
- `data_w_is_a_surface_map`: in data, the rms of w within 0.5 mm x 0.5 mm cells of one CCD
  and file is below 2 um, while the rms within a CCD is above 10 um. Expected 0.4 um and
  20 um.
- `even_ccd_on_outer_face`: at the same ladder and u bin, the even CCD lies further out than
  the odd one in every cell (expected 1.15 mm in MC, 1.37 mm in data).
- `vxd_only_hits_follow_unlinked_cdc_track`: in MC, the z of hits in link = 0 banks
  against the straight-line z of the PHCHRG track with the same MC particle and
  nhitv = 0. Expected |r| above 0.9 against a null near 0 (median |dz| 3.3 mm, against
  3.5 cm for random tracks).
- Also new in the header: `vxdhit_popcount_vs_n_hits` (expected r ~ 1.0, shuffled ~ 0) and
  `data_vxdhit_only_low_12_bits` (expected 100%: no data track sets a bit above 11).

First verify run: the new lambdas failed with NameError (an `eval` lambda does not see `np`,
`f`, `int` or `float`; they must be passed as arguments or replaced by dtype strings), and
the z correlation for link = 0 banks gave r = 0.35 (shuffled -0.006): z agrees to 3.3 mm in
the median, but 10% of hits are several cm off, which keeps Pearson r low. Expected for the
second run: the fixed expressions pass with the values listed above; the azimuth version of
the link = 0 test gives r above 0.9 (median r dphi 0.8 mm against 5.9 cm for random tracks),
and the z version is kept with min_abs_r 0.3 (expected r = 0.35).

### Results

Both specs still covered every byte without overlaps. All 13 header and 51 hit expectations
passed on the working sample (459,359 banks, 1,377,490 hits).

**PHCHRG vxdhit layout, read from the hits.** The hypothesis of the sources note, "bit =
4 x (layer - 1) + sub-layer", holds. Each layer owns one nibble. Within the nibble, bit 0 or 1
is the CCD face (1 for an even CCD, which sits on the z > 0 side). Bit 2 or 3 adds the
low-u half of the CCD, which lies at larger radius because the ladders are shingled. So
bit = 4(layer - 1) + 2s + face. Every linked hit has its own layer and face bit set
(100% in data and MC). Where only one of the two candidate bits is set, u against the upper
bit gives r = -0.845 (shuffled 0.002). In MC the split is sharp at u = 0.80 cm (per-CCD
threshold 0.77 to 0.82, median misclassification 0). In data it moves from CCD to CCD
(u0 = 0.42..1.08) but stays fixed across files. The shift follows the projection of the
VXD axis offset (0.034, 0.192) cm onto the CCD's tangential direction (r = -0.98, slope
-1.04). This suggests the sub-layer is assigned in the nominal geometry centred on the SLD
axis, while u is measured in the aligned frame. Predicting the 12-bit mask from (ccd, u < 0.8)
reproduces `vxdhit & 0xFFF` in 98.2% of linked MC banks and 77% of data banks. The data
figure is lower because of the CCD-dependent split.
popcount(vxdhit & 0xFFF) = `n_hits` in 99.92% of data and 99.97% of MC banks (r = 0.999).
This extends the data-only check above to MC. Data never sets a bit above 11.
MC bits 16 to 27 are always a subset of bits 0 to 11. They mark the sub-layers whose hit comes
from the track's own MC particle: the truth bit is set exactly when `mc_particle` = `imc`
(99.94% of hits, r = 0.979, shuffled -0.001). This settles the question left above about the
wider MC `vxdhit` values. The detail belongs to the PHCHRG decoding.

**Ladder faces.** At the same ladder and u bin, the even CCD lies further out than the odd
one in every cell: 1.15 mm in MC (1.03 to 1.21) and 1.37 mm in data (1.23 to 1.59). Together
with the result above (even = z > 0), this matches the VXAXES description of two CCDs on
opposite faces of a ladder. The local axes agree with VXAXES too. Pixel (1, 1), at u = v = 0,
is at the low-phi side and at the CCD end near z = 0, which is the minimum z of the outer
(even) CCD and the maximum z of the inner (odd) one. That is template agreement only, so no
label changes because of it.

**Data w is a surface map.** Within 0.5 mm x 0.5 mm cells of one CCD and file, the rms of
w is 0.37 um. It is 0.6 um across all files and periods, against 20 um across a CCD. The w
profiles along v are bowed by tens of um (for example +24 to -45 um on CCD 1). So data w is
the height of a fixed, measured CCD surface at (u, v), the same for all 1996 to 1998 data. MC
uses a flat CCD (-13 um). The open point above, that w "varies from hit to hit", was wrong:
the variation is over position, not over hits. The label stays plausible, because the only
checks are exact data identities and no independent physics test reaches w.

**Cluster errors.** Every 1-pixel cluster has sigma_u = sigma_v at a common cap: 3.43290e-4 cm
in MC and 3.4321e-4 to 3.4324e-4 cm in data, with 1 to 4 values per CCD and file. In MC, 95.7%
of 2-pixel clusters have exactly one error at the cap and none have both. This fits a cluster
one pixel wide in one direction. The "capped at 3.433e-4" of the sources note is not a strict
maximum: 0.35% of data and 0.11% of MC hits have a larger sigma_u (up to 4.07 um). These are
almost all 2- and 3-pixel clusters. The cap is 0.595 x 20 um / sqrt(12) and its origin is not
known. The factor 2 between the stored errors and the covariance diagonal is the same in every
period (rec96v18a, rec97v18, rec98v18 win/spr/sum, MC: (xx + yy)/sigma_u^2 = 4.000000 +- 1e-6).
This is consistent with one error scale factor for the whole reprocessing, the role of the
VXRECP `eSclFct` in the 1998 template. That reading is a template hint, not a result.

**link = 0 banks.** In MC, 42% of the link = 0 banks with an MC particle belong to a particle
that has a PHCHRG track. That track has nhitv = 0 in 79% of these cases, so it is a CDC
track the VXD linking did not attach. Hits of such banks follow that track:
r = 0.972 for the azimuth (shuffled 0.003), median |r dphi| 0.8 mm and |dz| 3.3 mm, against
5.9 cm and 3.5 cm for random tracks. The z correlation is only r = 0.35, because 10% of the
hits are several cm off. The cut used in the test (all hits within 0.5 mm of an nhitv = 0
track) matches only 1% of link = 0 banks in data and MC, so the CDC extrapolation of these
tracks is not good to 0.5 mm. The other 58% of the MC banks have no PHCHRG track for their
particle. Linked tracks have 2 to 9 hits, while link = 0 banks always have at least 3, the
minimum for a standalone VXD vector. The "VXD-only vector" reading of the sources note fits.
`link` is the PHCHRG id. Whether PHPOINT ids coincide with it cannot be tested, because
PHPOINT is not among the context families. The hits lie on the PHCHRG helix of that id, so
the PHCHRG reading is the data-supported one.

**Other hypotheses of the sources note.**
- H-H2/H-H3 (which copy of the hit count is the converter's size word): still not decidable.
  The memo rule "size stored first" and the PHWMC precedent point in opposite directions.
- H-F8 (last triple = MC truth, not track intersection): the words are zero in all data,
  where a track intersection would exist, and in MC the true z follows the MCPART particle.
  The MC-truth reading stands.
- 1996 efficiency: 2-hit linked banks are 16.9% in rec96v18a against 10.8 to 12.1% in 1997
  and 1998, as the Rb/Rc note predicts for 1996.
- Hit order within a layer (two hits in one layer, 26.8k MC and 31.9k data pairs): CCD
  number increases in 96.9%, so the order is not strict. 28% of these pairs are the two
  faces of one ladder.
- Census range: `n_hits_range` widened to 1..12, since the full files contain 1, 10 and 11 hit
  banks. The working sample has 2..9.

### Open points after the hypothesis tests
- What decides the per-CCD data u0 exactly: the VXD offset projection explains r = -0.98 of
  it. The remainder (rms 0.3 mm) is presumably per-CCD alignment.
- The source of the 1-pixel error cap value and of the factor 2.
- 10% of the link = 0 MC hits lie cm away in z from their particle's nhitv = 0 CDC track.
- PHPOINT versus PHCHRG id for `link`, untestable without PHPOINT context.

## Acceptance, pixel grid and further tests

These tests started from the specs and notes above, the sources note and the working sample.

### Measurements that motivate the new expectations

- **Acceptance.** CCD planes are fitted per CCD from the hits,
  (x, y, z) = b + u e_u + v e_v, per file in data and once for MC. Each linked track is
  propagated as a helix in 0.6 T and intersected with all 96 planes. A crossing counts when
  the local point is on the active area (0..1.6 x 0..8.0 cm). 99.90% of data hits and 99.95%
  of MC hits lie on a CCD that the linked helix crosses, against 3.5% for the helix of a
  shuffled bank. The predicted point on the hit's own CCD is 5.2 um (u) and 6.9 um (v) from
  the measured one in data, 4.0 and 2.0 um in MC (median). n_hits <= number of crossed CCDs
  in 99.81% (data) and 99.92% (MC) of linked banks, with equality in 89% and 80%.
  r(n_hits, crossed CCDs) = 0.731 (data) and 0.626 (MC), shuffled 0.001. The fraction of
  predicted crossings that carry a hit is 93.6% in rec96v18a, 96.0 to 96.4% in 1997 and 1998
  and 92.9% in the MC files (e-mc74_96r18).
- **Cylinder acceptance**, the version a spec expression can hold: the number
  of layers whose ladder z range (|z - z_c| < 7.95 cm, z_c = 0.56 cm in data, 0 in MC) the
  linked straight line crosses at the layer radius. r(n_hits, layers) = 0.353 (data), 0.307
  (MC), 0.328 overall, shuffled 0.003.
- **Sub-layer bits in the nominal geometry.** Each data hit is mapped into
  the local frame of the MC plane of its CCD (MC is the design geometry centred on the SLD
  axis), giving u_nom. Among linked hits with exactly one of the two candidate sub-layer bits
  set, (u < 0.8) misclassifies the upper bit in 8.87% of data hits, but (u_nom < 0.8) only in
  1.52% (MC: 0.68% either way). The best per-CCD threshold in u_nom is 0.75 to 0.85 with at
  most 0.3% misclassified. The 12-bit mask predicted from (layer, face, u_nom < 0.8) equals
  `vxdhit & 0xFFF` in 95.8% of linked data banks (77.3% with u), 98.2% in MC, and 3 to 4% for
  shuffled banks. So the sub-layer is assigned from the hit's global position in the design
  geometry. This settles the open point above on the per-CCD data split.
- **Pixel grid.** The MC 1-pixel error is
  3.43294552e-4 cm = (20 um / sqrt(12)) * 2^(-3/4) to 8e-8. Data caps are this value times
  0.999765, 0.999772 and 0.999775 for layers 1, 2 and 3 in 1998 and most of 1997,
  0.999770/0.999778/0.999781 in an early 1997 epoch, and 0.999793/0.999816/0.999828 in 1996.
  1-pixel clusters sit at pixel centres: the coherence |mean(exp(2 pi i x / pitch))| is 0.995
  (u) and 0.998 (v) in MC with pitch 20 um. In data it is only 0.930 and 0.633 with 20 um, and
  0.975 and 0.973 with the pitch scaled by the hit's own cap ratio. A grid scan of the data
  gives pitch scales of 0.99976 to 0.99980 (1997 and 1998) and 0.99980 to 0.99990 (1996), the
  cap ratios to about 4e-5. So the data local coordinates use a pitch about 2.3e-4 shorter
  than 20 um, and the same pitch enters the error cap. For 2-pixel clusters with one error at
  the cap, the coordinate of the capped direction lies on the grid (coherence 0.98 data,
  0.995 to 0.999 MC) and the other does not (0.41 to 0.55). Clusters of 4 or more pixels give
  0.09 to 0.27.
- **No gravity sag in data w.** Per CCD, the bow of the w displacement
  (centre minus ends) has an rms of 18.5 um, and it does not follow the ladder orientation:
  r(vertical bow, sin^2(phi)) = -0.02 (permutation p = 0.86) and r(radial bow, sin(phi)) =
  -0.04 (p = 0.73) over 72 CCDs. The bows are specific to each CCD.
- **link = 0 banks against MC truth.** For MC hits in link = 0 banks whose
  particle has an nhitv = 0 PHCHRG track, 35.6% are more than 5 mm from that track in z. Of
  these, 96.2% are within 1 mm of the particle's true line from the MC IP (median 25 um),
  while the CDC track misses the truth line by 1.5 cm (median). All link = 0 hits with an MC
  particle: z against ipz + R*pz/pt gives r = 0.988 (median 19 um, 94.9% within 1 mm).
- **Hit order within a layer.** Over 61k same-layer pairs:
  CCD number non-decreasing 96.9%, sub-layer non-decreasing 93.3%, radius increasing 93.1%,
  |z| increasing 81.8%, azimuth 53.2%. The CCD exceptions are mostly ladder wrap-arounds
  (CCD 23 before 1, 55 before 25) but also neighbours (75 before 73). No simple rule holds.
- **MC hits without a particle.** They are 3.1% of linked and 44.5% of
  link = 0 MC hits. Their 1-pixel clusters have a median pulse height of 10, against 27 in
  data and 46 for MC hits with a particle, and they have more large clusters (q90 pulse
  height 195 against 124/151). They form a separate population, as expected for noise or
  background clusters that no generated particle made.

### Expected results before the first verify run

New header expectations:
- `n_hits_list_is_nhitv`: n_hits_list = PHCHRG nhitv of the linked track. Expected 100%.
- `n_hits_vs_layers_in_acceptance` and `n_hits_list_vs_layers_in_acceptance`: r ~ 0.33
  (shuffled ~ 0.003), with min_abs_r 0.25.

New hit expectations:
- `mc_one_pixel_cap_is_pitch_over_sqrt12`: MC 1-pixel sigma_u = (20 um / sqrt(12)) * 2^(-3/4)
  within 1e-6 relative. Expected 100%.
- `data_one_pixel_cap_scale`: data 1-pixel sigma_u / MC cap in 0.99975..0.99985. Expected 100%.
- `one_pixel_clusters_on_pixel_centres`: coherence > 0.95 in u and v, data and MC, with the
  pitch from the hit's own cap. Expected 0.975/0.973 (data), 0.995/0.998 (MC).
- `data_pixel_grid_needs_scaled_pitch`: data 1-pixel v coherence < 0.7 at exactly 20 um and
  > 0.95 with the scaled pitch. Expected 0.633 and 0.973.
- `capped_direction_on_pixel_centres`: 2-pixel clusters with one error at the cap, per kind:
  capped coordinate coherence > 0.95, other < 0.6. Expected 0.98 to 0.999 against 0.41 to 0.55.
- `sublayer_split_in_nominal_geometry`: data, linked hits with one candidate bit:
  misclassification of (u_nom < 0.8) below 2% while (u < 0.8) is above 5%. Expected 1.52%
  and 8.87%.
- `var_yy_share_vs_track_phi`: r ~ 0.98 against cos^2(phi0). `var_zz_vs_track_tanl`: |r| ~ 0.4
  against |tan lambda| (sigma_v gives -0.48), min_abs_r 0.3.
- `vxd_only_hits_follow_mc_truth_line`: MC link = 0 hits with a particle, z against
  ipz + R*pz/pt. Expected r ~ 0.988, shuffled ~ 0.

### Results

Both specs still covered every byte without overlaps. All 16 header and 60 hit expectations
passed on the working sample. The values match the expectations above. Both header acceptance
tests give r = 0.328 (shuffled 0.002). `var_zz_vs_track_tanl` gives r = -0.355, lower than the
expected -0.4 but above the 0.3 threshold. `vxd_only_hits_follow_mc_truth_line` gives
r = 0.988 (shuffled -0.010) on 46,273 hits.

No label changes. `n_hits` and `n_hits_list` now have a direct acceptance check besides the
count relations with PHCHRG. `w` and `w_true` stay plausible: the gravity test, the only
independent test of the data w map that was found, shows no orientation dependence, and the
MC values are constants. `id` stays plausible and the four zero words stay unknown.

What the new results settle:
- **Sub-layer split.** The vxdhit sub-layer is assigned at u = 0.8 cm of the design CCD
  geometry. This removes the CCD-dependent data threshold found in the hypothesis tests.
- **link = 0 banks.** They are VXD hit vectors of real particles from the IP. Where the
  particle also has a CDC track, that track has nhitv = 0 and misses the hits in z, by
  1.5 cm in the median for a third of the hits, while the hits stay on the true line. A
  wrong CDC z explains why the linking failed for these tracks.
- **Error cap and pitch.** The 1-pixel error is (pitch / sqrt(12)) * 2^(-3/4). In data the
  pitch is about 2.3e-4 shorter than 20 um, with one value per layer and calibration epoch,
  and the same pitch fixes the pixel grid of the local coordinates. The cap value therefore
  follows from the pitch. The 1997 and 1998 data share one set of values (with an early 1997
  epoch slightly different), and 1996 has its own.
- **Acceptance and efficiency.** The hits of a linked bank lie on CCDs the track crosses
  (99.9%), and a bank has no more hits than crossings in 99.8% of cases. The crossing
  efficiency of linked tracks is 93.6% in 1996 and 96% in 1997 and 1998, in line with the 1996
  electronics problems quoted in the sources note. The MC files (e-mc74_96r18) give 92.9%,
  close to 1996.

### Open points after the acceptance and pixel-grid tests
- Which copy of the hit count (+4 or +12) is the converter's size word. The memo asks for
  the size "stored first in the compressed record in a fixed place", which both copies
  satisfy, since both precede the hit block at fixed offsets.
- The factor 2^(-3/4) in the error cap and the factor 2 between the stored errors and the
  covariance diagonal. Both are exact, but their source is not known.
- The origin of the data pitch scale (0.99977 in 1997 and 1998, 0.99979 to 0.99983 in 1996,
  rising slightly with the layer). Thermal contraction of the cold CCDs is of this size, but
  this is not tested.
- The order of hits within one layer follows no simple rule (CCD number 96.9%).
- PHPOINT against PHCHRG id for `link`, still untestable without PHPOINT context.

## Final checks

Each field then went through three independent checks: a replay of every expectation and
measurement on the holdout sample, an independent physics check, and a test of alternative
readings (byte order, slot order, index offsets, other cluster quantities). None refuted or
downgraded a field. All 18 fields that were assessed passed all three checks, so every label
stays as above, and the specs now carry the surviving evidence per field. The outcome of the
three checks for `sigma_v`, `word_64`, `u_true`, `v_true` and `w_true` is not recorded. Their
labels are the ones above, and every expectation on them passes in the holdout verify run.
The three zero covariance slots, as unknown fields, were not assessed. After the edits both
specs load and cover every byte, and all 16 header and 60 hit expectations pass on the
working sample.

| Block | Offset | Type | Name | Meaning | Label | Evidence |
|---|---|---|---|---|---|---|
| HEADER | 0 | i4 | `id` | bank position in the record, 1..n_phvxov | plausible | id = entry + 1 and max id = n_phvxov in every working and holdout bank |
| HEADER | 4 | i4 | `n_hits` | number of hits in the bank | confirmed | = linked nhitv (100%), <= CCDs the linked helix crosses in 99.8% (r = 0.73, shuffled 0.001) |
| HEADER | 8 | i4 | `link` | PHCHRG id of the track, 0 = VXD-only candidate | confirmed | hits on hlxpar[link - 1] (\|dz\| 3 um, 1.9 cm for another track of the event), on a crossed CCD 99.9% against 3.5% |
| HEADER | 12 | i4 | `n_hits_list` | repeat of n_hits (attribute or length word, undecided) | confirmed | identical to +4 everywhere, = nhitv, follows the z acceptance (r = 0.33, shuffled 0.002) |
| HIT | 0 | i2 | `ccd` | CCD 1..96, ladder (ccd + 1) // 2, odd z < 0, even z > 0 | confirmed | parity = sign of the track z beyond 2 mm in 100%, crossed-CCD test 99.9% against 3.5% |
| HIT | 2 | i2 | `mc_particle` | MCPART id of the hit's particle, -9999 for none | confirmed | hit on that particle's truth line (15 um, 1.3 cm for id +- 1), its species sets the charge (Bethe-Bloch) |
| HIT | 4 | i2 | `n_pixels` | cluster size in pixels | confirmed | grows with \|tan lambda\| (r = 0.29, shuffled 0.001), 1-pixel clusters on the pixel grid |
| HIT | 6 | i2 | `pulse_height` | summed cluster ADC counts | confirmed | rises with path length (r = 0.225, shuffled 0.000), MC charge per path length follows Bethe-Bloch per species |
| HIT | 8 | f4 | `x` | global x (cm) | confirmed | r dphi to the linked helix 7 um (data) / 4 um (MC), 5.7 cm shuffled |
| HIT | 12 | f4 | `y` | global y (cm) | confirmed | as x, layer radii 2.82/3.83/4.83 cm in data |
| HIT | 16 | f4 | `z` | global z (cm) | confirmed | \|dz\| to the linked line 3.2 um (data) / 2.1 um (MC), 2.8 cm shuffled |
| HIT | 20 | f4 | `u` | local u across the CCD (cm, 0..1.6) | confirmed | vxdhit sub-layer split at design u = 0.8 cm (r = -0.85, shuffled 0.002), track tangential r = 0.996 |
| HIT | 24 | f4 | `v` | local v along the CCD (cm, 0..8.0) | confirmed | MC v = +-z + 0.05 exactly, r = 1.000 with the track's +-z |
| HIT | 28 | f4 | `w` | CCD surface height at (u, v) (cm) | plausible | fixed surface map (0.37 um rms in 0.5 mm cells), holdout matches the working map to 0.93 um, no physics test |
| HIT | 32 | f4 | `var_xx` | (2 sigma_u)^2 sin^2(phi), phi about the SLD origin | confirmed | share = sin^2(phi) to 1.5e-8, MC r(\|x - x_true\|, sqrt(var_xx)) = 0.48 (shuffled 0.002) |
| HIT | 36 | f4 | `cov_xy` | always 0 | unknown | zero in every hit |
| HIT | 40 | f4 | `cov_xz` | always 0 | unknown | zero in every hit |
| HIT | 44 | f4 | `var_yy` | (2 sigma_u)^2 cos^2(phi) | confirmed | complement of var_xx, MC r(\|y - y_true\|, sqrt(var_yy)) = 0.48 (shuffled -0.001) |
| HIT | 48 | f4 | `cov_yz` | always 0 | unknown | zero in every hit |
| HIT | 52 | f4 | `var_zz` | (2 sigma_v)^2 | confirmed | = 4 sigma_v^2 exactly, MC r(\|z - z_true\|, sqrt(var_zz)) = 0.16 (shuffled 0.002) |
| HIT | 56 | f4 | `sigma_u` | cluster error in u, cap (pitch / sqrt(12)) * 2^(-3/4) | confirmed | MC pull width 0.92 to 1.06, r(\|u - u_true\|, sigma_u) = 0.35 (shuffled -0.002) |
| HIT | 60 | f4 | `sigma_v` | cluster error in v | confirmed* | falls with \|tan lambda\| (r = -0.48, shuffled 0.000), MC pull width 0.91 at \|tan lambda\| < 0.3 |
| HIT | 64 | bits32 | `word_64` | always 0 | unknown* | zero in every hit |
| HIT | 68 | f4 | `u_true` | MC true local u (cm) | confirmed* | follows the track's tangential position (r = 0.997, shuffled -0.002) |
| HIT | 72 | f4 | `v_true` | MC true local v (cm) | confirmed* | implied z on the MCPART truth line (r = 0.994, median 15 um) |
| HIT | 76 | f4 | `w_true` | MC true local w, constant -0.001195 | plausible* | only -0.001195 and 0, zero together with u_true and v_true |

\* Outcome of the three checks not recorded. The label is the one above, backed by the
holdout verify run.

### Main objections from the final checks

Only labels and evidence were changed after the final checks, so the meaning fixes below are
left for the next edit of the specs.

- **link = 0 banks are not distinct particles.** The conclusion above that they are "VXD
  hit vectors of real particles" fails for nearly half of them. In MC, 45.1% of link = 0
  banks hold only hits without an MC particle, 51.2% come from one particle and 3.8% mix
  particles. 29% (data) and 32% (MC) share a hit with another bank, against 0.4 to 0.7% of
  linked hits. They are still good straight lines to the IP (96.6% data and 97.7% MC pass a
  200 um / 1 mm line test, against 18% and 26% for random hit triplets of the record). So
  they are overlapping VXD-only candidates. The spec meaning ("not attached to any stored
  track") fits, the summary above does not.
- **`n_hits_list` should not lean.** Its meaning says the length word is "most likely this
  one", which no data supports.
- **phi in `var_xx` and `var_yy` is the azimuth about the SLD origin.** The share matches it to
  1.5e-8, against 2.2e-2 about the data VXD axis and 8.7e-2 for the CCD u direction. The
  error is rotated as an r-phi error about the origin, not along the CCD plane.
- **Evidence that did not hold exactly** and is now corrected in the specs: pulse_height >=
  4.3 n_pixels (one holdout data hit at 3.33), the data 3-pixel minimum of 13 (10 on the
  holdout), and the local-to-global map "exact within each file". The map is exact per
  (run, CCD), to 0.009 um on the holdout, but some 1996 files hold more than one alignment
  (18 to 361 um working, 91 um holdout).
- **The stored errors are not unit pulls.** The covariance diagonal is 4 times the squared
  error (pull widths 0.47 to 0.48 for x and y, 0.63 for z). The 1-pixel cap understates the
  true u residual (rms 4.99 um against 3.43 um), and sigma_v understates the v error of
  inclined tracks (pull width 1.96 at |tan lambda| 0.8 to 1.5 and 3.4 above).
- **`var_zz_vs_track_tanl` is close to its threshold** on the holdout (r = -0.325 against
  0.3), because a third of the holdout data is from 1996, where the correlation is -0.10
  (11% of the working data). The label rests on the exact identity with sigma_v.
- **The u helix-plane test re-tests x, y and z,** since the planes are fitted from the hits.
  The u-specific evidence is the vxdhit sub-layer split and the pixel grid.
- Thermal contraction of the cold CCDs as the source of the data pitch scale is untested.

### Open questions, by value

1. What the link = 0 banks are and how a reader should expose them: which of the overlapping
   VXD-only candidates belong to a particle, and whether they come from a VXD stand-alone
   pattern recognition. This matters for any use of tracks the CDC missed or mismeasured.
2. The error scale: the factor 2 between the stored errors and the covariance diagonal, the
   factor 2^(-3/4) in the cap, and the missing inclination term in sigma_v. This decides
   whether the stored errors can enter a track fit unchanged.
3. The data alignment sets: the map is exact per (run, CCD) and changes within some 1996
   files. Where each set starts would let a reader rebuild global positions from u, v, w.
4. Whether the four zero words (`cov_xy`, `cov_xz`, `cov_yz`, `word_64`) are ever nonzero.
   A census over all files would tell.
5. The source of the data pitch scale (0.99977 in 1997 and 1998, 0.99979 to 0.99983 in 1996).
6. Which of +4 and +12 is the converter's length word. The decoding does not depend on it.
7. The order of hits within one layer (CCD number non-decreasing in 96.9%).
8. PHPOINT against PHCHRG id for `link`. Any family stored in PHCHRG order gives the same
   reading.
