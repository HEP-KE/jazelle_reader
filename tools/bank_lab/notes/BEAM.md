# BEAM group: MCBEAM, PHBM, GAP_WORD

Specs: `specs/MCBEAM.yaml`, `specs/PHBM.yaml`, `specs/GAP_WORD.yaml`.

## Layout from the data alone

The layout in this section was inferred without the templates. Inputs were the
`bank_lab.profile` tables of each block (data and MC separately), the working sample (19,500
data and 12,000 MC records), the decoded context banks (MCHEAD, MCPART, PHPSUM, PHCHRG) and the
raw files for one offset check. No template, memo, archived document or the sources note
(`notes/BEAM_sources.md`) was read. All three specs cover every byte, have no overlaps, and pass
all their expectations on the working sample.

### MCBEAM (76 B, MC only)

MCBEAM holds the generated IP and the two beam four-momenta of each MC event, together with
their sum, the invariant mass and the electron helicity.

| offset | field | type | label | evidence |
|---|---|---|---|---|
| +0 | `name` | ascii8 | plausible | `'XBEAM   '` in all 12,000 entries. |
| +8 | `ip_x` | f4 | confirmed | Bit-identical to MCHEAD ipx. Gaussian, sigma = 6.0 um. A per-event IP fit from PHCHRG helices correlates with it (r = +0.19, shuffled -0.02). |
| +12 | `ip_y` | f4 | confirmed | Bit-identical to MCHEAD ipy. sigma = 6.1 um. Track fit r = +0.21 (shuffled -0.01). |
| +16 | `ip_z` | f4 | confirmed | Bit-identical to MCHEAD ipz. Gaussian, mean -0.529 cm, sigma = 0.0701 cm, which is the PHBM `dpos_zz` value of 0.07. The reconstructed PHBM `pos_z` follows it (r = 0.66, shuffled -0.02; MAD width of the residual 15 um, 1.2% of entries at the -0.53 fallback). |
| +20, +24 | `px_total`, `py_total` | f4 | plausible | 0 everywhere, equal to the beam px, py sums and to the summed px, py of the MCPART primaries. |
| +28 | `pz_total` | f4 | confirmed | Exactly `beam1_pz + beam2_pz` = E2 - E1, range +-0.40 GeV. The MCPART primaries (parent id 0: q, qbar and ISR photons) sum to pz = -`pz_total` in every entry. The same-sign identity holds only in the 0.8% of entries with \|pz_total\| < 1 MeV. |
| +32 | `e_total` | f4 | confirmed | `beam1_e + beam2_e` to 4e-6 GeV. It equals the summed energy of the MCPART primaries in every entry. |
| +36 | `ecm` | f4 | confirmed | sqrt(e_total^2 - pz_total^2) = 2 sqrt(E1 E2) to 1e-5 GeV. Mean 91.282 GeV, rms 0.102 GeV. PHBM `ecm` in MC is this value smeared by about the PHBM `decm` of 0.05 GeV (r = 0.906, shuffled 0.008; rms of the difference 0.048 GeV, mean -0.013 GeV, uncorrelated with ecm). |
| +40, +44 | `beam1_px`, `beam1_py` | f4 | plausible | 0 everywhere. |
| +48 | `beam1_pz` | f4 | confirmed | Bit-identical to -`beam1_e`, so beam 1 moves along -z. |
| +52 | `beam1_e` | f4 | confirmed | 45.35 to 45.91 GeV, mean 45.641, rms 0.072, uncorrelated with `beam2_e` (\|r\| < 0.01). |
| +56, +60 | `beam2_px`, `beam2_py` | f4 | plausible | 0 everywhere. |
| +64 | `beam2_pz` | f4 | confirmed | Bit-identical to +`beam2_e`, so beam 2 moves along +z. |
| +68 | `beam2_e` | f4 | confirmed | 45.37 to 45.91 GeV, mean 45.641, rms 0.072. |
| +72 | `helicity` | f4 | confirmed | Exactly +-1 (5,969 at -1, 6,031 at +1), random from event to event, and equal to MC PHBM `pol` in every entry. See the helicity test below. |

**Helicity test.** The primary quark is the MCPART entry with parent id 0 and ptype 501 to 505
(exactly one per event). Its forward-backward asymmetry about +z of the detector frame is
-0.632 +- 0.010 for h = -1 and +0.623 +- 0.010 for h = +1, against +-0.013 with h shuffled.
By flavour (ptype 501 to 505) the magnitudes are 0.48 to 0.50, 0.71, 0.66 to 0.69, 0.47 to 0.55
and 0.67 to 0.71. The up-type values (501, 504) match (3/4)A_u ~ 0.50 and the down-type values
match (3/4)A_d ~ 0.70, as expected for |P| = 1. This also shows that ptype 501 is u and 502 is d.
In the spec, `helicity_vs_quark_direction` gives r = 0.663 (shuffled -0.003).

**Helicity sign and electron direction.** The MCPART frame is the reconstruction frame: the
PHPSUM thrust axis lines up with the primary quark without any axis flip (mean |t.q| = 0.998
against 0.55 to 0.60 with one or two axes flipped), and tracks matched through `phchrg_imc` have
positive px, py and pz correlations with their MC particles. In that frame, the hemisphere jet
charge Q_F - Q_B (kappa = 0.5, forward is the thrust hemisphere at +z) has
<-sign(pol) * (Q_F - Q_B) * cos theta_T> = +0.301 +- 0.026 in MC and +0.144 +- 0.030 in data.
The two have the same sign, so MC h = -1 behaves like data pol < 0, which is left-handed. For a
left-handed electron the quark goes forward along the e- direction. The quark goes to -z for
h = -1, so the electron moves along -z in the detector frame. This agrees with the sign of
`beam1_pz` (+48 < 0) if MCBEAM's momenta are in the detector frame. The statistic
<-h * sign(beam1_pz) * cos theta_q> is +0.419 +- 0.004 (shuffled 0.000 +- 0.006), close to the
(2/3) * A_FB ~ 0.42 expected if beam 1 is the e- (`left_handed_quark_follows_beam1`).

**Open point: boost sign.** The generated final state has total pz = -`pz_total` = E1 - E2.
With beam 1 = e- along -z, the final state should instead have pz = E2 - E1 = `pz_total`.
Two readings fit the data equally well. (a) MCBEAM's momenta are in the detector frame and
beam 1 is the e-, but the generator applied the beam-energy boost with the opposite sign, or
with E1 and E2 exchanged. (b) MCBEAM's momenta use a z-reversed generator frame and beam 2 is
the e-, while the IP position (+8..+16) is in the detector frame. The difference is at most
0.4 GeV of longitudinal momentum, and the two readings differ only in which beam energy
belongs to the electron. The fields are named `beam1_*` and `beam2_*` for this reason. Beam 1 =
e- is the reading favoured by the direction argument.

### PHBM (60 B, data and MC)

The anchors `ecm` (+0), `decm` (+4), `pos_x/y/z` (+8/+12/+16), `pol` (+44) and `dpol` (+48)
are kept as validated. The new readings are:

| offset | field | type | label | evidence |
|---|---|---|---|---|
| +20 | `dpos_xx` | f4 | plausible | Data 0.9 to 36 um in steps of 0.1 um (34 values), constant within IP-position blocks (entries of a file sharing pos_x and pos_y): 0.9993 against 0.64 after shuffling within each file. MC constant 3.5 um. |
| +24 | `dpos_xy` | f4 | unknown | 0 in every data and MC entry. |
| +28 | `dpos_yy` | f4 | plausible | Same value set as `dpos_xx` (equal in 23% of entries), constant within IP blocks (0.9991 against 0.64). MC 3.5 um. |
| +32, +36 | `dpos_xz`, `dpos_yz` | f4 | unknown | 0 in every entry. |
| +40 | `dpos_zz` | f4 | plausible | MC constant 0.07 cm = rms of the generated IP z (0.0701 cm). Data median 0.068 cm (0.011 to 0.90), constant within IP blocks (0.9990 against 0.54). |
| +52 | `pol_aux` | f4 | unknown | Positive float in data: log-normal, median 1.4e-3 (1996 to 1997) and 1.9e-3 (1998), range 6e-8 to 21. It varies slowly (lag-1 r of log10 between consecutive sampled events = 0.62) and is weakly related to the other PHBM words (\|r\| <= 0.13). It is 999 exactly where pol = 0 and dpol = 1 (22 entries of one 1997 file), 0 in all entries of four 1998 files (qf1089 7b3 to 7b5, qf1092 7b3), and 0 in MC. |
| +56 | `word_56` | bits32 | unknown | 0 in every data and MC entry. |

The six words +20..+40 have the pattern of a lower-triangle packed symmetric 3x3 matrix
(xx, xy, yy, xz, yz, zz) with zero off-diagonal entries. The diagonal entries are widths, not
variances, since the MC zz entry equals the rms of the generated z. In data they belong to the
IP determination: they change only when pos_x and pos_y change. In MC `dpos_xx` = `dpos_yy` =
3.5 um, while the generated IP spread in x and y is 6.0 um. The xy entries are therefore an
assigned IP uncertainty rather than the generated beam-spot size. Whether data `dpos_xx` and
`dpos_yy` are the IP fit uncertainty or the luminous-region size is open.

`pol_aux` is filled together with the polarization (shared sentinel), but its physical
meaning is unidentified. Neither +52 nor +56 is a per-event polarization sign: +52 is a
continuous positive float, +56 is always 0, and in both data and MC the helicity sign is the
sign of `pol`.

**MC PHBM against MCBEAM** (PHBM read at its true offset, after PHKMC1):
- ECM: PHBM `ecm` = MCBEAM `ecm` smeared by about 0.05 GeV (r = 0.906). The difference is within 4 `decm` in every entry.
- IP: PHBM `pos_x` = `pos_y` = 0 (MCBEAM has the generated 6 um spread). PHBM `pos_z` is a reconstructed z that follows MCBEAM `ip_z` (r = 0.66).
- Polarization: PHBM `pol` = MCBEAM `helicity` bit for bit, `dpol` = 0 and `pol_aux` = 0.

### GAP_WORD (4 B, data and MC)

The word is 0 in every sample record (31,500) and, from the structure scan of the record tails,
in all 919k records. There is exactly one per record, also in the 2,575 records without PHVXOV
banks, so it is not a count of PHVXOV banks. It always sits immediately before the PHVXOV banks,
after PHEVCL in data and after MCBEAM in MC, so its position follows the PHVXOV section, not the
preceding family. Its absolute offset in the record buffer is 0 mod 8 in 1,064 and 4 mod 8 in
736 of 1,800 data records, and 0 mod 8 in 440 and 4 mod 8 in 460 of 900 MC records. Family
starts elsewhere in the record are likewise 4-byte but not 8-byte aligned, so the word is not
alignment padding. Decision: a fixed per-record word that opens the PHVXOV section (field
`phvxov_lead_word`, u4, label unknown), reserved or always empty in these files. A constant 0
cannot tell an unused family-level word from a reserved one.

### Open questions at this stage

1. Boost sign: which beam energy belongs to the electron (see the MCBEAM open point).
2. Meaning of PHBM `pol_aux` (+52). It is a slowly varying positive float with the polarization's missing-value sentinel, 0 in four 1998 files and 0 in MC.
3. Whether data `dpos_xx`/`dpos_yy` (about 1.2 um) are IP fit uncertainties or beam sizes. In MC they are 3.5 um while the generated spread is 6 um.
4. The track-based IP fit gives only r ~ 0.2 for ip_x and ip_y, which points to an incomplete understanding of the PHCHRG helix point. A better fit would give a stronger physics check for ip_x and ip_y.
5. The jet-charge link between the data and MC sign conventions is 4.8 sigma in data. It is in the notes only, because its per-event correlation (r = 0.027, shuffled 0.008) does not reach the verify null ratio.

## Full scan of the working files

Inputs: the specs and notes above, the sources note, every record of the 73 working raw files read in time order (623,903 data and 231,030 MC records, with the event
time from the event header), the raw bytes of the TOC v3.0 MC file `qf2144...mcwab_96r14` that
the reader cannot parse, and the working sample. The holdout was not read. The hypotheses of the
sources note were treated as candidates to test.

### Expected verify results (written before the runs)

- MCBEAM: all earlier expectations still pass. The two new correlations between the track
  impact parameters and the generated IP give r ~ 0.44 (x) and 0.47 (y) with nulls below 0.02
  (estimate on the same sample).
- PHBM: all earlier expectations pass after the renames. `pol_dt` stays inside [0, 30] days
  or equals 999. `pol_dt` is 0 exactly where |pol| = 0.73 and dpol = 0.00594 (pass fraction
  1.0). The median of the positive `pol_dt` in data is about 2.6 min. In entries with at least
  6 tracks, the median fraction of PHCHRG helix points that are the closest approach to
  (pos_x, pos_y) is about 0.9, against about 0 about the origin in data.
- GAP_WORD: unchanged results after the rename (all pass).

### Verify results

All expectations pass on the working sample, as expected above. MCBEAM: 29 of 29, with
`ip_x_vs_track_impact_parameters` r = 0.439 (null 0.021, 3,589 events) and
`ip_y_vs_track_impact_parameters` r = 0.465 (null 0.000, 3,813 events). PHBM: 28 of 28, with
`pol_dt_zero_is_fixed_polarization` 1.00000, `tracks_at_closest_approach_to_ip` 0.97295
(min_pass 0.9) and `data_tracks_not_at_closest_approach_to_origin` 1.00000. GAP_WORD: 5 of 5.

### MCBEAM

The layout is unchanged. Four results strengthen it.

**IP x and y against the tracks.** The first track fit (r ~ 0.2) was limited by the event
shape. In a two-jet event all tracks point along the jet axis, so their impact parameters
d0 = -X sin phi + Y cos phi constrain only the IP component across that axis. The new fit uses
tracks with at least 3 VXD hits, pt > 1 GeV and |d0| < 50 um about the origin, which is the MC
reconstruction IP (PHBM pos_x = pos_y = 0, and the helix points are the closest approach to it).
It solves the per-event normal equations and keeps only the component along the
best-constrained direction. That component follows the generated IP with r = 0.49 (null -0.003,
9,131 events). Split by the direction of that axis, it gives r = 0.44 for ip_x and 0.47 for
ip_y, which are now verify expectations. Per track, d0 against the prediction from MCBEAM has
r = 0.25 to 0.28 and slope 0.7 to 0.8.

**Full population and a second MC production.** Every identity of the spec holds in all
231,030 MC records of the working files. It also holds in all 44,891 records of
`qf2144...5nmcwab_96r14`, a TOC v3.0 MC file that the reader cannot parse. Read from the raw
bytes, it shows the label, zero transverse words, pz = -+E, both sums, the invariant mass and
h = +-1 (22,496 / 22,395). Its generated IP spread is 7.0 um in x and y, against 6.0 um in the
qqbar MC.

**Helicity counts.** The 231,030 records have 115,602 at h = -1 and 115,428 at h = +1, an
asymmetry of +0.0008 +- 0.0021. If the MC sampled the helicity dependence of the Z cross
section, (N_L - N_R)/N would be A_e ~ 0.15. The generator draws h 50/50 and simulates only the
angular distribution for each helicity (|P| = 1). This refutes the count prediction of H-M7 in
the sources note. In data, N(pol < 0) = 335,334 and N(pol > 0) = 287,710. The excess of
pol < 0 is the sign expected for left-handed electrons, whose cross section is larger.

**Helicity sign against data (jet charge).** The hemisphere jet-charge test of the first section
was rerun on every record of the working files, read serially. The thrust axis comes from PHPSUM
and is oriented to t_z > 0, with kappa = 0.5. Events need at least 7 PHPSUM entries, T > 0.8 and
t_z < 0.8. The statistic <-h * (Q_F - Q_B) * t_z> is +0.2710 +- 0.0063 in MC (h = MCBEAM
helicity, 160,398 events; -0.0086 with h shuffled within files). In data it is
+0.1781 +- 0.0055 (h = sign of PHBM pol, 345,898 events; +0.0091 shuffled). Both are positive,
at 43 sigma and 32 sigma. MC h = -1 therefore behaves like data pol < 0, which is left-handed by
the validated anchor. The data/MC ratio of 0.66 fits the data polarization (median |pol| 0.74)
against |P| = 1 in MC. The per-event correlations, -0.107 (MC) and -0.053 (data) against nulls
of 0.003 and 0.000, are below any useful `min_abs_r`, so the test stays in the notes.

**Boost sign (unchanged open point).** In the detector frame, the generated final state has
pz = E1 - E2 (E1 = `beam1_e`, E2 = `beam2_e`). By momentum conservation, the beam moving along +z
in the simulated event therefore carries E1. In the SLD frame that beam is the positron, and the
helicity test puts the electron along -z. MCBEAM's own components give the beam carrying E1 a
pz of -E1. The data allow two readings. (a) MCBEAM is in the detector frame and lists the
electron first, as the 1995 description does ("an electron and positron 4-momenta"), and the
generator boosted the final state with the opposite sign. (b) MCBEAM's momenta are in a
z-reversed generator frame with the positron first, while its IP is in the detector frame
(positive correlations with MCHEAD, PHBM pos_z and the track impact parameters). No observable in
these banks depends on which beam energy belonged to the electron, beyond the boost itself,
which is at most 0.4 GeV. The spec keeps the neutral names `beam1_*` and `beam2_*`. The meanings
state what the data fix: E1 is the energy of the beam moving along +z in the simulated event.

### PHBM

**+52 is the time to the assigned polarimeter measurement (`pol_dt`, days).** Read in time
order (all 65 data files), +52 falls linearly to about 0 and rises again while |pol| and dpol
stay fixed. Its slope is one day per day of event clock. Test: take consecutive data events that
share one measurement (same |pol| and dpol, 555,421 pairs). If +52 = |t - t_meas| / 86400 s,
their time difference must equal 86400 x |Delta(+52)| (same side of t_meas) or 86400 x the sum
of the two values (opposite sides). The event-header clock has 1 s resolution. The relation
holds within 2 s for 100.00% of the pairs, and for 1.7% after shuffling +52 within each file.
The median error is 0.3 s, against 183 s shuffled. Days is the only unit that fits (hours 19.6%,
minutes 14.6%, seconds 13.1%, against nulls of 14.8%, 14.1% and 13.0%). On the same-side pairs
the slope is 1.157383e-5 s^-1 = 1/86400 s and the correlation 0.99999. In blocks of two or more
events, 99.93% of the events agree on one measurement time. Successive measurement times are
169, 174, 344, 522 and 982 s apart at the 10, 25, 50, 75 and 90% quantiles. That is a Compton
cadence of about 3 minutes, with measurements skipped at times. 98.8% of events carry the
measurement nearest in time, and only 50.8% the most recent earlier one. So |pol| is the
magnitude from the nearest polarimeter measurement, dpol its uncertainty, and +52 the distance
in time to it. Special values: 999 exactly where pol = 0 and dpol = 1 (778 records, no
measurement). 0 exactly where |pol| = 0.73 and dpol = 0.00594 (32,329 records, every record of
qf1089 7b3 to 7b5 and qf1092 7b3, runs 43711 to 43934). In those four 1998 files a fixed average
polarization was assigned instead of a measurement. One file (qf1079 7b1) has values up to
21.3 days, a stale measurement. The field is `pol_dt`, labelled confirmed.

**The helicity sign.** The sign of pol is random from event to event (lag-1 correlation
-0.00004 over 622,948 consecutive pairs), while |pol| is constant over a measurement block
(median 10 events). pol = 0 in 859 data records. 778 of them carry the 999/1 sentinels. The
other 81 have an ordinary dpol and `pol_dt`, and their cause is not resolved.

**+56 is never filled (`reserved_56`).** It is 0 in all 854,933 data and MC records. A
per-event helicity sign such as BPOL would change from event to event like the sign of pol, and
a filled status word would not be zero in every record. The label stays unknown.

**IP position.** In data and MC the PHCHRG helix point (x, y) is the point of closest approach
to (pos_x, pos_y). Among entries with at least 6 tracks, 97% have more than half of their
tracks within 1 um of it. Taken about the origin, no data entry passes. This ties the anchors to
the track reconstruction and shows that MC reconstruction used (0, 0). In data, 25% of the
events have a pos_z equal to a value that repeats within their IP block, which looks like a
fallback when no event vertex is found.

**IP widths.** Data `dpos_xx` and `dpos_yy` have the same median of 1.2 um in 1996, 1997 and
1998 (5 to 95% range 1.0 to 1.7 um), with correlation 0.90 between them. SLC beams were flat, so
equal x and y widths fit a symmetric IP-position uncertainty better than a beam size. The data
cannot test this, so both stay plausible. For `dpos_zz` the per-event pos_z scatters about the
IP-block median with rms 0.87 x dpos_zz. The trend with dpos_zz is weak (r = 0.046 against a
null of 0.011, below the factor 5), so it also stays plausible. The off-diagonal words +24, +32
and +36 are 0 in all 854,933 records. They sit exactly at the off-diagonal slots of the
lower-triangle packing whose diagonal slots carry the widths, so they are now plausible.

### GAP_WORD

The word predates PHVXOV. `qf2144...5nmcwab_96r14` is the one working file with TOC version 3.0.
Its TOC is 68 B (version plus 16 counts, ending with n_PhKElId, without n_PhVxOv), so its
datoff is 220 instead of 224, and the reader's consistency check rejects it. Read from the raw
bytes, each of its 44,891 complete records has length datoff + datsiz. Its data buffer ends with
MCBEAM followed by one zero word. In TOC v4.0 the same zero word follows MCBEAM (MC) or PHEVCL
(data), and the PHVXOV banks come after it. The word is therefore the last word of the version-3
compressed record, kept when PHVXOV was appended. It is not a PHVXOV family word (H-G3 of the
sources note), and it is not alignment padding (offset parity varies, and record lengths are not
multiples of 8). It is 0 in all 854,933 working-file records, 82,845 of them without PHVXOV. The
field is renamed `reserved_end_word` and labelled plausible. The constancy and its exact position
in both format versions are the consistency checks. Its purpose is unknown: it could be a
reserved word or the count of an optional block that is always empty, such as MCPQRK, which the
1995 memo lists as compressed but the TOC does not count.

### Hypotheses of the sources note against the data

| ID | Outcome |
|---|---|
| H-M1 | Constant `XBEAM   ` in all 231,030 v4.0 and 44,891 v3.0 MC records. Plausible. |
| H-M2 | Exact equality with MCHEAD. The vertex-z and track impact-parameter correlations confirm it. |
| H-M3, H-M4 | Exact sums and invariant mass. MCPART primaries reproduce E, px and py, and pz with the opposite sign. |
| H-M5, H-M6 | Component signs as stated. Whether +40 is the electron is not decided (boost sign). |
| H-M7 | Helicity confirmed. The predicted 15% count asymmetry is absent: the MC draws h 50/50. |
| H-P1 | Lower-triangle packing of widths, off-diagonals 0. |
| H-P2, H-P3 | Refuted on disk. +52 is a measurement time difference, +56 is always 0, and neither is STATUS or BPOL. The mini-DST PHBM is not the 1993 PHBEAM layout. |
| H-P4 | Confirmed. MC PHBM is valid at the true offset. "Invalid in MC" came from the reader skipping PHKMC1. |
| H-P5 | Confirmed. \|pol\| is piecewise constant per measurement and the sign is uncorrelated between events. |
| H-G1 | Not alignment padding. |
| H-G2 | Supported. The word existed before PHVXOV was added and sits at the end of the v3 record. |
| H-G3 | Refuted. The word is present in v3.0 records, which have no PHVXOV. |

### Reader issue seen on the way

`JazelleFile.to_arrays()` with the default thread count returned zeroed events (IEVENTH.event
= 0, empty PHPSUM) for 0.6% of the records of `qf1065..._1.7b1`, at different records on repeated
calls. A call with `num_threads=1` matched serial `handle[i]` reads in one test. The analyses of
this section use serial reads only. The issue lies in the reader, outside this lab, so it is
only recorded here.

### Open questions at this stage

1. Boost sign: which beam energy belongs to the electron (two readings above).
2. Whether data `dpos_xx`, `dpos_yy` (1.2 um) are IP-position uncertainties or beam sizes.
3. The purpose of PHBM +56 and of GAP_WORD. Both are 0 in every record, so the data cannot say more.
4. The 81 data records with pol = 0 and an ordinary dpol and `pol_dt`.

## IP error matrix and remaining labels

Inputs: the specs and notes above, the sources note, the time-ordered scan of all working
records from the full scan, every PHCHRG track of the 623,903 data records read serially
(6.15 M tracks), the raw bytes of the TOC v3.0 MC file `qf2144`, and the working sample. The
holdout was not read.

### Expected verify results (written before the runs)

- MCBEAM: the 29 earlier expectations pass unchanged. Only labels and meanings change
  (`beam1_pz` and `beam2_pz` are demoted to plausible).
- PHBM: the 28 earlier expectations pass. Three new ones:
  - `dpos_ratio_vs_event_track_geometry`: on data entries with at least 3 good tracks, the
    share of the event's transverse track information along y, a22/(a11 + a22), correlates with
    log(dpos_xx/dpos_yy) at r ~ +0.14 against a null near 0 (estimate +0.137, null
    +0.002 +- 0.008 on 11,316 entries).
  - `dpos_ratio_sign`: the same correlation is positive (more information along y gives a
    smaller dpos_yy).
  - `dpos_zz_pair_scale`: for pairs of data entries in one IP block with different pos_z, the
    median of |z1 - z2|/dpos_zz is about 0.86 (estimate 0.862 on 8,296 pairs; 0.82 predicted for
    Gaussian vertices with sigma = dpos_zz and 25% of events at the block centre), inside
    [0.7, 1.0].
- GAP_WORD: the 5 expectations pass unchanged.

### Verify results

All 65 expectations pass on the working sample, as expected above: MCBEAM 29 of 29, PHBM 31 of
31, GAP_WORD 5 of 5. The new PHBM expectations give `dpos_ratio_vs_event_track_geometry`
r = 0.137 (null -0.009, 11,316 entries), `dpos_ratio_sign` 1.00000 and `dpos_zz_pair_scale`
1.00000 (median 0.862). No byte is uncovered and none overlaps.

### PHBM: the IP error matrix

An IP block is a run of consecutive data records that share pos_x and pos_y. The 623,903 data
records form 11,010 blocks with a median of 57 records (10 to 90%: 36 to 74), lasting about
20 min. dpos_xx, dpos_yy and dpos_zz are constant within 99.98% or more of the blocks.

**dpos_xx and dpos_yy are the statistical errors of the block's IP fit.** Every PHCHRG track of
every data record was read serially. For each block, the transverse IP is refitted from the
block's own tracks. The refit uses tracks with at least 3 VXD hits, pt > 0.5 GeV and
|d0| < 500 um, weights 1/dhlxpar[9], and three passes of 3-sigma trimming, with the model
d0 = -Delta X sin phi + Delta Y cos phi about the block's PHBM IP. The results:

- The refit reproduces the PHBM IP with a MAD-sigma of 1.4 um in x and y, close to dpos (1.2 um).
  About the IP of the next block it is 4.2 um (x) and 3.9 um (y), and about a random block of the
  same file 11.6 um and 14.5 um. So pos_x, pos_y are a fit of these tracks. The refit sits
  +1.0 to +1.4 um off in x and +0.35 to +0.4 um in y, depending on the cuts, presumably from
  track selection or the helix parameterization.
- The x/y ratio of the PHBM errors follows the refit. corr(log(dpos_xx/dpos_yy), log(sX/sY)) is
  +0.763 over 10,828 blocks, against +0.009 +- 0.011 with dpos shuffled between blocks of a file.
  The slope is 0.87 and the intercept 0.005. Other cuts give 0.752 (unweighted), 0.779 (10 um
  error floor) and 0.790 (>= 2 VXD hits, pt > 1 GeV). This test fixes which word belongs to x
  and which to y.
- Each error alone follows the refit error of the same coordinate: corr(log sX, log dpos_xx) =
  0.37 and corr(log sY, log dpos_yy) = 0.36, against 0.11 to 0.12 for the crossed pairs and nulls
  of 0.04 to 0.05. The nulls are not zero because the errors drift within a file.
- The PHBM errors are 1.15 times the refit errors with the default cuts. With a 10 um error
  floor they are 0.81 times. So the scale depends on the track model, while the ratio does not.
- The refit has an x-y correlation coefficient of median |rho| = 0.09 (10 to 90%: 0.02 to 0.22).
  PHBM stores 0 at dpos_xy, so only the diagonal is kept.

A beam-size reading does not fit. The block-to-block geometry of the tracks cannot change the
beam size, and the SLC beam spot is flat while the stored x and y medians are equal. The
per-entry form of the ratio test, the event's share a22/(a11 + a22) of track information along y
against log(dpos_xx/dpos_yy), is now the verify expectation `dpos_ratio_vs_event_track_geometry`.
Both words are now confirmed. In MC they are a fixed assigned value: 3.5 um in the qqbar
production (generated IP spread 6.0 um, Gaussian) and 7.0 um in the TOC v3.0 production
(generated spread 7.0 um).

Block-to-block jumps of the IP agree. Between consecutive blocks of a file, |Delta pos_x| grows
with sqrt(dpos_xx,1^2 + dpos_xx,2^2) (corr of the logs 0.113, null 0.000 +- 0.009). The jump pull
has a MAD-sigma of 2.2 and the jump also grows with the time gap (corr 0.16), so the IP moves
between blocks by more than the fit error. The errors do not follow the number of mini-DST
records in the block (corr -0.06), so the fit's event set is not exactly the block's records.

**dpos_zz is the luminous-region length of the block.** In each block, the pos_z value that
repeats (25.3% of the records) is separated from the per-event values:

- The repeated value is the block's z centre. It equals the median of the other events' pos_z
  (corr 0.969 over 10,393 blocks, difference MAD-sigma 115 um, about dpos_zz/sqrt(N)). 99.6% of
  blocks have exactly one repeated value. So pos_z is the event vertex z, or the block centre when
  the event has no vertex.
- The other events scatter about that centre with sigma = dpos_zz. Per block, the MAD-sigma of
  their pos_z over dpos_zz has median 1.006, and corr(log MAD-sigma, log dpos_zz) = 0.449 against
  0.075 +- 0.009 with dpos_zz shuffled within files. Per event, |pos_z - centre|/dpos_zz has
  median 0.6726 over 465,195 events, where a Gaussian gives 0.674. The plain standard deviation
  is 1.22 dpos_zz, so the stored value is a robust width, with tails from badly measured
  vertices.
- In the working sample, pairs of entries from one block with different pos_z give a median
  |z1 - z2|/dpos_zz of 0.862, against 0.824 predicted for that mixture (verify
  `dpos_zz_pair_scale`).
- MC: 0.07 cm = rms of the generated IP z (0.0701 in the qqbar production, 0.0700 in v3.0), and
  the MC fallback -0.53 is the generated mean z.

dpos_zz is therefore confirmed as sigma_z of the luminous region. Read as an error matrix, the
six words are the error of the IP assigned to the event: the fit error across the beam, and the
luminous length along it, which is the error of pos_z when it falls back to the block centre.
The per-event trend of the full scan (r = 0.046) was weak because the vertex distribution has
long tails and a quarter of the events sit at the centre.

### PHBM: pol = 0 with a measurement, and +56

**Unknown helicity.** The 81 data records with pol = 0 but an ordinary dpol and `pol_dt` all lie
on the measurement time line of a neighbour within +-3 records. They share its dpol, and their
`pol_dt` points to the same measurement time within 2 s. 58 of them are in one stretch of run
40412 (qf1070 14.7b4, 5,620 s, 10 measurements). The others are isolated records whose
neighbours have |pol| from 0.36 to 0.79. So pol = h x |P| with h = 0 when the helicity of the
crossing is missing. The template's BPOL "(1,0,-1)" describes the same three states, but in the
mini-DST the sign lives in pol itself. The meaning of `pol` now says this.

**+56 in the second production.** Read from the raw bytes of `qf2144`, PHBM +56 is 0 in all
44,891 records, as are `pol_dt` and dpol, and pol equals the MCBEAM helicity in every record.
dpos is (7, 0, 7, 0, 0, 700) um there. The word is 0 in every record of both format versions.
That constancy is a data-derived consistency check for the reading "unused word", so
`reserved_56` moves from unknown to plausible. A status word would change with run conditions
and a helicity sign with the event, and the word does neither.

### MCBEAM

The layout and all identities are unchanged. Two labels are demoted. `beam1_pz` and `beam2_pz`
equal -`beam1_e` and +`beam2_e` bit for bit, so their only content beyond the energies is the
sign. No physics check confirms that sign as a detector direction. The generated final state has
pz = E1 - E2, so it needs the beam carrying E1 to move along +z, the opposite of the sign of +48.
The check `left_handed_quark_follows_beam1` multiplies by the constant sign of +48 and tests the
helicity, not this field. Both fields are now plausible: exact identities, with the direction
stated in MCBEAM's own convention. `pz_total` stays confirmed, because its per-event value
(+-0.4 GeV) is matched by the MCPART final state with the sign stated in its meaning. `beam1_e`
and `beam2_e` stay confirmed. The final-state E and pz fix both energies event by event.

The boost-sign question stays open. No observable in these banks depends on which beam energy
belongs to the electron. The two beam energy distributions are identical (mean 45.640 GeV, rms
0.072 GeV over all 231,030 records). Their correlations with each other, with the generated IP
and with the helicity are all below 0.005 in magnitude.

### GAP_WORD

Unchanged and plausible. It is not a word of PHEVCL, since in MC MCBEAM sits between PHEVCL and
the gap word. It is not a word of MCBEAM either, since data records have the word and no MCBEAM.
The 1995 memo (a dated hint) says the TOC is "an incomplete list" of the compressed blocks, and it
lists MCPQRK as compressed although the TOC has no count for it. It also asks that the size of a
variable-length block be stored first, in a fixed place. A fixed in-record count of an optional
block that is always empty here, such as MCPQRK, fits every observation. Data records also carry
the fixed MC block MCHEAD, filled with zeros. The data cannot test this reading because the word
is 0 in every record of both format versions. The label stays plausible on constancy and position.

### Hypotheses of the sources note, updated

| ID | Outcome |
|---|---|
| H-P1 | Confirmed and sharpened. The diagonal holds sigmas: the IP-fit errors in x and y, which follow the block's track geometry, and the luminous length in z. The off-diagonals are 0, although the fit has an x-y correlation. |
| H-P3 | The three BPOL states (+1, 0, -1) appear as the sign of pol and pol = 0 with a valid measurement. No separate word holds them. |
| H-M5, H-M6 | The component signs are MCBEAM's own convention. The final state reverses them in the detector frame, so `beam1_pz` and `beam2_pz` are demoted to plausible. |
| H-G2 | Unchanged. The MCPQRK-count reading fits but cannot be tested. |

### Open questions at this stage

1. Boost sign: which beam energy belongs to the electron. The two readings of the full scan remain.
2. The +1 um offset in x between the track refit and the PHBM IP, and the scale factor between
   the PHBM errors and a simple track fit. Both point to SLD's exact IP-fit selection, which these
   banks do not record.
3. The purpose of PHBM +56 and of GAP_WORD. Both are 0 in every record of both format versions.

## Helicity convention, data A_LR and the gap word

Inputs: the specs and notes above, the sources note, the time-ordered scan of all working
records, the serial jet-charge table of the full scan, the census TOC counts of all working
files, the archived MCPQRK template and workbook page cited below, the reader's family read
order (`src/JazelleFile.cpp`), and the working sample. The holdout was not read.

### Expected verify results (written before the runs)

The estimates below were computed on the working sample with the verify thrust axis and PHBM at
its true offset.

- MCBEAM: the 29 earlier expectations pass unchanged. One new expectation,
  `helicity_vs_hemisphere_jet_charge`, uses the reconstructed PHPSUM charges, independent of MCPART.
  On MC entries with at least 7 PHPSUM entries, T > 0.8 and |cos theta_T| < 0.8, the statistic
  <-h * (Q_F - Q_B) * t_z> with kappa = 0.5 should be +0.301 +- 0.026 (8,391 events, 11.7 sigma),
  above the 5 sigma threshold.
- PHBM: the 31 earlier expectations pass unchanged. Two new ones:
  - `data_pol_sign_matches_mc_helicity_in_jet_charge`: the same statistic with h = sign(pol)
    should be +0.145 +- 0.030 in data (10,834 events, 4.9 sigma) and +0.301 +- 0.026 in MC. Both
    must exceed 3 sigma with the same sign.
  - `data_left_right_asymmetry`: in data entries with TOC n_phchrg >= 7 and pol != 0,
    A_LR = <-sign(pol)>/<|pol|> should be +0.141 +- 0.012 (12,412 entries). It must lie inside
    [0.10, 0.20] and exceed 5 sigma.
- GAP_WORD: the 5 expectations pass unchanged.

### Verify results

The first run of the two jet-charge expectations stopped with `KeyError: '__import__'`. Under
verify's `eval` with empty builtins, the ndarray methods `.mean()` and `.std()` fail in NumPy
2.4, while the functions `np.mean` and `np.std` work. After that substitution all 68
expectations pass on the working sample: MCBEAM 30 of 30, PHBM 33 of 33, GAP_WORD 5 of 5. The
three new expectations pass with the estimates above, since they use the same thrust axis and
the same entries. No byte is uncovered and none overlaps.

### Helicity sign convention in verify

The jet-charge result of the full scan tied the MC helicity convention to the data sign of pol,
but it lived only in the notes because its per-event correlation is small. The two new relations
test the mean of -h * (Q_F - Q_B) * t_z against its standard error instead. In the working sample
it is +0.301 +- 0.026 in MC and +0.145 +- 0.030 in data, with the same selection and thrust axis
as verify. The data/MC ratio of 0.48 +- 0.11 lies 2.3 sigma below the data polarization
(<|pol|> = 0.735). The full-file ratio of the full scan is 0.66, and the non-Z records that
dilute A_LR (next section) also dilute the data jet charge. Both statistics are computed from
PHPSUM charges and momenta, without MCPART. So the convention "h = -1 is left-handed" in MCBEAM
now rests on a verify-level check, as well as on the quark A_FB against the e- direction.

### PHBM: data A_LR

The Z cross section is larger for left-handed electrons, so a correct sign and scale of pol give
A_LR = <-sign(pol)>/<|pol|> ~ +0.15 in hadronic events (SLD, hep-ex/0004026). Merging pol (true
offset, all 623,044 data records with pol != 0) with the census TOC counts gives:

| cut on TOC n_phchrg | records | A_LR |
|---|---|---|
| none | 623,044 | +0.1040 +- 0.0017 |
| >= 3 | 432,406 | +0.1338 +- 0.0021 |
| >= 7 | 394,627 | +0.1398 +- 0.0022 |
| >= 11 | 363,710 | +0.1439 +- 0.0022 |

By year (>= 7 tracks) it is 0.145 +- 0.006 (1996), 0.136 +- 0.004 (1997) and 0.141 +- 0.003
(1998). The sign and the size confirm the anchor convention pol < 0 = left-handed and the reading
of |pol| as the beam polarization. The rise with multiplicity shows that low-multiplicity
records, which are mostly not Z -> qqbar (for example Bhabha and two-photon events), dilute the
asymmetry. The remaining shortfall of about 0.01 at >= 11 tracks is at the level that a full
hadronic selection and the background and polarimeter corrections of the published analysis
address. That analysis is outside this lab. The thrust-based selection of the jet-charge test
gives 0.1340 +- 0.0023. The verify expectation `data_left_right_asymmetry` uses >= 7 charged
tracks and requires a value inside [0.10, 0.20], above 5 sigma.

### GAP_WORD: the remaining candidates

The decision stays: a field, not padding. It is a fixed word of the record format at the same
place in both TOC versions, and its offset parity varies. Two more candidates were tested or
weighed.

- **Not PHKELID.** In the TOC, `n_PhKElId` sits between `n_McBeam` and `n_PhVxOv`, which is where
  the word sits in the record. But the reader finds PHKELID between PHKTRK and PHPOINT
  (`src/JazelleFile.cpp`), and the census TOC has n_phkelid > 0 in 688,973 of the 854,933
  working records (470,680 data, 218,293 MC), while the word is 0 in all of them. So it is
  neither the PHKELID count nor a PHKELID family word.
- **MCPQRK (untested).** The archived template
  `https://www-sld.slac.stanford.edu/ducs/prod/mc/mcpqrk.template` (v0.00, 1 Aug 1994, owned by
  T. Junk, the author of the compressor) defines MCPQRK as "MC primary quark", `Maxid=1`, with
  THETA, PHI, CHI, FLAVOR and STAT (20 B). It is filled from JETSET 6.3 right after LUXDIF. The
  1995 memo lists MCPQRK as compressed, and the TOC has no count for it. The memo also asks that
  the size of a variable block be stored first in a fixed place. A 1994 IDA session in the
  workbook (`https://www-sld.slac.stanford.edu/sldwww/workbook/firstday.html`, a data event of
  run 27840) lists the MCPQRK family with 0 banks. A presence count of 0 or 1, followed by the
  20-B bank when it is 1, would sit after the last MC bank, which is where the word is. All of
  this is documentation, and the word is 0 everywhere, so the data cannot test it. The label
  stays plausible, and the candidate is in the meaning.

### MCBEAM and the boost sign

The layout and labels are unchanged. The two readings of the boost sign from the full scan
remain. One more argument was weighed, without a test. If MCSLC handed MCBEAM's four-vectors to
a generator that conserves momentum in its own frame, the final state would carry pz = pz_total
in that frame. The detector-frame final state carries -pz_total, so it would be the generator
frame rotated by pi about a transverse axis. In that frame the left-handed quark follows beam 2,
which would make beam 2 the electron. MCBEAM's IP agrees with the detector frame in all three
coordinates, though (MCHEAD, PHBM pos_z, track impact parameters). That reading would need the
positions and the momenta of one bank in different frames. The 1995 description lists the
electron first. ISR photons do not help: they follow the beam directions, but their energy
fraction does not depend on which beam they come from, and the two beam-energy distributions are
identical. The field names stay `beam1_*` and `beam2_*`.

### Hypotheses of the sources note, updated

| ID | Outcome |
|---|---|
| H-M7 | The helicity sign convention now has a verify-level check against data (jet charge, same sign in data and MC). |
| H-P5 | Sign and magnitude of data pol reproduce A_LR ~ 0.14 in events with >= 7 charged tracks. |
| H-G2 | MCPQRK is the concrete candidate (template: `Maxid=1`, 20 B). It cannot be tested. |
| H-G3 | Still refuted. PHKELID is also excluded by the count relation. |

### Open questions at this stage

1. Boost sign: which beam energy belongs to the electron. Neither reading can be tested with these banks.
2. The purpose of PHBM +56 and of GAP_WORD. Both are 0 in every record of both format versions. MCPQRK is the documented candidate for GAP_WORD.
3. The scale of the PHBM IP errors relative to a simple track fit, and the +1 um x offset (previous section).

## Review and final fields

The specs of the previous section were then reviewed in three independent ways: on the holdout
(the holdout verify reports and the full holdout files), with separate physics checks that use
the reconstruction only, and against alternative types, offsets, swaps and signs. No field was
refuted or downgraded, so every label stays as in the previous section. The specs now carry the
evidence of each field that survived the review (only the label and evidence values changed).
After the edit verify still passes 68 of 68 expectations on the working sample (MCBEAM 30,
PHBM 33, GAP_WORD 5), with no uncovered or overlapping byte.

All three reviews upheld each of the 29 fields from MCBEAM `name` to PHBM `dpos_zz`. For PHBM
`pol` only two outcomes are recorded, both upheld, and none for PHBM `dpol`, `pol_dt`,
`reserved_56` or GAP_WORD `reserved_end_word`. Those five keep their earlier labels. Their
holdout verify expectations all pass.

### Final fields

Offsets in bytes, types as in verify (f4 = VAX F-float).

| block | offset | type | name | meaning | final label | evidence |
|---|---|---|---|---|---|---|
| MCBEAM | 0 | ascii8 | name | entry label `'XBEAM   '` | plausible | constant in every v4.0, v3.0 and holdout MC record |
| MCBEAM | 8 | f4 | ip_x | generated IP x (cm, detector frame) | confirmed | = MCHEAD ipx; track impact-parameter fit r = 0.439 (null 0.021), holdout 0.436 |
| MCBEAM | 12 | f4 | ip_y | generated IP y (cm, detector frame) | confirmed | = MCHEAD ipy; track impact-parameter fit r = 0.465 (null 0.000), holdout 0.480 |
| MCBEAM | 16 | f4 | ip_z | generated IP z (cm, detector frame) | confirmed | = MCHEAD ipz; median VXD helix z r = 0.965, PHBM pos_z r = 0.663 |
| MCBEAM | 20 | f4 | px_total | x momentum of the e+e- system, always 0 | plausible | 0 everywhere = summed MCPART primary px |
| MCBEAM | 24 | f4 | py_total | y momentum of the e+e- system, always 0 | plausible | 0 everywhere = summed MCPART primary py |
| MCBEAM | 28 | f4 | pz_total | beam1_pz + beam2_pz = E2 - E1 (MCBEAM components) | confirmed | MCPART primaries sum to -pz_total within 6.7e-6 GeV |
| MCBEAM | 32 | f4 | e_total | E1 + E2 (GeV) | confirmed | = MCPART primary energy sum (rms 0.01 MeV), +32/+36 swap refuted |
| MCBEAM | 36 | f4 | ecm | generated sqrt(s) (GeV) | confirmed | = MCPART invariant mass to 0.02 MeV; PHBM ecm is its 0.05 GeV smear |
| MCBEAM | 40 | f4 | beam1_px | beam 1 px, always 0 | plausible | 0 everywhere |
| MCBEAM | 44 | f4 | beam1_py | beam 1 py, always 0 | plausible | 0 everywhere |
| MCBEAM | 48 | f4 | beam1_pz | -beam1_e (along -z in MCBEAM's convention) | plausible | bit-identical to -beam1_e; sign has no detector-frame check |
| MCBEAM | 52 | f4 | beam1_e | energy of the beam moving along +z in the detector frame | confirmed | = (E + pz)/2 of the MCPART primaries to 0.01 MeV, crossed 102 MeV |
| MCBEAM | 56 | f4 | beam2_px | beam 2 px, always 0 | plausible | 0 everywhere |
| MCBEAM | 60 | f4 | beam2_py | beam 2 py, always 0 | plausible | 0 everywhere |
| MCBEAM | 64 | f4 | beam2_pz | +beam2_e (along +z in MCBEAM's convention) | plausible | bit-identical to +beam2_e; sign has no detector-frame check |
| MCBEAM | 68 | f4 | beam2_e | energy of the beam moving along -z | confirmed | = (E - pz)/2 of the MCPART primaries to 0.01 MeV |
| MCBEAM | 72 | f4 | helicity | generated e- helicity, -1 left, +1 right, \|P\| = 1, 50/50 | confirmed | quark A_FB -0.632/+0.623 = (3/4)A_f per flavour; jet charge 11.7 sigma, data sign |
| PHBM | 0 | f4 | ecm | sqrt(s) (GeV), -999 when not measured | confirmed | anchor; MC = MCBEAM ecm smeared, r = 0.906 (holdout 0.903) |
| PHBM | 4 | f4 | decm | ecm uncertainty (GeV), -999 with ecm | confirmed | anchor; MC 0.05 = rms(PHBM - MCBEAM ecm) 0.048 |
| PHBM | 8 | f4 | pos_x | IP x of the IP block (cm), 0 in MC | confirmed | anchor; block refit MAD 1.4 um vs 4.2 um next and 11.6 um random block |
| PHBM | 12 | f4 | pos_y | IP y of the IP block (cm), 0 in MC | confirmed | anchor; block refit MAD 1.4 um vs 3.9 um next and 14.5 um random block |
| PHBM | 16 | f4 | pos_z | event vertex z, block centre without a vertex, MC fallback -0.53 | confirmed | anchor; fallback = block median (corr 0.969), MC follows ip_z |
| PHBM | 20 | f4 | dpos_xx | 1-sigma x error of the IP-block fit (cm) | confirmed | refit ratio test r = 0.763 vs null 0.009 (holdout 0.752), thrust-azimuth 5.3 sigma |
| PHBM | 24 | f4 | dpos_xy | xy slot of the packed IP matrix, always 0 | plausible | 0 in all records; slot fixed by the diagonal |
| PHBM | 28 | f4 | dpos_yy | 1-sigma y error of the IP-block fit (cm) | confirmed | refit corr 0.36 vs crossed 0.12, null 0.04; thrust-azimuth 9.0 sigma |
| PHBM | 32 | f4 | dpos_xz | xz slot of the packed IP matrix, always 0 | plausible | 0 in all records; slot fixed by the diagonal |
| PHBM | 36 | f4 | dpos_yz | yz slot of the packed IP matrix, always 0 | plausible | 0 in all records; slot fixed by the diagonal |
| PHBM | 40 | f4 | dpos_zz | luminous-region sigma_z of the IP block (cm) | confirmed | block MAD of pos_z / dpos_zz median 1.006, corr 0.449 vs null 0.075 |
| PHBM | 44 | f4 | pol | signed e- polarization (helicity x \|P\|), 0 when missing, MC = helicity | confirmed | anchor; data A_LR +0.140 +- 0.002, jet-charge sign = MC helicity sign |
| PHBM | 48 | f4 | dpol | polarimeter measurement error, 1 when pol missing, 0 in MC | confirmed | anchor; constant per measurement, sentinel with pol_dt = 999 |
| PHBM | 52 | f4 | pol_dt | days between event and polarimeter measurement, 999 none, 0 fixed average | confirmed | event clock reproduces it within 2 s in 100% of pairs (shuffled 1.7%) |
| PHBM | 56 | bits32 | reserved_56 | unused word, no status or BPOL | plausible | 0 in every v4.0, v3.0 and holdout record |
| GAP_WORD | 0 | u4 | reserved_end_word | reserved word closing the v3.0 record, before PHVXOV in v4.0 | plausible | 0 everywhere, one per record, offset parity varies |

### Caveats from the review

None changed a label. These caveats remain.

1. **Helicity convention.** "-1 = left-handed" holds relative to the data geometry and the PHBM
   pol convention, not for the generator's internal e- direction. At Born level a left-handed e-
   along -z gives the same final state as a right-handed e- along +z. The two differ only in the
   (1 +- A_e) rates, which the 50/50 MC does not sample, and in a photon-exchange term well below
   the statistics.
2. **Beam assignment.** Data A_LR and the data jet charge put the e- along -z, which matches the
   sign of `beam1_pz`. MCPART momentum balance gives `beam1_e` to the beam moving along +z. Under
   the operational convention the electron of the simulated event therefore carries `beam2_e`.
   The specs keep the MCBEAM-convention wording for +48 and +64 and label them plausible.
3. **Consistency checks are not discriminating tests.** The PHBM ecm correlation (r = 0.906)
   compares against a smeared copy of the generated value and cannot tell +36 from +32. The
   MCPART invariant mass does. `dpos_zz_pair_scale` gives median 1.009 with the true dpos_zz and
   0.996 with a random block's value, so it checks only the scale.
4. **Two holdout-sample expectations fail for lack of statistics.**
   `dpos_ratio_vs_event_track_geometry` gives r = 0.096 against the 0.1 threshold (null -0.003,
   1,716 entries), and `data_left_right_asymmetry` gives +0.129 +- 0.031 (4.1 sigma against the
   5 sigma requirement, 1,878 events). The same tests on the full holdout files give +0.752
   (block-refit ratio) and A_LR = +0.153 +- 0.009.
5. **Zero words.** For px_total, py_total, the beam px and py, the three off-diagonal dpos
   slots, `reserved_56` and the gap word, a reserved word predicts the same values. The names
   rest on the four-vector pattern or on the slot position.
6. **Smaller corrections.** ecm = -999 occurs in about 4% of the data records. The MC pos_z fallback is 1.2% of working and 0.72% of holdout MC entries.

### Open questions, by value

1. Which MCBEAM beam is the electron. It matters to anyone who combines the beam energies or
   the ISR with the helicity. These banks cannot decide it. The generator interface code, or an
   MC sample generated with (1 +- A_e) rates, could.
2. Thresholds of the two expectations that fail on the holdout sample. Setting them from the
   significance expected at the sample size, or testing on full files, would separate a lack of
   statistics from a wrong reading.
3. Why ip_z against MC PHBM pos_z gives r = 0.663 on the working sample, 0.986 on the holdout
   sample and 0.685 on the full holdout file. The fallback fraction and the event mix differ
   between these sets, and the selection that gives the high value is not identified.
4. The scale of the PHBM IP errors relative to a simple track fit (median ratio 1.15) and the
   +1 um x offset, both set by SLD's IP-fit selection.
5. The purpose of PHBM +56 and of GAP_WORD (MCPQRK presence count is the documented candidate).
   Both are 0 in every record of both format versions, so only a file where they are nonzero can
   test them.
