# PHKCHRG and PHWMC

Specs: `specs/PHKCHRG_PASS1.yaml`, `specs/PHKCHRG_PASS2.yaml`, `specs/PHWMC_HEADER.yaml`,
`specs/PHWMC_PAIR.yaml`. Documentation sources: `notes/PHKCHRG_PHWMC_sources.md`.

## Layout from the data alone

The layout was first inferred from the data alone: the working sample (19,500 data and 12,000
MC records), the `bank_lab.profile` output of each block per kind, and the decoded PHCHRG, PHKLUS
and MCPART context. No template, memo, archived document or early hex dump was read. All four specs
cover every byte and pass every expectation.

### PHKCHRG: track to LAC-cluster relation

A record has `n_phkchrg` relations (at most `n_phchrg`, 54% of the tracks on average): `n` pass-1
entries of 16 bytes followed by `n` pass-2 words of 4 bytes.

| block | bytes | field | type | label | reading |
|---|---|---|---|---|---|
| pass-1 | 0-1 | `phchrg_id` | u2 | confirmed | matched PHCHRG track |
| pass-1 | 2-3 | `phkchrg_id` | u2 | confirmed | relation id, join key to pass-2 |
| pass-1 | 4-7 | `match_probability` | f4 | confirmed | match quality in [0.01, 1] |
| pass-1 | 8-11 | `polar_pull` | f4 | confirmed | normalised cos theta (theta) residual |
| pass-1 | 12-15 | `azimuthal_pull` | f4 | confirmed | normalised phi residual, unwrapped |
| pass-2 | 0-1 | `phklus_id` | u2 | confirmed | matched PHKLUS cluster |
| pass-2 | 2-3 | `phkchrg_id` | u2 | confirmed | relation id, join key to pass-1 |

**Key rules.** In both passes the high half is a permutation of 1..n in every record. Pass-1 is
stored in the order 1, n, n-1, ..., 2 (100%). Pass-2 always starts with id 1, and its remaining
order follows no simple rule. The two passes agree position by position in only 52% of the
entries, so they must be joined by the id. The ids are numbered in ascending order of the linked
PHKLUS id (100%). A track appears at most once per record, while 16% of the matched clusters
carry two or more tracks (35% of the relations). The low half of pass-1 is always in
1..`n_phchrg` (PHCHRG ids are 1..n), and the low half of pass-2 is always one of the record's
non-contiguous PHKLUS ids (values up to 854).

**Physics check of the keys.** After joining by id, the track cos theta (from tan lambda) and
the cluster cos theta correlate at r = 0.996 (shuffled null -0.003, data alone 0.995), and the
cos phi of the track at the point of closest approach and of the cluster at r = 0.964. On the 26% of
entries where the positional join picks a different cluster, the id join gives r = 0.996 and the
positional join r = 0.26 (`positional_join_fails`).

**Floats against a recomputed residual.** The spec extrapolates the PHCHRG helix from the origin
with kappa = -q * 0.0029979 * 0.6 T * hlxpar[1] (hlxpar[1] is |1/pt|, always positive, and
positive tracks bend towards smaller phi: the slope of (phi_cluster - phi0) against q/pt is -0.184
rad GeV, i.e. B * r = 1.23 T m) to the cylinder r = 200 cm (|z| <= 250 cm) or the planes
|z| = 250 cm, and compares with the joined cluster (cos theta, phi).

- `polar_pull` (offset 8) correlates with the cos theta residual (cluster - track) at r = 0.58,
  0.64 after dividing by the PHKLUS width column `wcth`, and not with the phi residual
  (|r| < 0.05). Positive means the cluster lies at larger cos theta than the track. The data
  cannot tell cos theta from theta (r = 0.58 against -0.59). IQR-based sigma 1.20, |value| <= 5.4,
  so it is a pull, not an angle.
- `azimuthal_pull` (offset 12) correlates with the phi residual (cluster - track) at r = 0.53, 0.61
  after dividing by the width column `wphi`, 0.575 in MC alone, and not with the cos theta
  residual. IQR-based sigma 1.21. In 0.44% of the entries |value| is 50 to 663, and all of them
  have the cluster within 0.5 rad of phi = 0 (100%). Those entries are residuals that were not
  wrapped into (-pi, pi]: 663 = 2 pi / 0.0095, and 0.0095 is the smallest cluster width in the
  sample. Readers should treat |value| > 50 as a 2 pi jump.
- `match_probability` (offset 4) lies in [0.0100016, 0.999996], with a hard floor at 0.01, so
  relations below 0.01 are not written. It is spread over the interval like a p-value (deciles
  0.05, 0.15, ..., 0.92). It correlates with exp(-chi2/2) of the recomputed residuals divided by
  the cluster widths at r = 0.60 (null 0.001), and with exp(-(polar_pull^2 + azimuthal_pull^2)/2)
  at r = 0.93. It is not equal to that expression: it exceeds it in 98.5% of the entries and
  stays near 0.03 to 0.08 for pulls above 3, so the probability uses more information or
  different errors than the two stored pulls.

Pull normalisation: a log-linear fit of the residual-to-pull ratio gives exponents 1.09 in
`wphi` and 0.82 in `wcth`, against 0.07 and 0.18 in 1/pt. The pulls are therefore normalised
mainly by the cluster width, and the exact formula is not reproduced. The median `azimuthal_pull` drifts with curvature (+0.62 at q/pt = -3, -0.62 at
q/pt = +3 GeV^-1), so the reconstruction extrapolated to a different depth than the effective
cluster depth found here. The spread of the residual implied by `azimuthal_pull * wphi` is
smallest at r = 200 cm with B = 0.6 T. Only the product B * r is measured.

The reader names offsets 4, 8 and 12 `match_distance`, `delta_phi` and `delta_theta`. The data
disagree on all three: offset 4 is 1 for a perfect match and falls with the
residual, so it is not a distance. Offset 8 is the polar pull and offset 12 the azimuthal pull,
the reverse of those names, and neither is an angle.

### PHWMC: MC truth of the muon-system clusters (MC only)

3,217 banks in 2,421 of the 12,000 MC records (no data record has any). Header of 20 bytes,
then `n_pairs` pairs of 8 bytes. 20 * `n_phwmc` + 8 * sum(`n_pairs`) equals the section length in
every MC record.

| block | bytes | field | type | label | reading |
|---|---|---|---|---|---|
| header | 0-3 | `phwmc_id` | i4 | plausible | entry + 1 (100%) |
| header | 4-7 | `n_pairs_word1` | i4 | plausible | equals `n_pairs` in 3,217 of 3,217 headers |
| header | 8-11 | `cluster_id` | i4 | plausible | equals `phwmc_id` (100%), probably the PHWIC id |
| header | 12-15 | `total_hits` | i4 | confirmed | sum of the pair hit counts (100%) |
| header | 16-19 | `n_pairs` | i4 | plausible | number of pairs, used for slicing |
| pair | 0-1 | `contribution_code` | u2 | plausible | 0 muon-like, 1 hadron, 11 no particle |
| pair | 2-3 | `n_hits` | u2 | confirmed | hits from this contribution |
| pair | 4-7 | `mcpart_id` | i4 | confirmed | MCPART id, 0 for code 11 |

**Half order.** The u16 at pair bytes 2-3 sums to `total_hits` in 100% of the headers, and the
u16 at bytes 0-1 in 0.5%. The count is therefore the high half of the first little-endian word,
and the low half holds the code.

**word1 against n_pairs.** No header of the working sample has word1 != `n_pairs`, including
the 1,040 headers with several pairs and every header with a code-11 pair. Both readings slice the
section identically, so the working sample cannot separate them. Likewise word2 always equals the
bank id.

**MCPART link.** The MCPART codes of this context use the scheme in which 501-505 are the quarks
(charges +2/3, -1/3, -1/3, +2/3, -1/3; masses 0.01, 0.01, 0.2, 1.35, 5.0 GeV), and the codes +-9
carry charge -/+1, i.e. mu-/mu+. 80% of the code-0 links are +-9, against 1.9% of all MCPART
entries of the same records. Code-1 links are never +-9: they are pi+-, K+-, p, n, K0 and Lambda.
(code == 0) correlates with the linked particle being a muon at r = 0.72 (null -0.016). 95% of
the MC muons with p > 3 GeV in records with PHWMC are linked, and records without PHWMC have 0.03
such muons per record against 0.42 in records with it. Non-zero ids never exceed the record's
largest MCPART id (99.96%), and 86% are in the mini-DST MCPART list. The others point at
particles the mini-DST did not keep, since MCPART ids are not contiguous. 65% of the linked ids
are PHCHRG `imc` ids, against 8.7% for a random MCPART id.

**Hit counts.** Muon contributions have more hits (median 11 to 12 for p > 2 GeV, 6 below
2 GeV) and correlate with `n_hits` at r = 0.58. Hadron hit counts rise with momentum (r = 0.34,
null 0.05). Headers with a linked muon have a median `total_hits` of 11 against 5 (r = 0.47). Code
11 occurs at most once per header, carries 1 to 16 hits (median 2) and always has
`mcpart_id` = 0.

### Open questions

1. Which header word is the pair count, offset 4 or offset 16: they never differ in the working
   sample. A scan of all MC records for word1 != `n_pairs` would settle it.
2. Is header word2 the PHWIC id? PHWIC is not in the sample context. It always equals the bank
   id, which a 1:1 PHWMC-PHWIC mapping predicts.
3. The exact definition of `match_probability` and of the pull errors (mainly the cluster width),
   and the extrapolation depth the reconstruction used.
4. MCPART context: e^2 - p^2 gives 0.938 GeV for codes +-9 and 0.494 GeV for +-7, while codes 17,
   18, 41 and 42 come out massless, so either the decoded MCPART energy or its code column is
   misaligned. The PHWMC muon identification above uses only codes and charges, not that mass.
5. The PHKLUS context columns `wcth` and `wphi` are positive widths (median 0.02 and 0.03), not
   energy-weighted centroids.

## Cross-bank checks with the reader

Inputs: the sources note (`notes/PHKCHRG_PHWMC_sources.md`), the notes and specs above, the
working sample, and the reader's PHWIC, PHPOINT, MCPNT, PHCHRG and MCPART banks read from the
non-holdout raw files (never the holdout files). Two reader scans: the PHWMC scan (every MC record
with PHWMC in the 8 MC files) and the PHKCHRG cross-check (the first 1,500 records of each MC file
and the first 600 of every third data file).

### Expected results before the verify runs

- PHKCHRG_PASS2, new `natural_order_of_cluster_key`: pass-2 is grouped by PHKLUS id, the first
  group is the one holding PHKCHRG id 1 and the other groups follow in descending creation order;
  inside a group the lowest PHKCHRG id comes first and the rest follow in descending order.
  The working sample shows grouping in 100% and the group order in 99.97% of the records with 3 or
  more relations, so the exact rule should pass at >= 0.999.
- PHKCHRG_PASS1, new `track_truth_in_cluster_truth` (MC): the MCPART id of the track (`imc`) is one of
  the PHKMC1 contributors of the cluster joined by PHKCHRG id in about 86% of the MC relations,
  against about 3% for the cluster of another relation of the same record. The expectation tests
  rate > 10 x null and should pass.
- PHWMC_PAIR, new `code_1_particles_interacted` and `muons_never_code_1`: every code-1 particle found
  in MCPART has ORIGIN bits 5 and 6 set, and no muon (|code| 9) has code 1, in the full scan. Both
  should pass at 100% on the working sample.
- PHWMC_HEADER: the renamed `phwic_id` keeps its `equals phwmc_id` test, and every earlier
  expectation should still pass.

### Results

All four specs cover every byte and pass every expectation on the working sample, the four new
ones included. The expected outcomes above all held.

| block | bytes | field | type | label | new evidence |
|---|---|---|---|---|---|
| PHKCHRG pass-1 | 0-1 | `phchrg_id` | u2 | confirmed | MC truth check added |
| PHKCHRG pass-1 | 2-3 | `phkchrg_id` | u2 | confirmed | natural-order rule explained |
| PHKCHRG pass-1 | 4-7 | `match_probability` | f4 | confirmed | PHPOINT selection rule found |
| PHKCHRG pass-1 | 8-11 | `polar_pull` | f4 | confirmed | none |
| PHKCHRG pass-1 | 12-15 | `azimuthal_pull` | f4 | confirmed | none |
| PHKCHRG pass-2 | 0-1 | `phklus_id` | u2 | confirmed | PHPOINT and MC truth checks |
| PHKCHRG pass-2 | 2-3 | `phkchrg_id` | u2 | confirmed | exact storage-order rule |
| PHWMC header | 0-3 | `phwmc_id` | i4 | plausible | n_phwmc = n_phwic everywhere |
| PHWMC header | 4-7 | `n_pairs_word1` | i4 | plausible | full non-holdout MC scan |
| PHWMC header | 8-11 | `phwic_id` (was `cluster_id`) | i4 | confirmed (was plausible) | PHWIC direction check |
| PHWMC header | 12-15 | `total_hits` | i4 | confirmed | PHWIC hit-count bound |
| PHWMC header | 16-19 | `n_pairs` | i4 | plausible | none |
| PHWMC pair | 0-1 | `contribution_code` | u2 | plausible | meaning refined |
| PHWMC pair | 2-3 | `n_hits` | u2 | confirmed | none |
| PHWMC pair | 4-7 | `mcpart_id` | i4 | confirmed | PHWIC direction, decay charges |

**PHKCHRG storage order is the two-key rule of the memo.** Pass-2 is grouped by PHKLUS id in every
record. The group of the first relation comes first and the other groups follow newest first, and
the same order holds inside each group: the lowest PHKCHRG id, then the others in descending order.
Since PHKCHRG ids are assigned in ascending PHKLUS order, "newest first" reads as descending PHKLUS
id. The rule reproduces the stored order of all 311,499 pass-2 entries
(`natural_order_of_cluster_key`). Pass-1 follows the same rule for the PHCHRG key with one relation
per track, which is the 1, n, n-1, ..., 2 order found from the data alone. The pass-1 key is therefore the
first key (PHCHRG) and the pass-2 key the second (PHKLUS). That is the decoder's order, while the
`PHKCHRG.hpp` brief and the 1994 mini-DST memo name PHKLUS first. In both passes the key sits in
bytes 0-1 and the own id in bytes 2-3, as in the verified MCPNT layout, while the 1995 memo's prose
names the own id first.

**PHPOINT takes the most probable relation.** The reader's PHPOINT bank (not in the sample context)
was joined to the raw PHKCHRG bytes of 19,304 records (7,515 data, 11,789 MC; PHKCHRG cross-check).
Every relation's track has a PHPOINT. That PHPOINT's cluster is either the relation's cluster or
none, never another cluster. A relation is the PHPOINT (track, cluster) pair exactly when its
`match_probability` is the largest among the relations of its cluster: 228,286 of 228,286
relations, no ties, data and MC alike. In the 28,535 shared clusters a random choice would agree in
41% and the smallest pull sum in 97%. Overall 78% (data) and 79% (MC) of the relations are PHPOINT
pairs, against 1.5% for the track paired with a random cluster. This settles the direction of offset
4 (larger is better) and shows that the reconstruction used it to assign clusters.

**MC truth of the keys.** The track's MCPART (`imc`) is one of the PHKMC1 contributors of the cluster
joined by PHKCHRG id in 85.5% of the 148,767 working-sample MC relations, against 3.2% for another
cluster of the record (`track_truth_in_cluster_truth`, PHKMC1 read from the raw tail with the
PHKMC1 spec layout). The reader's MCPNT gives the same set: the KAL REASON bit (bit 8) links the
track's MCPART to the cluster's PHPOINT for exactly the same relations (100% agreement, 86% against
3% null). With any REASON bit the rate is 95%.

**Offset 4 is not a function of the two pulls.** It is not the chi-squared probability of
`polar_pull^2 + azimuthal_pull^2` for 1 to 6 degrees of freedom, not the product or minimum of
two-sided normal p-values, and the Spearman correlation with the pull sum is 0.935, not 1. The
excess -2 ln P - (pull sum) rises with the cluster energy (Spearman 0.50) and the cluster widths
(0.48, 0.43), so the probability uses more of the cluster than the two angles. It is not a share of
the cluster: the values of one cluster's relations sum to 1 in 0.2% of the shared clusters. It is
not E/p (Spearman -0.12). The azimuthal pull correlates with q/pt at r = -0.13 and the polar pull at
0.00, so both are residuals of a curved extrapolation (hypothesis K6 of the sources note rejected).
The exact formula stays open.

**LAC front face.** The PHKMC1 entry points (862,874 in the MC records of the PHKCHRG cross-check)
cluster at r = 177.7 to 179.5 cm and r = 192.7 to 193.0 cm in the barrel and at |z| = 219 cm and
228 cm in the endcaps. The assumed starting values (180 cm, 228 cm) name one surface of each pair.
The effective depth that best describes the stored azimuthal pull (B r = 1.2 T m, r = 200 cm at
0.6 T) lies a few cm behind the second barrel surface.

**PHWMC is one bank per PHWIC bank.** The census gives n_phwmc = n_phwic in all 231,030 MC records of
the 8 non-holdout MC files. The PHWMC scan read every MC record with PHWMC banks in those files
(47,082 records, 63,052 headers, 86,043 pairs), sequentially with the reader, joining the raw PHWMC
bytes to the reader's PHWIC, PHPOINT, MCPNT, PHCHRG and MCPART. The PHWIC field names below are the
reader's (from the upstream Java reader) and are not validated here.
- The PHWIC bank named by header word2 (always the own id) points along the bank's largest MC
  contribution: median cos(angle) between PHWIC (t1, t2, t3) and the MCPART momentum 0.993,
  shuffled null -0.0004, r = 0.973, 0.981, 0.994 for the x, y, z components (null < 0.005). This is
  the physics check that raises word2 to confirmed as `phwic_id`. It also confirms the PHWMC
  pointer `mcpart_id`. Since word2 always equals the own id, the data cannot tell a pointer from a
  copy.
- Exactly one PHPOINT points to each PHWIC. Its PHCHRG track has the sign of PHWIC `qpinit` in 100%
  of the headers (r = 0.94 between `qpinit` and q/pt). Its `imc` is the largest contribution in 50%
  and that particle's parent in another 15% (decays in flight, 96% muons), against 1.5% for another
  track of the record.
- `total_hits` equals the sum of the bytes-2-3 halves in all 63,052 headers (bytes 0-1: 0.8%). It is
  never below PHWIC `nhitpat` and equals it in 83% (r = 0.955, null 0.005), with an excess of 1 to 25
  hits otherwise. It equals PHWIC `nhit` in 32% and is not the popcount of `hitsused`, so the W7
  identity of the sources note holds only as a bound.
- word1 equals `n_pairs` in all 63,052 headers, including the 19,718 with several pairs. It is not
  the number of distinct MCPART ids of the pairs (88%; `word1_is_not_distinct_particle_count` on the
  working sample), of distinct non-zero ids (60%) or PHWIC `npat` (62%, about chance for two counts
  that are mostly 1). Hypotheses W4(b) and W4(c) of the sources note are rejected. Only the holdout
  file is unscanned, so the non-holdout data cannot decide which of the two words the format reads
  as the pair count. Both stay plausible.

**Contribution code is a property of the hits.** The same MCPART has a code-0 and a code-1 pair in
the same bank in 7,323 of the particle-bank combinations (12%), so the code does not classify the
particle. No muon contribution has code 1 (0 of 34,053). Every code-1 particle found in MCPART has
ORIGIN bits 5 and 6 set, which the dated MCPART template (v0.52) names INTERACT and INTSHDEP. 87% of
the code-0 muons have bit 3 (NOINTER) and 86% of the code-0 hadrons bits 5 and 6. The reading is 0 =
hits of the particle's own track, 1 = hits from its hadronic interaction products, 11 = hits with no
MC particle. Only the templates name the ORIGIN bits, so the label stays plausible. Pairs are in
ascending code order in 97% of the banks and in descending hit count within a code in 99%.

**The linked +-9 particles are muons.** For the 1,721 working-sample links to codes +-9, the parent is
found in MCPART every time: pi (441), K (260), 11 (tau) and the codes 20-22, 101-103 and 241, which
in the JETSET 6.3 numbering the context seems to follow are heavy-flavour hadrons (not checked further). Where the parent is a pi or K, the muon's code has the opposite sign in 701 of 701, which
is charge conservation in pi/K -> mu nu with 9 = mu-, 17 = pi+, 18 = K+
(`linked_muons_from_pi_k_conserve_charge`). The MCPART `e` column remains inconsistent
(E^2 - p^2 = 0.938 GeV for +-9), so the energy column, not the code, is the misaligned one.

### Disagreements with the sources note and the reader

- Reader names `match_distance`, `delta_phi`, `delta_theta` (offsets 4, 8, 12): the data give a match
  probability, the polar pull and the azimuthal pull. The two angle names are swapped and neither
  value is an angle.
- PHWMC pair half order: the f77d82b commit message puts the count at bytes 0-1. The code puts it at
  bytes 2-3, and the full-scan identity agrees with the code. The reader's pair `id` is a code in
  {0, 1, 11}, not an id.
- MCPNT REASON: the template's WIC bit (bit 4) is never set. The REASON values in the scan are only
  1, 256 and 257 (the template's CDC and KAL bits), so the W9 MCPNT-WIC test of the sources note
  cannot run and the WIC truth exists only in PHWMC.
- Key order: the mini-DST memo and the `PHKCHRG.hpp` brief name PHKLUS first. The data put PHCHRG
  in pass-1 (first key).

### Open questions after the cross-bank checks

1. Which of header offsets 4 and 16 the format uses as the pair count: equal in all non-holdout MC.
2. Whether header word2 is a pointer to PHWIC or a copy of the own id: equal everywhere.
3. The formula of `match_probability`. It depends on more than the two stored pulls, and the extra
   term grows with the cluster energy and width.
4. The pull normalisation (mainly the cluster widths) and the exact extrapolation depth.
5. What the 1 to 25 hits by which `total_hits` exceeds PHWIC `nhitpat` in 17% of the banks are.
6. The exact meaning of contribution codes 0 and 1. A hit-level WIC truth record would be needed.
7. The MCPART `e` column (context, not this group) and the unused MCPNT WIC bit.

## Error model and termination points

Inputs: the sources note, the notes and specs above, the working sample, the tables of the two
reader scans, and a new scan of the reader's MCPART termination point `XT` for every pair of every
non-holdout MC record with PHWMC (47,082 records, 86,043 pairs, 693,405 unlinked charged MCPART
with p > 1 GeV as the null). The holdout was not read.

### Expected results before the verify runs

- PHKCHRG_PASS1, new `match_probability_vs_width_floor_model` (correlation, min r 0.95): the stored
  probability against exp(-chi2/2) with chi2 = polar_pull^2 wcth^2 / (wcth^2 + 0.0099^2) +
  azimuthal_pull^2 wphi^2 / (wphi^2 + 0.0101^2), the widths of the PHKLUS cluster joined by id. The
  two constants come from a two-parameter fit. Expected r = 0.959, null near 0.
- PHKCHRG_PASS1, new `floor_model_beats_pulls_only`: r(model) exceeds r(exp(-(pulls^2)/2)) = 0.930
  by more than 0.02, and the model with the cluster widths shuffled across entries falls below 0.930
  (expected 0.916). Should pass.
- PHKCHRG_PASS1, new `probability_not_below_pull_gaussian` (min_pass 0.98): P >= exp(-(pulls^2)/2) in
  98.5% of the entries.
- PHWMC_PAIR, new `one_pair_per_particle_and_code`: (code, mcpart_id) is unique within a bank in all
  86,043 scanned pairs, so it should pass at 100% on the working sample.
- Every earlier expectation should still pass. The only label change planned is
  `contribution_code` from plausible to confirmed, on the termination-depth check below.

### Results

All four specs cover every byte and pass all 68 expectations on the working sample (24 PASS1, 11
PASS2, 12 HEADER, 21 PAIR). The expected outcomes above all held:
r = 0.959 for the floor model (null 0.001), 0.985 for the bound, and 100% for the pair uniqueness.

| block | bytes | field | type | label | new evidence |
|---|---|---|---|---|---|
| PHKCHRG pass-1 | 4-7 | `match_probability` | f4 | confirmed | error model of the probability |
| PHWMC header | 12-15 | `total_hits` | i4 | confirmed | excess over PHWIC `nhitpat` explained |
| PHWMC pair | 0-1 | `contribution_code` | u2 | confirmed (was plausible) | termination-depth check |
| PHWMC pair | 4-7 | `mcpart_id` | i4 | confirmed | id-set check against PHCHRG and PHKLUS |

The other eleven fields keep their names, meanings and labels.

**The probability uses the stored residuals with larger errors.** P tends to 1 when both pulls tend to
0 (median -2 ln P = 0.004 when both are below 0.1), and P >= exp(-(polar_pull^2 + azimuthal_pull^2)/2)
in 98.5% of the entries. For entries with one pull near zero, -2 ln P divided by the other squared
pull is a weight between 0.2 and 1, and it rises with the cluster width (azimuthal median 0.58 for
the narrowest eighth of `wphi`, 0.98 for the widest). Solving w^2 / (w^2 + s^2) for s gives an
added error near 0.011 that does not depend on momentum, cluster energy, width or kind. A fit of
-2 ln P = polar_pull^2 wcth^2 / (wcth^2 + sc^2) + azimuthal_pull^2 wphi^2 / (wphi^2 + sp^2) gives
sc = 0.0099 and sp = 0.0101. The model raises the correlation with P from 0.930 to
0.959, in data (0.959) and MC (0.959) alike, and the median |P - model| falls from 0.048 to 0.014.
With the cluster widths shuffled across entries it gives 0.916. An extra 1/p term or an error
constant in theta instead of cos theta changes r by less than 0.004. The energy and
width dependence of the excess found above follows from this model, since wider (more energetic)
clusters have weights closer to 1. A separate population does not fit: 2.3% of the entries with a
pull sum above 2, almost all with unshared, low-energy clusters, have -2 ln P = 0.4717 times the pull
sum with a spread of 0.0005, so both errors there are scaled by the same factor 1.456. No PHKLUS
status bit or layer count selects it. The exact formula therefore stays open, but the
reading "a Gaussian match probability from the same two residuals, with the cluster width and a
constant error of about 10 mrad in quadrature" is now supported by an exact bound and a fit that
beats the shuffled-width null.

**Contribution code from where the particle ends.** The reader's MCPART decodes `XT(3)`, the
termination point, which is not in the sample context. Its values behave as a termination point:
code-0 muons end at the outer WIC (barrel r 450-500 cm in 93%), and unlinked charged hadrons
above 1 GeV end mostly in the LAC (barrel r 178-250 cm in 76%). For barrel hadrons with code-0 and
code-1 pairs in one bank, the code-0 hit count rises with the radius at which the particle ends and
the code-1 count falls:

| end radius (cm) | hadrons | mean code-0 hits | mean code-1 hits | code-0 share |
|---|---|---|---|---|
| 330-345 | 99 | 0.05 | 7.9 | 0.01 |
| 360-375 | 419 | 1.8 | 7.1 | 0.27 |
| 390-405 | 512 | 5.0 | 4.9 | 0.58 |
| 420-440 | 586 | 8.0 | 2.7 | 0.79 |
| 460-480 | 292 | 11.1 | 0.9 | 0.93 |

The correlation is r = 0.836 for code-0 hits (shuffled null 0.006) and r = -0.35 for code-1 hits
(null -0.01). Over all hadrons the code-0 share of the hits rises with the end depth in the barrel
(r = 0.72) and in the endcap (r = 0.73, with |z| as the depth; null 0.02). Code-1-only barrel
hadrons end at r 330-400 cm in 91%, at the inner WIC, against 13% for code-0-only hadrons. In the
endcap no hadron has code-0 hits unless it ends beyond |z| = 360 cm. Code 0 therefore counts the
hits the particle made itself before its termination point, and code 1 the hits its interaction
products made after it. This physics check does not use the template names of the ORIGIN bits, so
the label rises to confirmed. The same numbers place the barrel WIC between r of about 345 and
480 cm and the endcap WIC beyond |z| of about 360 cm.

**One pair per particle and code.** (code, `mcpart_id`) is unique in every bank: 86,043 of 86,043
scanned pairs and all 4,425 working-sample pairs (`one_pair_per_particle_and_code`). The bank sums
the hits per particle and code. Pairs of one particle are adjacent in 98.4% of the multi-pair banks,
and the code order is ascending in 90% of them (the 97% quoted above included single-pair banks). No
exact storage rule was found.

**The excess of `total_hits` over PHWIC `nhitpat` is shower hits.** The excess is positive in 51% of
the banks with code-1 hits and in 3.1% of the others. It correlates with the code-1 hit count at
r = 0.78 (null 0.00), and in 93.5% of the 10,608 banks with an excess it is at most the code-1 plus
code-11 hits. PHWMC counts every hit of the WIC cluster, while the chosen PHWIC pattern leaves out
part of a hadron shower.

**PHWMC ids are neither PHCHRG nor PHKLUS ids.** Of the non-zero pair ids, 86% are MCPART ids of the
record, 17% are PHKLUS ids and 0.3% lie in 1..`n_phchrg` (`ids_are_mcpart_not_phchrg_or_phklus`).
Together with the direction, charge-conservation and termination checks this fixes the pointer as
an MCPART id.

**MCPART numbering and the reader's energies (context, not this group).** The stored MCPART
energies of codes 11 and 57 give masses of 1.7770 and 1.1156 GeV, the tau and Lambda masses, which
fits the JETSET 6.3 numbering found above (7 = e-, 9 = mu-, 17 = pi+, 18 = K+, 41 = p,
42 = n). Every entry of codes 7 and 9 has sqrt(E^2 - p^2) = 0.4937 and 0.9383 GeV, and codes 17, 18,
41 and 42 have 0. These are the values of `massForPtype` in `src/banks/MCPART.cpp`, which the reader
uses when the E-omitted flag is set and which follows a different numbering (4 = mu, 7 = K+-,
9 = p). Open question 7 of the cross-bank checks is therefore a reader defect: the code column is
right, and the `e` column is wrong for every particle whose energy was omitted. It needs a fix in the
reader, outside this lab's files.

### Disagreements with the sources note and the reader

- Hypothesis K7(a) of the sources note reads offset 4 as a distance or chi2 that grows with the
  pulls. The value falls with them, and -2 ln of it is bounded by the pull sum in 98.5% of the
  entries.
- Hypothesis W8 of the sources note offered a layer index or a barrel/endcap flag for the pair low
  half. The termination depth shows a before/after-interaction code instead.
- The reader's `massForPtype` table does not match the MCPART numbering on disk (see above).

### Open questions after the error model

1. Which of header offsets 4 and 16 the format reads as the pair count. They are equal in every
   non-holdout MC header, and only the holdout file is unscanned.
2. Whether header word2 points to PHWIC or copies the own id. They are equal everywhere.
3. The exact formula of `match_probability`: the floor model explains most of it, but not the
   2.3% sub-population with the fixed ratio 0.4717, nor the remaining scatter of the stored pulls'
   normalisation.
4. The pull normalisation and the extrapolation depth (unchanged).
5. Code 11: hits without an MC particle, most likely noise or hits of untracked particles. No
   independent check exists without hit-level truth.

## First-layer sub-clusters and code 11

Inputs: the sources note, the notes and specs above, the working sample, the tables of the earlier
scans, and two new reader scans of non-holdout raw files (never the holdout files). The PHKCHRG scan
joins 305,014 PHKCHRG relations (the first 2,000 records of each of the 8 MC files and the first 800
of every third data file, of which 16 survive an output-name collision between parts of one run;
198,589 MC, 106,425 data) to every field the reader decodes for the two keyed
PHCHRG and PHKLUS banks, including the PHKLUS sub-clusters that the sample context leaves out.
The PHWIC scan reads the PHWIC banks and their PHPOINT tracks in 9 data files (49,199 records with at
least 7 tracks).

### Expected results before the verify runs

- PHKCHRG_PASS1, new `one_tower_azimuthal_weight`: the smallest `wphi` of the joined clusters equals one
  LAC tower in azimuth, 2 pi / 192 / sqrt(12) = 0.0094469, to 1e-5. For relations whose cluster has that
  width, a polar pull below 0.03 and an azimuthal pull above 0.7, -2 ln P / azimuthal_pull^2 equals
  W0^2 / (W0^2 + (0.010)^2) = 0.47158 within 0.002 in about 84% (working sample).
  The same fraction is below 10% for the values that 9 or 11 mrad would give, and about 25% for clusters
  with `wphi` between 0.02 and 0.04, which can still have a one-tower first layer. Should pass.
- PHKCHRG_PASS1, new `one_tower_pull_times_width_is_residual`: for those one-tower clusters in the barrel,
  azimuthal_pull * W0 agrees with the phi residual of the helix swum to r = 198 cm within 3 mrad in about
  50% of the relations, against about 16% for azimuthal_pull * `wphi` on the other clusters (reader
  scan). The test requires > 0.4 and more than twice the other rate.
- PHWMC_PAIR, new `code_11_hits_in_forward_wic`: the code-11 share of a bank's hits correlates with the
  |cos theta| of the bank's largest MC contribution at r = 0.33 (shuffled null -0.02),
  and banks pointing to |cos theta| 0.6-0.9 have 12 times the code-11 share of banks below 0.6 (the
  relation `forward_code_11_share_exceeds_barrel` tests more than 5 times).
- Every earlier expectation should still pass, with no label change. The meanings of the three PHKCHRG
  floats become more precise (see below).

### Results

All four specs cover every byte and pass all 72 expectations on the working sample (26 PASS1, 11 PASS2,
12 HEADER, 23 PAIR). The expected outcomes held. Of the one-tower
relations with a near-zero polar pull, 84% sit at the ratio 0.47158 (median 0.47161), none at the 9 or
11 mrad values and 25% of the wider clusters. Of the one-tower barrel relations, 48.7% agree with the
recomputed phi residual within 3 mrad against 16.1% for the others. The code-11 correlation is
r = 0.327 (null -0.018). The first run of the code-11 tests failed because an unsigned 16-bit hit count
wrapped -1 to 65535. Casting it to int64 fixed the expression, and the result did not change.

No label changes. Four meanings are more precise:

| block | bytes | field | label | refined meaning |
|---|---|---|---|---|
| PHKCHRG pass-1 | 4-7 | `match_probability` | confirmed | exact form: 2-dof chi2 probability, EM1 widths plus 10 mrad |
| PHKCHRG pass-1 | 8-11 | `polar_pull` | confirmed | against the EM1 sub-cluster, in theta |
| PHKCHRG pass-1 | 12-15 | `azimuthal_pull` | confirmed | against the EM1 sub-cluster, depth r = 198 cm / \|z\| = 232 cm |
| PHWMC pair | 0-1 | `contribution_code` | confirmed | code 11 lies in the forward WIC |

**The pulls are measured against the first LAC layer.** The reader decodes three positions per PHKLUS
cluster: the whole cluster (`cth`, `phi`, widths `wcth`, `wphi`) and two sub-clusters (`cth2`, `phi2`,
`wcth2`, `whphi2` and `cth3`, `phi3`, `wcth3`, `wphi3`). The sample context has only the first. A
sub-cluster has hits exactly when its `elayer` entry is non-zero: sub-cluster 2 goes with `elayer[2]` and
sub-cluster 3 with `elayer[3]` (correlation 1.000 each). `elayer[0]`, `[1]`, `[6]` and `[7]` are always zero,
and `[4]` and `[5]` are filled in 57% and 36% of the clusters. With the LAC layer order EM1, EM2, HAD1,
HAD2, sub-cluster 2 is the EM1 layer and sub-cluster 3 the EM2 layer. For the barrel relations
(|cos theta| < 0.65, helix swum to r = 200 cm at 0.6 T):

| centroid and width | Spearman, polar pull vs residual / width | Spearman, azimuthal | MAD(pull * width - residual), polar | azimuthal |
|---|---|---|---|---|
| whole cluster | 0.774 | 0.755 | 14.4 mrad | 18.6 mrad |
| sub-cluster 2 (EM1) | 0.963 | 0.935 | 0.88 mrad | 1.78 mrad |
| sub-cluster 3 (EM2) | 0.728 | 0.683 | 15.2 mrad | 22.1 mrad |

The shuffled null is 0.001 in every case. The polar residual is taken in theta, with the width
`wcth2` / sin theta. A depth scan gives the smallest azimuthal MAD at r = 198 cm (1.63 mrad,
rising to 7 mrad at 190 and 210 cm) and at |z| = 230-235 cm in the endcaps (2.2 mrad). Only B * r is
measured, 1.19 T m in the barrel. This lies behind the 192.7-193 cm PHKMC1 surface. The stored pulls
are therefore (EM1 centroid - swum track) / EM1 width in theta and phi.

**The probability is a 2-dof chi2 probability with a 10 mrad error term.** If one pull is near zero, the
weight -2 ln P / pull^2 of the other gives the error constant per entry. In azimuth, with `whphi2`, the
implied constant is 0.00998 to 0.0100 between the quartiles. In polar, with `wcth2` / sin theta of
the track, the median is 0.0100 in every 0.1 bin of |cos theta| up to 0.7. In cos theta instead, the
constant would fall from 0.0100 to 0.0078, as sin theta does. So

  P = exp(-chi2 / 2),  chi2 = dtheta^2 / (w_theta^2 + s^2) + dphi^2 / (w_phi^2 + s^2),  s = 10.0 mrad,

which is the chi2 probability for two degrees of freedom. In pull terms, -2 ln P = polar_pull^2
w_theta^2 / (w_theta^2 + s^2) + azimuthal_pull^2 w_phi^2 / (w_phi^2 + s^2). It reproduces P to 0.001 in 61%
(data) and 63% (MC) of the relations, with a median |dP| of 0.0004. With the whole-cluster widths the
figures are 13% and 0.013. The fixed-ratio population found earlier is the one-tower case. The
smallest `whphi2` and `wphi` are 0.0094469 = 2 pi / 192 / sqrt(12), the rms of one of the 192
azimuthal towers. A one-tower width gives the weight W0^2 / (W0^2 + s^2) = 0.47158, against the 0.4717
measured earlier. Of the spike relations, 93% have `whphi2` = W0 and 80% have a single EM1 hit, and
the formula reproduces 93% of them. The spike is that weight, seen where the azimuthal term dominates
or the polar width is also close to W0. The formula misses by more than 0.3% for about a third of the
relations, mostly by a few percent (median deviation -1.8% of -2 ln P). The misses are more frequent
in the endcaps (32% exact against 68% in the barrel), for shared clusters and for tracks without VXD
hits. The 1.1% of clusters with an empty EM1 sub-cluster use another width. The floor model with the
whole-cluster widths therefore approximated this formula. The sample context lacks the EM1 columns.
Clusters one tower wide in phi have whole-cluster `wphi` equal to the EM1 width, so the two new
in-context expectations test the formula on them.

**Code 11 lies in the forward WIC.** The PHWMC scan has the PHPOINT track of every PHWIC bank.
Code-11 hits are 18-28% of the hits for track |cos theta| 0.6-0.9 and 0.2-1.9% below 0.6. Across
banks the code-11 share correlates with |cos theta| at r = 0.36 (null -0.002). Code 11 is the only
contribution in 8,953 banks (14%). Their tracks are hadrons (pi 77%, K 15%, p 8%, mu 0.1%) whose
particles end in the LAC (barrel median r 194 cm, endcap median |z| 218 cm), and their code-11 hits fall
with the track momentum (2.7 per bank below 2 GeV, 0.3 above 10 GeV). The same banks in data cannot be
labelled, but the rates can be compared (PHWIC scan and census of the non-holdout files, records with
at least 7 tracks):

| track region | data PHWIC per record | MC, all banks | MC, banks with MC-particle hits | MC, code-11-only banks |
|---|---|---|---|---|
| \|cos theta\| < 0.6 | 0.099 | 0.107 | 0.107 | 0.0001 |
| \|cos theta\| 0.6-0.9 | 0.208 | 0.173 | 0.134 | 0.040 |
| all | 0.307 | 0.281 | 0.241 | 0.040 |

The barrel rates agree to 8%. In the forward region, data exceed the MC banks with MC-particle hits by
55% and the code-11-only banks make up about half of that excess. This fits hits from a background that
data also contain, such as beam-related particles in the forward WIC, rather than an artefact of the
simulation alone. The test cannot tell overlaid background from simulated noise. In the working sample the
in-context version holds (`code_11_hits_in_forward_wic`, `forward_code_11_share_exceeds_barrel`).

**Other observations.** The reader's PHCHRG `estat` is tied to PHKCHRG: tracks with `estat` 0, 1, 2, 13, 14
or 15 have a relation in 91-99.9% of the cases, `estat` 100 in 14%, 200 in 39% and 4096 in none.
No PHCHRG status word (`smwstat`, `status` bits, `estat`, `mustat`) selects the
one-tower population, which the EM1 widths explain.

### Disagreements with the sources note and the reader

- `PHKLUS.hpp` calls sub-cluster 2 the electromagnetic and sub-cluster 3 the hadronic part. The `elayer`
  pattern makes them the EM1 and EM2 layers (PHKLUS is outside this group, so the reader comment is only
  noted).
- Hypothesis K5 of the sources note proposed residuals against the cluster centroid (`cth`, `phi`) or
  the energy-weighted centroid. The data use the EM1 sub-cluster centroid and width.
- The whole-cluster residuals left theta and cos theta indistinguishable for the polar pull. They agree to
  first order for the pull, but the error constant of the probability is 10 mrad in theta.

### Open questions after the sub-cluster analysis

1. Which of header offsets 4 and 16 the format reads as the pair count (unchanged; equal in every
   non-holdout header).
2. Whether header word2 points to PHWIC or copies the own id (unchanged).
3. The width the reconstruction used for the third of the relations where the EM1 formula misses by more
   than 0.3%, mostly in the endcaps and for shared clusters, and for the 1.1% with an empty EM1 sub-cluster.
4. The source of the code-11 hits: overlaid data background or simulated noise. The data excess in the
   forward WIC is larger than the MC code-11 banks cover.
5. The reader's MCPART `massForPtype` table is still wrong. It is outside this lab's files.

## Result after verification

Each field went through three checks: replication on the holdout (holdout sample and raw holdout
files), an independent physics check with its own decoding and helix, and a test of competing
readings. No field changed label. Only the `evidence` strings of the four specs changed, and they now
summarize the evidence that survived, holdout replication included. After the edit the four specs
load, cover every byte and pass all 72 expectations on the working sample (26 PASS1, 11 PASS2,
12 HEADER, 23 PAIR).

| block | offset | type | name | meaning | final label | evidence | checks |
|---|---|---|---|---|---|---|---|
| PHKCHRG_PASS1 | 0 | u2 | `phchrg_id` | matched PHCHRG track, first key, at most once per record | confirmed | joined cos theta r = 0.996 (null -0.003), MC truth 85.5% against 3.2% | 3 upheld |
| PHKCHRG_PASS1 | 2 | u2 | `phkchrg_id` | relation id 1..n, join key to pass-2 | confirmed | permutation stored 1, n, ..., 2 (100%), id join r = 0.996, positional join 0.26 where they differ | 3 upheld |
| PHKCHRG_PASS1 | 4 | f4 | `match_probability` | 2-dof chi2 probability exp(-chi2/2), EM1 widths plus s = 10 mrad, floor 0.01, the cluster goes to its largest value | confirmed | formula to 0.001 in 61-63% (whole-cluster widths 13%), PHPOINT pair iff cluster maximum (100%) | 3 upheld |
| PHKCHRG_PASS1 | 8 | f4 | `polar_pull` | (cos theta_EM1 - cos theta_track) / wcth2, to first order (theta_track - theta_EM1) / w_theta | confirmed | EM1 Spearman 0.963 (null 0.001, whole cluster 0.774), MAD 0.9 mrad | 3 upheld |
| PHKCHRG_PASS1 | 12 | f4 | `azimuthal_pull` | (phi_EM1 - phi_track) / whphi2, track swum to r = 198 cm or \|z\| = 232 cm, \|value\| > 50 is a 2 pi jump | confirmed | EM1 Spearman 0.935, MAD 1.6 mrad at r = 198 cm, jumps only near phi = 0 | 3 upheld |
| PHKCHRG_PASS2 | 0 | u2 | `phklus_id` | matched PHKLUS cluster, second key, can carry several tracks | confirmed | always a PHKLUS id, joined cos theta r = 0.996, PHPOINT pair 78-79% against 1.5% | 3 upheld |
| PHKCHRG_PASS2 | 2 | u2 | `phkchrg_id` | relation id shared with pass-1 | confirmed | permutation, grouped by cluster in the natural two-key order (100%) | 3 upheld |
| PHWMC_HEADER | 0 | i4 | `phwmc_id` | bank id 1..n_phwmc | plausible | entry + 1 in all 71,004 MC headers, n_phwmc = n_phwic | 3 upheld |
| PHWMC_HEADER | 4 | i4 | `n_pairs_word1` | most likely a second copy of the pair count | plausible | equals `n_pairs` in all 71,004 headers, competing counts rejected | 3 upheld |
| PHWMC_HEADER | 8 | i4 | `phwic_id` | PHWIC bank (muon-system track) of this bank, always equal to `phwmc_id` | confirmed | PHWIC direction against MC momentum, median cos 0.993 (null -0.0004) | 2 upheld, 1 downgrade |
| PHWMC_HEADER | 12 | i4 | `total_hits` | all hits of the WIC cluster, the sum of the pair counts, shower hits included | confirmed | sum identity 100%, at least PHWIC `nhitpat` (r = 0.955), excess against code-1 hits r = 0.78 | 3 upheld |
| PHWMC_HEADER | 16 | i4 | `n_pairs` | number of 8-byte pairs (1..8) | plausible | slicing closes every section (100%) | 3 upheld |
| PHWMC_PAIR | 0 | u2 | `contribution_code` | 0 own hits, 1 interaction-product hits, 11 no MC particle (forward WIC, most likely background) | confirmed | code-0 hits against termination radius r = 0.836 (null 0.006), neutral particles always code 1 | 3 upheld |
| PHWMC_PAIR | 2 | u2 | `n_hits` | hits of this (particle, code) contribution | confirmed | sums to `total_hits` (100%, low half 0.5%), muons have more hits (r = 0.58) | 3 upheld |
| PHWMC_PAIR | 4 | i4 | `mcpart_id` | MCPART id of the particle, 0 for code 11 | confirmed | PHWIC direction median cos 0.993, pi/K -> mu nu charges 701 of 701 | holdout upheld, 2 not recorded |

For `mcpart_id` only the holdout check ("upheld") was recorded, and the label is that of the spec.
The holdout verify passes every `mcpart_id` expectation, and the test of competing readings prefers
the id reading to a 1-based list position (code-0 links are muons in 80% against 59%).

### Main objections from the checks

- `phwic_id` (one check argued for a downgrade). The word equals `phwmc_id` and entry + 1 in every
  header, and the PHWIC direction check depends only on the value. It therefore shows that PHWMC
  bank i belongs to PHWIC bank i, but not that offset 8 rather than offset 0 is the pointer. The
  label stays confirmed, since the other two checks upheld it. The objection is right about the word
  and the label is right about the value: a decoder may treat either word as the PHWIC id, and the
  spec should not be read as proof that offset 8 is the pointer.
- `match_probability`. The EM1 formula reproduces P to 0.001 in about 62% of the relations, 24% when
  |`polar_pull`| > 1 and 30% outside the barrel. The meaning should say "for most relations" and use
  the track's sin theta in w_theta, which reproduces 62.5% against 54.6% with the EM1 sin theta.
- `polar_pull`. The meaning should lead with the cos theta form: MAD(pull * wcth2 - dcos) is 0.50 mrad
  against 0.81 mrad for the theta form, and 0.18 against 1.32 mrad where |dtheta| > 40 mrad. This
  agrees with the 10 mrad theta error of the probability, since s_cos = 10 mrad * sin theta gives the
  same 62.5%.
- `azimuthal_pull`. "Computed without wrapping" is wrong as a general rule. Only 29% (one-tower) and
  53% (other clusters) of the residuals that straddle phi = 0 carry the 2 pi jump, which appears in
  0.42% of the entries. The meaning should say the residual occasionally carries a 2 pi jump near
  phi = 0.
- Two holdout expectations fail on test design, not content. `one_tower_azimuthal_weight` needs 50
  one-tower relations and the holdout has 23 (91.3% of them sit at 0.47158). `hadron_hits_rise_with_momentum`
  has r = 0.327 on 207 entries, but its single-shuffle null came out at 0.095. On the full holdout MC
  file r = 0.364 with a 2000-shuffle null sd of 0.021.
- `contribution_code`. One code-1 electron of 2,078 code-1 particles in the holdout file lacks ORIGIN
  bits 5 and 6. That rule rests on template names and does not carry the label.
- PHWMC header words 0 and 8, and 4 and 16, are equal in all 71,004 headers of all MC files, so no
  data can say which of each pair the format reads.

### Open questions, ranked by value

1. Correct four meanings before the reader decoders are written: `polar_pull` in the cos theta form,
   the occasional 2 pi jump of `azimuthal_pull`, the track's sin theta and "most relations" for
   `match_probability`, and the 1..8 range of `n_pairs` (the spec meaning says 1..5). The reader's names
   `match_distance`, `delta_phi` and `delta_theta` for offsets 4, 8 and 12 are wrong and should become
   `match_probability`, `polar_pull` and `azimuthal_pull`.
2. The widths or error terms for the 38% of relations where the EM1 formula misses: endcaps, shared
   clusters, tracks without VXD hits, large polar pulls and the 1.1% of clusters with an empty EM1
   sub-cluster. This matters only for recomputing P, not for reading it.

   A 1987 LAC design memo (R. Dubois, "First Crack at Track-Cluster Association", 7 Dec 1987, in
   the scanned documentation corpus as `SLD_1.5_LAC--software--1290_001`) planned to compare the
   (theta, phi) error matrices of both the track and the cluster. Testing that on the 303,807
   relations without a 2 pi jump (2026-11-18) refutes it in its simple forms. The PHCHRG helix
   covariance is packed as a lower triangle over (phi0, 1/pt, tan lambda, TSI, ETA), and propagated
   to the swim surface it gives median track errors of 0.8 mrad in theta and 1.7 mrad in phi. Adding
   it to the denominator lowers the reproduced share from 62.3% to 37.6% and loses 26% of the
   relations the formula reproduces exactly. The direction errors at the origin give 43%, and a
   floor max(s^2, track variance) leaves the share at 62.4%.
   The misses still track the extrapolation error. The formula reproduces 72% of the relations with
   a track phi error below 2 mrad, 67% at 2-5 mrad, 22% at 5-10 mrad and 2-5% above, and 30% of
   tracks below 0.5 GeV. Where the phi term dominates a miss, the variance missing from the denominator
   correlates with the track variance (Spearman 0.63, theta 0.45) but is about three times larger and
   does not scale as 1/p^2. Large-error tracks account for about a third of the misses. The rest have
   small track errors and follow the endcap and shared-cluster pattern above.
3. The source of the code-11 hits, overlaid data background or simulated noise. It decides whether the
   MC describes the forward WIC rates, where data exceed MC by more than the code-11 banks cover.
4. Make the two failing expectations sample-size aware (a lower count threshold for the one-tower test,
   a multi-shuffle null for small correlations), so that the holdout run tests content.
5. Which header words the format reads as the pair count (offset 4 or 16) and as the PHWIC pointer
   (offset 0 or 8). The values are identical, so this changes no decoded number and only source code or
   documentation could settle it.
6. The exact extrapolation surface. Only B * r = 1.19 T m is measured, r = 198 cm at 0.6 T.
