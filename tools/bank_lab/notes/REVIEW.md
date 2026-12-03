# Mini-DST bank decoding: review (2026-11-17)

This note summarises the field meanings of the record tail (PHKMC1, PHBM, PHEVCL, MCBEAM, the gap
word, PHVXOV) and of the two relation banks whose names were provisional (PHKCHRG, PHWMC), and
records the decisions for the decoders. The byte structure of the tail was settled before, on all
919,189 readable records. The data decide every layout. The 1994 to 1996 templates only suggested
candidate names, and agreement with a template never raised a label.

Labels:

- **confirmed:** the type fits, and at least one physics check that is independent of the field's
  own definition beats a shuffled null on the holdout;
- **plausible:** the type and range fit, plus a data-derived consistency check (an exact identity,
  a count relation or constancy);
- **unknown:** typed only.

Each block has a spec in `specs/<BLOCK>.yaml` with its expectations, and a notes file in
`notes/<BANK>.md` with the full evidence. `python -m bank_lab.verify specs/<BLOCK>.yaml --sample
working|holdout` replays the checks. The holdout is one data file per year and one MC file, kept
out of all work except the final checks.

## Summary

| Block | Size | Fields confirmed / plausible / unknown | Bytes confirmed / plausible / unknown |
|---|---|---|---|
| PHKMC1 pass 1 (MC) | 20 B | 6 / 0 / 0 | 20 / 0 / 0 |
| PHKMC1 pass 2 (MC) | 4 B | 2 / 0 / 0 | 4 / 0 / 0 |
| PHBM | 60 B | 11 / 4 / 0 | 44 / 16 / 0 |
| PHEVCL | 72 B | 3 / 3 / 16 | 8 / 10 / 54 |
| MCBEAM (MC) | 76 B | 9 / 9 / 0 | 36 / 40 / 0 |
| gap word | 4 B | 0 / 1 / 0 | 0 / 4 / 0 |
| PHVXOV header | 16 B | 3 / 1 / 0 | 12 / 4 / 0 |
| PHVXOV hit | 80 B | 16 / 2 / 4 | 56 / 8 / 16 |
| PHKCHRG pass 1 | 16 B | 5 / 0 / 0 | 16 / 0 / 0 |
| PHKCHRG pass 2 | 4 B | 2 / 0 / 0 | 4 / 0 / 0 |
| PHWMC header (MC) | 20 B | 2 / 3 / 0 | 8 / 12 / 0 |
| PHWMC pair (MC) | 8 B | 3 / 0 / 0 | 8 / 0 / 0 |

Every plausible field is a constant, an id equal to its position, or a copy of a count. Every
unknown field is a word that is always 0, apart from five PHEVCL words that hold leftovers from
earlier processing.

A scan of all 919,189 readable records and their 38,682,502 VXD hits finds every always-zero word
0 in every record:

- PHBM +24, +32, +36 and +56;
- the gap word;
- MCBEAM +20, +24, +40, +44, +56 and +60;
- PHEVCL +0..+31, +44..+55, +60 and +64, data +56..+59 and MC +66..+69;
- PHVXOV hit +36, +40, +48 and +64.

## Decisions for the decoders

These decisions were accepted on 2026-11-18.

1. **MCPART energy.** The reader rebuilds omitted MCPART energies with masses in the wrong particle
   numbering (see "Reader bugs"). Fixing it changes `mcpart_e` for most MC particles.
   *Decision:* keep the JETSET 6 ptype numbering and take the masses from the 1992 Review of
   Particle Properties, which the compression memo
   (https://www-sld.slac.stanford.edu/sldwww/compress.html) names as the source of the masses the
   compressor assumes. Test the table with the two-body decay masses below. The 1992 values differ
   from the JETSET 6 ones by about 1e-5 GeV, which these tests cannot resolve.
2. **Field renames.** PHKCHRG `match_distance` (+4), `delta_phi` (+8), `delta_theta` (+12) become
   `match_probability`, `polar_pull`, `azimuthal_pull`. The old names also swap phi and theta: +8
   is the polar pull. PHWMC pair `id`, `count`, `value` become `contribution_code`, `n_hits`,
   `mcpart_id`. This breaks the jazelle 0.4.0 Python API.
   *Decision:* rename, and keep the old names as deprecated aliases for one release.
3. **Words without a meaning.** *Decision:* the decoders skip words that are always 0, and the
   per-record closure status reports any that is ever nonzero. The PHEVCL words that hold content
   (+32, +36, +66, +68, +70) are kept as raw integers.
4. **PHVXOV banks with link = 0.** These are VXD-only candidates, not particles: in MC 45% hold only
   hits no generated particle made, and about 30% share a hit with another bank.
   *Decision:* keep them as stored, with the link documented, and leave any deduplication to the
   analysis.
5. **MCBEAM beams and helicity sign.** The data cannot tell which beam is the electron, because
   flipping the beam direction and the helicity sign gives the same events. The helicity uses the
   sign convention of data PHBM `pol`, since MC PHBM `pol` equals it bit for bit.
   *Decision:* keep the neutral names `beam1` and `beam2` (beam 1 moves along +z in the detector
   frame) and document the helicity through PHBM `pol`.
6. **PHEVCL bit names.** *Decision:* use the template names for all bits in use, and mark in the
   docs which ones a physics check supports and which rest on the template or a trigger bit only.

## Reader bugs and corrections for the decoders

| Item | Problem | Effect |
|---|---|---|
| MC PHBM | the reader skips PHKMC1, so it decodes PHBM from PHKMC1 bytes | MC PHBM is garbage in jazelle <= 0.4.0 and Zenodo v3 |
| MCPART charge | sign inverted, 1/3 and 2/3 swapped | wrong MCPART `charge` in jazelle <= 0.4.0 and Zenodo v3 |
| MCPART energy | `massForPtype` uses another numbering: e+- get the K+- mass, mu+- the proton mass, nu_e the K0 mass, nu_mu the neutron mass, and pi+-, pi0, K+-, K0, p, n get 0 | wrong `mcpart_e` in jazelle <= 0.4.0 and Zenodo v3, e.g. a 1 GeV proton comes out 27% low |
| PHEVCL | `PHEVCL::read` decodes the 30-byte template and returns 72; the template's thrust and status slots are 0 on disk | wrong PHEVCL fields today |
| PHKCHRG, PHWMC names | provisional names do not match the meanings; PHKCHRG `delta_phi` is the polar pull and `delta_theta` the azimuthal pull | see decision 2 |
| PHKLUS docs | `wcth`, `wphi` (and the `2`/`3` sub-cluster variants) are widths, not energy-weighted directions; the header comments are wrong | documentation only |

The ptype numbering is JETSET 6: 1 gamma, 7 e-, 8 nu_e, 9 mu-, 10 nu_mu, 12 nu_tau, 17 pi+,
18 K+, 23 pi0, 37 K0S, 38 K0L, 41 p, 42 n, 91 to 93 d, t, alpha. With these masses the two-body
decays in MCPART give pi0 -> gamma gamma 0.1350, eta -> gamma gamma 0.5475, K0S -> pi+ pi- 0.4977,
Lambda -> p pi- 1.1156, Sigma- -> n pi- 1.1975 and phi -> K+ K- 1.0196 GeV. The PHWMC pair halves
in the reader are in the right order.

## Banks

### PHKMC1: calorimeter cluster to MC particle (MC only)

| Off | Type | Field | Label | Meaning |
|---|---|---|---|---|
| P1 +0 | u2 | `mcpart_id` | confirmed | MCPART id of the particle |
| P1 +2 | u2 | `own_id` | confirmed | relation id, the join key of the two passes |
| P1 +4 | f4 | `e` | confirmed | energy (GeV, raw PHKLUS scale) the particle and its shower left in the cluster |
| P1 +8..+16 | 3 x f4 | `x`, `y`, `z` | confirmed | where the particle reached the LAC (cm), or where it stopped if earlier |
| P2 +0 | u2 | `phklus_id` | confirmed | PHKLUS id of the cluster |
| P2 +2 | u2 | `own_id` | confirmed | relation id, the same set as pass 1 |

- `e` equals the reader's MCPNT ECONTRIB bit for bit in all 878,008 pairs, and the summed `e` per
  cluster follows `eraw` with r = 0.981 and slope 0.996. It is not an exact partition of `eraw`.
- The entry points lie on a 48-sided barrel face (apothem 192.68 cm) and on endcap planes at
  |z| = 228.13 cm. Their direction matches the linked cluster with r = 0.994. Charged particles
  bend as in a 0.61 T field.
- The relations match the KAL-bit MCPNT relations one to one. Own ids are not 1..n: they skip the
  ids of banks the mini-DST dropped together with their MCPART.

### PHBM: beam and IP (data and MC)

| Off | Type | Field | Label | Meaning |
|---|---|---|---|---|
| +0 | f4 | `ecm` | confirmed | sqrt(s) (GeV), -999 when not measured (about 4% of data records) |
| +4 | f4 | `decm` | confirmed | its error |
| +8, +12 | f4 | `pos_x`, `pos_y` | confirmed | IP-block fit (cm), 0 in MC |
| +16 | f4 | `pos_z` | confirmed | event vertex z, the IP-block centre when there is no vertex (25% of data) |
| +20..+40 | 6 x f4 | `dpos` | xx, yy, zz confirmed; xy, xz, yz plausible | packed lower triangle: 1 sigma errors of the IP-block fit and the luminous-region sigma_z; the off-diagonal slots are always 0 |
| +44 | f4 | `pol` | confirmed | signed e- polarization (negative = left-handed); in MC equal to the MCBEAM helicity |
| +48 | f4 | `dpol` | confirmed | its error, 1 when missing, 0 in MC |
| +52 | f4 | `pol_dt` | confirmed | days between the event and its polarimeter measurement, 999 for none, 0 for the fixed average |
| +56 | bits32 | `reserved_56` | plausible | always 0; there is no status word or BPOL |

The anchors `ecm`, `pos` and `pol` are unchanged. In MC, read at its true offset, `ecm` is the
MCBEAM value smeared by 0.05 GeV and `pos_z` follows the generated IP.

### MCBEAM: generated beams (MC only)

| Off | Type | Field | Label | Meaning |
|---|---|---|---|---|
| +0 | ascii8 | `name` | plausible | `XBEAM   ` in every record |
| +8..+16 | 3 x f4 | `ip_x`, `ip_y`, `ip_z` | confirmed | generated IP (cm), bit-identical to MCHEAD |
| +20, +24 | f4 | `px_total`, `py_total` | plausible | always 0 |
| +28 | f4 | `pz_total` | confirmed | beam 1 pz + beam 2 pz; the generated final state carries -pz_total, so MCBEAM's z axis is opposite to the detector's |
| +32 | f4 | `e_total` | confirmed | beam 1 E + beam 2 E |
| +36 | f4 | `ecm` | confirmed | generated sqrt(s) (GeV) |
| +40..+52 | 4 x f4 | beam 1 (px, py, pz, E) | E confirmed, the rest plausible | pz = -E in MCBEAM components; moves along +z in the detector frame |
| +56..+68 | 4 x f4 | beam 2 (px, py, pz, E) | E confirmed, the rest plausible | pz = +E |
| +72 | f4 | `helicity` | confirmed | +-1, full polarization, drawn 50/50 |

The MCPART primaries reproduce `pz_total`, `e_total` and the beam energies to float precision.
The quark forward-backward asymmetry follows the helicity as (3/4) A_f per flavour, and the
jet-charge test gives 11.7 sigma with the sign seen in data. The MC can therefore be reweighted to
any beam polarization.

### Gap word

The 4 bytes before the PHVXOV banks are 0 in every record, one per record, and also close every
TOC 3.0 record. They are a reserved word, not padding (plausible).

### PHVXOV: VXD3 hits per track (data and MC)

Header, 16 B:

| Off | Type | Field | Label | Meaning |
|---|---|---|---|---|
| +0 | i4 | `id` | plausible | position of the bank in the record |
| +4 | i4 | `n_hits` | confirmed | number of hits, equal to the linked track's `nhitv` |
| +8 | i4 | `link` | confirmed | PHCHRG id of the track, 0 for a VXD-only candidate |
| +12 | i4 | `n_hits_list` | confirmed | copy of the hit count; the data cannot tell which copy is the length word |

Hit, 80 B:

| Off | Type | Field | Label | Meaning |
|---|---|---|---|---|
| +0 | i2 | `ccd` | confirmed | CCD 1 to 96 (layer 1: 1 to 24, layer 2: 25 to 56, layer 3: 57 to 96); odd is the z < 0 half |
| +2 | i2 | `mc_particle` | confirmed | MCPART id of the particle that made the hit, -9999 in data and for hits no generated particle made |
| +4 | i2 | `n_pixels` | confirmed | cluster size in pixels |
| +6 | i2 | `pulse_height` | confirmed | summed ADC counts |
| +8..+16 | 3 x f4 | `x`, `y`, `z` | confirmed | global position (cm) |
| +20, +24 | f4 | `u`, `v` | confirmed | local coordinates across and along the CCD (cm) |
| +28 | f4 | `w` | plausible | CCD surface height at (u, v) |
| +32..+52 | 6 x f4 | covariance | xx, yy, zz confirmed; xy, xz, yz unknown (0) | xx = (2 sigma_u)^2 sin^2(phi), yy = (2 sigma_u)^2 cos^2(phi), zz = (2 sigma_v)^2 |
| +56, +60 | f4 | `sigma_u`, `sigma_v` | confirmed | cluster position errors (cm) |
| +64 | bits32 | `word_64` | unknown | always 0 |
| +68..+76 | 3 x f4 | `u_true`, `v_true`, `w_true` | u, v confirmed; w plausible | MC true local position, 0 in data |

Linked hits sit on the track's helix (median z residual 3 um against 2.8 cm for shuffled links).
The stored covariance is four times the squared error, and the one-pixel error cap (3.4 um) is
smaller than the measured residual (5.0 um), so pulls built from these errors are too small.

### PHEVCL: event class (data and MC)

| Off | Type | Field | Label | Meaning |
|---|---|---|---|---|
| +0..+31 | 8 x u4 | zero | unknown | always 0, not in the template |
| +32 | i4 | `word_32` | plausible | 0 when the event has tracks, leftover storage otherwise |
| +36 | i4 | `word_36` | plausible | 12 for 1 to 63 tracks, 0 for 64 or more, leftover storage without tracks; purpose unknown |
| +40 | bits32 | `evtclass` | confirmed | template EVTCLASS bits |
| +44..+55 | 3 x u4 | zero | unknown | the template THRUST slot, never filled |
| +56 | bits16 | `vxdstat` | plausible | MC only: VXD status of the overlaid event, tied to dead sectors |
| +58 | bits16 | `cdcstat` | confirmed | MC only: bits 0 to 9 mark CDC superlayers that were off, bit 15 VETO |
| +60, +64 | u2 | zero | unknown | template KALSTAT and WICSTAT slots, never filled |
| +62 | bits16 | `crdstat` | confirmed | CRID status; bit 0 BRLOFF is physics-checked, the other bit names come from the template |
| +66, +68, +70 | u2 | words | unknown | integer leftovers in data; +70 is the extra word of memo note 12 |

- Data uses `evtclass` bits 6, 8, 14, 15, 17, 18, 19, 21, 23, 24, 25, 27, 28, 29. The hadronic
  filter bits (14, 15, 27) follow a hadronic selection with r ~ 0.93. Bits 8 (EE), 24 and 28
  (mu pairs, checked against PHWIC) have their own physics checks. Bits 17, 19 and 21 follow
  trigger bits 3, 25 and 4. Bit 6 measures energy concentration, not endcap taus. The names of
  bits 17, 19, 25 and 29 rest on the template.
- `vxdstat` is plausible rather than confirmed: the holdout has none of its main values, so its
  dead-sector mapping has no out-of-sample check.

**The MC overlays real background.** Each MC record is a simulated Z decay merged with the raw data
of a 1996 random-trigger event and reconstructed together, and it carries that event's (run,
event) label and status words. The SLD MC farm pages document it
(https://slacvx.slac.stanford.edu/sldmcwww/mc/farm.html and
https://slacvx.slac.stanford.edu/sldmcm/background.dbase). In a file, each label appears 4 or 5
times, 100 records apart. Records with the same label share a median of 13 bit-identical PHKLUS
clusters, and 77% of the data event's clusters reappear in them. This explains bit 18 (random
trigger) in every MC record and the MC-only status words. MC (run, event) is therefore not an
event identifier, and a split of the MC into training and test sets by record can put identical
background clusters in both.

### PHKCHRG: track to cluster (data and MC)

| Off | Type | Field | Label | Meaning |
|---|---|---|---|---|
| P1 +0 | u2 | `phchrg_id` | confirmed | PHCHRG id of the track |
| P1 +2 | u2 | `phkchrg_id` | confirmed | relation id (stored 1, n, ..., 2), the join key |
| P1 +4 | f4 | `match_probability` | confirmed | 2-dof chi2 probability of the match, floor 0.01 |
| P1 +8 | f4 | `polar_pull` | confirmed | (cos theta_EM1 - cos theta_track) / `wcth2` |
| P1 +12 | f4 | `azimuthal_pull` | confirmed | (phi_EM1 - phi_track) / `whphi2`, track swum to r = 198 cm or \|z\| = 232 cm |
| P2 +0 | u2 | `phklus_id` | confirmed | PHKLUS id of the cluster |
| P2 +2 | u2 | `phkchrg_id` | confirmed | relation id |

The pulls are measured against the cluster's first-layer (EM1) sub-cluster. With the EM1 widths
plus 10 mrad in quadrature, the chi2 formula reproduces `match_probability` to 0.001 for about 62%
of relations. Each cluster's PHPOINT track is exactly its relation with the largest probability.

### PHWMC: WIC hits to MC particles (MC only)

| Off | Type | Field | Label | Meaning |
|---|---|---|---|---|
| H +0 | i4 | `phwmc_id` | plausible | bank id, 1..n |
| H +4 | i4 | `n_pairs_word1` | plausible | equal to `n_pairs` in all 71,004 headers |
| H +8 | i4 | `phwic_id` | confirmed | PHWIC bank whose hits are attributed; always equal to `phwmc_id` |
| H +12 | i4 | `total_hits` | confirmed | sum of the pair hit counts, shower hits included |
| H +16 | i4 | `n_pairs` | plausible | number of pairs (1 to 8) |
| P +0 | u2 | `contribution_code` | confirmed | 0 own hits, 1 hits of its interaction products, 11 no MC particle |
| P +2 | u2 | `n_hits` | confirmed | hits attributed to this contribution |
| P +4 | i4 | `mcpart_id` | confirmed | MCPART id, 0 for code 11 |

## Holdout failures

The thresholds are unchanged. These checks fail on the holdout because it lacks the content or the
statistics, not because the reading changes. `bank_lab.verify` could report them as "too few
entries" instead of a failure.

| Block | Expectation | Holdout | Reason |
|---|---|---|---|
| PHBM | `dpos_ratio_vs_event_track_geometry` | r = 0.096, needs 0.1 (n = 1,716) | too few events; the block-refit ratio test gives 0.752 on the full holdout files |
| PHBM | `data_left_right_asymmetry` | 4.1 sigma, needs 5 sigma | A_LR = 0.153 +- 0.009 on the full holdout files |
| PHEVCL | 8 `vxdstat` checks | fail | the holdout has none of the main values; `vxdstat` is plausible |
| PHEVCL | `crdstat_bit{2,4,13}_mc_copies_data_run` | n = 0 | the holdout data runs are not among the overlaid runs |
| PHEVCL | `crdstat_bit12_many_clusters` | r = 0.264, needs 0.35 | bit 12 keeps its template name only |
| PHEVCL | `mc_cdc_veto_does_not_follow_label` | 0 | the meaning of `cdcstat` bit 15 is open |
| PHEVCL | `word_70_zero_in_first_job_file` | 0 | `word_70` stays unknown |
| PHKCHRG | `one_tower_azimuthal_weight` | 23 relations, needs 50 | the content holds: 91% sit at the predicted value |
| PHWMC | `hadron_hits_rise_with_momentum` | r = 0.327 against a null of 0.095 (n = 207) | single-shuffle null at small n |

## Open questions

Ranked by value. The compressor sources (PHMKBM, PHLKBM, PHCVBM) would settle the ones marked *.

1. Which MCPARTs and PHKMC1 banks the mini-DST dropped, and why.* The kept set includes every
   ancestor of each kept particle, but the rule that picks the dropped ones is unknown. Most
   clusters without a truth link are overlay, not showers of dropped particles: a cluster made
   only of overlay reappears bit for bit in the other records that carry the same label. Over two
   full MC files (60,265 records, 3.28 M clusters):

   | Cluster energy | Unlinked clusters that are identical copies | Linked clusters that are identical copies |
   |---|---|---|
   | < 0.02 GeV | 93% | 1.5% |
   | 0.05 to 0.2 GeV | 67% | 0.1% |
   | 0.2 to 1 GeV | 73% | 0.0% |
   | > 1 GeV | 73% | 0.0% |

   74% of the unlinked energy is pure overlay. An overlay cluster that also picked up simulated
   energy does not match, so these fractions are lower bounds. The remaining unlinked clusters
   above 0.05 GeV are either overlay mixed with simulated energy or showers of dropped particles.
2. The PHKCHRG error model for the 38% of relations the chi2 formula misses.* Adding the track's
   helix covariance, propagated to the calorimeter, makes the formula worse (from 62% to 38%). The
   misses still concentrate on tracks with a large extrapolation error (see `PHKCHRG_PHWMC.md`,
   open question 2).
3. What the PHEVCL leftover words (+32, +36, +66, +68, +70) and `cdcstat` bits 10 to 15 hold.*
   Bits 10 to 14 are set in 39 MC records, 8 labels with 4 or 5 records each, and every record of a
   label has the same value. They therefore describe the overlaid 1996 event, all of them busy
   events (228 to 331 clusters against an MC median of 52). Bit 15 (VETO) does not follow the
   label, so the MC sets it per record.
4. Which PHWMC header word is the pair count (+4 or +16) and which is the PHWIC pointer (+0 or
   +8).*
5. The origin of the PHVXOV error scale (the factor 2 and the 2^(-3/4) cap) and how inclination
   affects sigma_v.
