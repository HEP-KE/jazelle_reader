# PHEVCL group: PHEVCL

Spec: `specs/PHEVCL.yaml`.

## Layout from the data alone

Inputs were the `bank_lab.profile` tables of PHEVCL (data and MC separately), the working
sample (19,500 data and 12,000 MC records, one PHEVCL entry each), the decoded context
banks (PHPSUM, PHCHRG, PHKLUS) and the IEVENTH header word `trigger`, which the sample
builder reads independently of the PHEVCL bytes. No template, memo, sources note or archive file
was read. The spec covers all 72 bytes with no overlaps and passes all 44 expectations on the
working sample (`python -m bank_lab.verify specs/PHEVCL.yaml`, about 18 s and 1.5 GB).

### Overview

Only 28 of the 72 bytes carry information: +32..+43 and +56..+71. The rest is 0 in every
data and MC entry. The tail behaves as 16-bit words: the two halves of +56..+59 have
different time behaviour, +60 and +64 are 0 while +62 and +66 are not, and +62 is a nibble
pattern. The bank stores no float triple of unit norm anywhere: the words that sometimes
decode as valid F-floats are the class word, the 16-bit status words, or arbitrary content
in +32..+39 and +66..+69. The thrust-axis test (norm 1, agreement with `ctx.thrust_x/y/z`)
therefore has no candidate, and this production does not store a thrust axis in PHEVCL.

| offset | field | type | label | data | MC |
|---|---|---|---|---|---|
| +0..+31 | `zero_00`..`zero_28` | 8 x u4 | unknown | 0 | 0 |
| +32 | `word_32` | i4 | plausible | 0 with tracks, unset without | same |
| +36 | `word_36` | i4 | plausible | 12 with tracks, unset without | same |
| +40 | `evtclass` | bits32 | confirmed | 14 class bits in use | only bits 18 and 23 (plus 0.2% rare bits) |
| +44..+55 | `zero_44`..`zero_52` | 3 x u4 | unknown | 0 | 0 |
| +56 | `mc_mask_56` | bits16 | plausible | 0 | run-level mask, 9.3% nonzero |
| +58 | `mc_trk_58` | bits16 | plausible | 0 | per-event tracking flags, 3.6% nonzero |
| +60 | `zero_60` | u2 | unknown | 0 | 0 |
| +62 | `status_62` | bits16 | plausible | run/condition status | the data run's value |
| +64 | `zero_64` | u2 | unknown | 0 | 0 |
| +66 | `word_66` | u2 | unknown | per-event, no structure | 0 |
| +68 | `word_68` | u2 | unknown | per-event, no structure | 0 |
| +70 | `word_70` | u2 | unknown | file-level code | per-event, no structure |

### +32 and +36: written only when the event has charged tracks

`word_36 == 12` if and only if `n_phchrg > 0`, in every one of the 31,500 entries (r = 1.000,
shuffled 0.001), and `word_32 == 0` in all 28,163 entries with tracks. In the 3,337 entries
without tracks (3,199 data, 138 MC) the eight bytes hold arbitrary content: 0, 1, -1, the
F-float 1.0, and many values of the form 0x009xxxxx that look like VAX P0-space addresses.
None of it repeats bytes found elsewhere in the same record, so it is
uninitialised storage rather than a copy. The constant 12 has no physical reading from the
data. Labels are plausible (exact count relation), not confirmed.

### +40: event-class word (`evtclass`, confirmed)

In data every entry has at least one bit set. Fourteen bits are used, the other eighteen
(0 to 5, 7, 9 to 13, 16, 20, 22, 26, 30, 31) are never set. Each bit was compared with simple
cuts on the event: charged-track count `n_phchrg`, the PHPSUM
momentum sums (sum|p| over all particles, and over charged ones), the PHKLUS raw-energy sum
E_raw and the thrust. Each bit was also compared with the IEVENTH trigger word.
All correlations below are on data entries, and every shuffled null is below 0.013.

| bit | data rate | reading | evidence |
|---|---|---|---|
| 6 | 38.1% | back-to-back (high-thrust) topology | r = 0.48 with thrust. In hadronic events it rises from 0.2% at T < 0.8 to 82% at T > 0.98, and it is set in 86% of the e+e- like events. Weakest reading of the word. |
| 8 | 8.4% | e+e- (Bhabha) candidate | r = 0.84 with (n_phchrg <= 3 and E_raw >= 35 GeV). Median E_raw 51 GeV, thrust 0.99, 0 to 3 tracks. Always together with trigger bits 2 and 6. |
| 14 | 59.4% | hadronic, calorimetric | r = 0.946 with (n_phchrg >= 7 and E_raw >= 20 GeV), r = 0.935 with (n_phchrg >= 7 and PHPSUM sum\|p\| >= 30 GeV). Always with trigger bit 2. |
| 15 | 58.9% | hadronic, track based | r = 0.929 with (n_phchrg >= 7 and sum\|p\| >= 30). The best two-cut rule uses charged momentum, n_phchrg >= 8 and charged sum\|p\| >= 10 GeV (phi 0.947), while bit 14 is best described by E_raw. In events with >= 7 tracks but sum\|p\| < 25 GeV it is set twice as often as bit 14 (12% vs 6%). |
| 17 | 0.2% | rare, trigger-bit-3 class | always with trigger bit 3 (the reverse holds for 62%). |
| 18 | 0.15% | copy of trigger bit 0 | r = 0.983 with trigger bit 0, always with it. Set in every MC entry. |
| 19 | 0.08% | copy of trigger bit 25 | equal to trigger bit 25 in every entry (15 events). |
| 21 | 4.6% | low-energy tracks, trigger bit 4 only | set only when trigger bit 4 is the only one of bits 0 to 7. Median E_raw 3.5 GeV, 3 tracks. 62% of such events with >= 2 tracks have it. |
| 23 | 76.5% | calorimeter energy | r = 0.80 with E_raw >= 20 GeV, always with trigger bit 2 (in MC with trigger bit 18). Set in 88% of e+e- and 0.2% of mu+mu- candidates. |
| 24 | 5.7% | muon-like, little calorimeter energy | best rule charged sum\|p\| >= 30 and E_raw <= 15 GeV (phi 0.53). Set in 88% of mu+mu- candidates. |
| 25 | 77.6% | at least two charged tracks | r = 0.81 with n_phchrg >= 2, set in 2% of events without tracks. |
| 27 | 60.6% | hadronic | r = 0.911 with (n_phchrg >= 7 and sum\|p\| >= 30). Always with trigger bit 2. |
| 28 | 1.9% | mu+mu- | r = 0.81 with (2 to 3 tracks, E_raw <= 15 GeV, sum\|p\| >= 50 GeV). Median charged sum\|p\| 90 GeV, leading tracks 48 and 42 GeV, thrust 0.99. |
| 29 | 69.7% | charged energy | best rule charged sum\|p\| >= 5 and sum\|p\| >= 20 GeV (phi 0.85). Never set without tracks. |

The three hadronic bits are set in fewer than 3% of the 2 to 6 track events. The low half
(bits 0 to 15) holds offline topology classes. The high half holds classes that each imply a
trigger bit, so it reads as a filter word. Whether the hardware wrote one I*4 or two I*2
words cannot be told from the data, and one bits32 field describes both.

In MC the offline classes are not filled. The word is 0x00840000 (bits 18 and 23) in
98.5% of entries and 0x00040000 in 1.3%. Bits 6, 17, 19, 24 and 25 occur in 0.2%, and bit 23
always comes with MC trigger bit 18. MC trigger words keep the data-style trigger pattern
in their upper half (0x74006B, 0x34002B, ...), so MC trigger bit 18 corresponds to data
trigger bit 2, the bit that gates bit 23 in data.

### +56 and +58: MC-only words

`mc_mask_56` is 0 in data. In MC it is a 16-bit mask (0x2020, 0x0800, 0x2070, 0x8e08,
0xff08, ...) that is fixed within runs: 143 value changes between consecutive entries of
the same run against 2,025 after shuffling, and its nonzero flag has r = 0.95 with the
leave-one-out run mean. The fraction of tracks with VXD hits is 0.67 when it is nonzero and
0.77 when it is zero, so the mask could describe detector conditions. Its meaning is open.

`mc_trk_58` is 0 in data. In MC it is nonzero, with bit 8 set, in all 138 entries without
charged tracks (0x3ff, 0x17f, 0x32f, 0x83ff, 0x33e), r = 0.56 with n_phchrg = 0. Among
entries with tracks it is nonzero in 37% of those whose trigger lacks bit 21 and in 1 to 2% of
the others (r = 0.30). It therefore tracks tracking or track-trigger failures. A 10-bit
group (0x3ff) is the full pattern.

### +62: status word (`status_62`, plausible)

Bit 8 is always set and bits 3, 7, 11, 14, 15 never are. The other bits fall into groups
with different time behaviour:

- Bits 2 and 4 are run-level: r = 0.996 and 0.947 with the leave-one-out run mean.
- Bits 1, 5, 6, 9 and 10 are always equal and form one run-level flag. It is set in 1% of
  data, mostly as 0x2777 in 1997 runs.
- Bits 0 and 13 mostly appear together and change slowly within runs: 886 and 1,513
  transitions between consecutive entries of a run, against about 5,300 after shuffling.
- Bit 12 changes from event to event and is set in 2% of data. Those events have
  132 calorimeter clusters on average against 46 (r = 0.41 with n_phklus), and only 16% of
  their tracks have VXD hits.

The MC runs reuse 1996 data run numbers (317 run numbers in common in the sample), and MC
entries carry the status of the data run they simulate. The per-run modes agree for 94% of
runs (28% after shuffling), bit 2 matches with r = 1.000, bit 4 with r = 0.946 and bit 13 with
r = 0.78. This identifies the word as detector or run-condition status,
which the MC inherits from its data run. No bit is identified with a subsystem, so the label
stays at plausible.

### +66, +68, +70: trailing words

`word_66` and `word_68` are 0 in MC. In data they take 5,461 and 5,229 distinct values with
no run or file constancy (consecutive-entry changes equal the shuffled count), and with
|Spearman r| < 0.05 against every multiplicity, energy, class and trigger quantity.
They mix small integers, -1 and float-like patterns, which suggests unset
storage.

`word_70` in data is a file-level code. In each production job (qfNNNN) the first output
file (`.7b1`) has 0 in 92% of its entries. The job's later files carry one constant, from
0xF0 to 0xF8, in 89% of their entries, and the remaining entries hold arbitrary values. Its
correlation with the leave-one-out file mean is r = 0.92. A value fixed per job but 0 in its
first file is what a variable left over from earlier processing would look like. In MC
`word_70` is arbitrary per event (5,337 distinct values, no run constancy). The label is
unknown.

### Always-zero regions

+0..+31, +44..+55, +60..+61 and +64..+65 are 0 in every data and MC entry. +56..+59 is 0 in
every data entry, and +66..+69 is 0 in every MC entry.

### Open questions

- What the constant 12 at +36 counts, and why +32..+39 is left unset in events without
  tracks.
- Bit 6 of `evtclass` (the high-thrust class) and bit 24 (muon-like) have only partial cut
  reproductions (r = 0.48, phi = 0.53).
- Which subsystem each `status_62` bit reports, and whether `mc_mask_56` / `mc_trk_58`
  have unfilled data counterparts.
- Whether +66..+71 hold any quantity at all, or unset storage in both kinds.

## The 1996 template against the data

### Expected verify results (written before the run)

Exploratory tests of the hypotheses in `notes/PHEVCL_sources.md` came first. The new
spec puts the 1996 template block at +40 (arrangement S1 of that note) and should give:

- `evtclass`: Pass-2 => Pass-1 implications 27 => 23, 29 => 25, 28 => 24 and 14 => 23 hold in
  every data entry. Bit 25 vs "a charged PHPSUM particle with p > 1 GeV" r ~ 0.84. Bit 29
  implies charged sum|p| + E_raw > 10 GeV in every entry. Bit 6 vs the fraction of cluster
  energy within 10 deg of the highest-energy cluster axis (both directions) r ~ 0.71. Bit 8 vs
  (EM fraction > 0.9 and E_raw > 35 GeV) r ~ 0.82. MC bit 23 vs E_raw > 15 GeV r ~ 0.73.
  Bit 21 events have two tracks with one above 0.75 GeV in > 95%, against < 85% otherwise.
- `vxdstat` (+56, MC): nonzero vs the event's fraction of tracks without VXD hits
  r ~ 0.19, against the leave-one-out run mean of that fraction r ~ 0.59. Masks with bit 11
  set leave tracks in the south half (tan lambda < 0) at phi in [0, pi/4) without VXD hits, and the
  masks 0x2020/0x2070 do the same for phi in [3pi/2, 7pi/4). Both per-event correlations should
  be above 0.4.
- `cdcstat` (+58, MC): the number of bits 0 to 9 set vs n_phchrg = 0 r ~ 0.95. Eight or more
  bits set implies no tracks, and no tracks implies seven or more. Bits 10 to 14 never set.
- `crdstat` (+62): bit 0 vs bit 13 r ~ 0.88 in data and MC together. The checks of the
  data-only layout still pass.
- `word_66`/`word_68`: zero together far more often than chance (P(+66 = 0 | +68 = 0) ~
  0.78 against 0.03), and their nonzero values have a median of about 5 to 6 bits set.

### Result

All 61 expectations pass on the working sample (about 1.7 GB peak). Every predicted number
above was reproduced. The one miss on the first run was `cdcstat` bits 10 to 14, predicted
never set but set in 4 of 12,000 MC entries. That expectation now requires them to be rare,
and the four entries are described below. Coverage is 72/72 bytes with no overlaps.

This stage read `notes/PHEVCL_sources.md` and the v0.07 template (15 Apr 1996). Every
template reading below was tested against PHPSUM, PHCHRG, PHKLUS or the IEVENTH trigger word.
Where the template and the data disagree, the data decide, and the disagreements are listed
at the end.

### Layout: the 1996 template block sits at +40

| offset | template field | field here | label | data | MC |
|---|---|---|---|---|---|
| +0..+39 | (none) | `zero_00`..`zero_28`, `word_32`, `word_36` | unknown / plausible | as above | as above |
| +40 | EVTCLASS | `evtclass` | confirmed | filter classes | trigger-level bits |
| +44..+55 | THRUST(3) | `zero_44`..`zero_52` | unknown | 0 | 0 |
| +56 | VXDSTAT | `vxdstat` | confirmed | 0 | VXD region mask |
| +58 | CDCSTAT | `cdcstat` | confirmed | 0 | superlayer bits |
| +60 | KALSTAT | `zero_60` | unknown | 0 | 0 |
| +62 | CRDSTAT | `crdstat` | plausible | run status | data run's value |
| +64 | WICSTAT | `zero_64` | unknown | 0 | 0 |
| +66, +68 | CONDITI1, CONDITI2 | `word_66`, `word_68` | unknown | not flag-like | 0 |
| +70 | (memo note 12 extra I*2) | `word_70` | unknown | file-level leftover | arbitrary |

Three checks fix the offset. First, the CDC superlayer test (number of bits 0 to 9 set vs
n_phchrg = 0 in MC) gives r = 0.946 at +58 and |r| < 0.1 at every other I*2 offset from +40 to
+70. Second, the CRDSTAT bit pairing (bit 0 with bit 13) appears at +62. Third, the template
slots for THRUST, KALSTAT and WICSTAT are exactly the always-zero words. The 30 B template
block then ends at +70, which leaves the one I*2 that memo note 12 describes before the
4-byte boundary at +72. The alternative raised in `notes/PHEVCL_sources.md`, a status block
starting at +58 with +56 as the pad, fails: +64 is zero everywhere and +56 behaves as VXD
status.

No swap of I*2 halves is needed. The Pass-2 => Pass-1 implications cannot decide this on their
own, because after a swap they hold trivially on bits that are never set. The bit meanings do
decide it. With the halves swapped, template EE (bit 8) would be the as-read bit 24 (2 tracks,
E_raw ~ 5 GeV) and EIT2 (bit 27) would be as-read bit 11, which is never set. EVTCLASS is
therefore one VAX longword in its stored order. This also settles an earlier open question:
the class word is one I*4.

### EVTCLASS: the template bit numbering holds in this production

| bit | template | data check (all data unless noted) |
|---|---|---|
| 6 | ECTAUS | vs the energy fraction within 10 deg of the hardest-cluster axis, both directions: r = 0.714. P(6) = 0.95 above a fraction of 0.8, 0.10 below 0.7. Thrust alone gives 0.48 and the endcap energy fraction only 0.21. MC 0.04% |
| 8 | EE | <= 3 tracks with E_raw >= 35 GeV: r = 0.84. EM fraction > 0.9 with E_raw > 35 GeV: r = 0.82 (median EM fraction 0.98 against 0.74 for other events with E_raw > 35 GeV) |
| 14 | TAKAL2 | hadronic r = 0.935 to 0.946. Implies 23 in every entry, as "EIT1 filter plus tracks" requires |
| 15 | TRKHAD2 | hadronic r = 0.929, best described by charged-track cuts. Implies 25 and 29 in 99.2% of entries (not exact) |
| 17 | LUMBHA | 42 events. 62% have no tracks (16% overall), median E_raw 8.6 GeV. Implies trigger bit 3 |
| 18 | RNDMTRG | 29 events, equal to trigger bit 0 (r = 0.98). 79% have E_raw < 10 GeV (18% overall). **Set in every MC entry**, so in MC it is not a random-trigger flag |
| 19 | LASER | 15 events, equal to trigger bit 25. 5 of them have 1 to 3 tracks and no calorimeter energy, a pattern 650 times rarer in all data (0.05%) and the one a CDC laser track gives |
| 21 | TRK | only trigger bit 4 of bits 0 to 7. 97.3% have >= 2 tracks with one above 0.75 GeV (78% otherwise). Median E_raw 3.5 GeV |
| 23 | EIT | E_raw >= 20 GeV r = 0.80. MC: E_raw > 15 GeV r = 0.73, so the MC carries the Pass-1 EIT emulation |
| 24 | MUPAIR | 2 tracks, median E_raw 4.7 GeV, EM fraction 0.54 |
| 25 | TAUPAIR | a charged particle with p > 1 GeV: r = 0.840, better than the earlier n_phchrg >= 2 (0.807). P = 0.988 when set |
| 27 | EIT2 | hadronic r = 0.911. Implies 23 in every entry |
| 28 | MUPAIR2 | mu+mu- cuts r = 0.81. Implies 24 in every entry |
| 29 | TAUPAIR2 | implies 25 in every entry, and implies charged sum\|p\| + E_raw > 10 GeV in every entry ("really a tracking-hadron filter") |

The Pass-2 => Pass-1 rule ("Each PASS2 class requires that the respective PASS1 class has been
passed") holds exactly for all three pairs present in the data: 27 => 23, 29 => 25 and 28 => 24.
It is not trivial, since P(23 | not 27) = 0.40, P(25 | not 29) = 0.26 and P(24 | not 28) = 0.04.
The never-set bits are the template's offline physics candidates (BACK, BEAMGAS, COSMIC, GAMGAM,
NUNUGAM, MUMU, TAUTAU, EEGG, QQ), QOMPTON, both KZ0F filters, TRGVETO, NOINFO and the unnamed bits
3, 7, 11 and 13. In this production the word therefore holds filter and stream results only,
with no offline physics classification.

### VXDSTAT (+56): VXD region mask, MC only

The word is 0 in data. In MC it is fixed per run (r = 0.95 with the leave-one-out run mean) and
nonzero in 82 of 388 runs. The tracks of flagged events lose their VXD hits in a specific
(phi, z) cell, where phi is the helix angle `hlxpar[0]` and the z half is the sign of tan lambda
(fraction of tracks with VXD hits):

| mask | runs | cells without VXD hits | elsewhere |
|---|---|---|---|
| 0 | 354 | none (lowest cell 0.64: south, phi 90 to 135 deg) | 0.76 to 0.79 |
| 0x2020, 0x2070 | 13, 6 | phi 270 to 315 deg, both halves (0.06 to 0.11) | 0.68 to 0.82 |
| 0x0800 | 7 | south, phi 0 to 45 deg (0.06) and 90 to 135 deg (0.18) | 0.72 to 0.83 |
| 0x8e08, 0xff08, 0x9e08 | 4, 4, 1 | north phi 0 to 45 deg, south phi 0 to 135 deg and 180 to 225 deg (0.00 to 0.08) | 0.5 to 0.9 |
| 0xffff | 7 | none clearly (0.36 to 0.88) | |

Bit 11 is set in every mask that kills the south phi 0 to 45 deg cell. Its correlation with the
event's fraction of tracks there without VXD hits is r = 0.337 (null 0.002). For 0x2020/0x2070
and the phi 270 to 315 deg cell r = 0.374. The run-level correlation is r = 0.59 and the per-event one
0.19, with nulls of 0.001 or less. The bits do not map one to one onto fixed cells: 0x0020
alone (30 entries) kills nothing, and 0xff08 contains bit 13 but leaves phi 270 to 315 deg live. The
word reads as a VXD dead-region code for the simulated run, and its bit-to-ladder mapping stays
open. 0xffff (10 entries, 7 runs) may mean "status unknown".

### CDCSTAT (+58): superlayer status, MC only

The word is 0 in data. In MC, bits 0 to 9 count drift-chamber superlayers (the SLD CDC has ten),
and their number predicts total tracking loss: r = 0.946 with n_phchrg = 0 (null -0.011).

| bits 0 to 9 set | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| entries | 11,590 | 143 | 77 | 19 | 15 | 5 | 11 | 6 | 7 | 127 |
| with no tracks | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 7 | 127 |

All 138 MC entries without tracks have seven or more bits set, and eight or more always means no
tracks. The common partial patterns start from the inside (0x1, 0x3, 0x7, 0xf), as HV trips of the
innermost, highest-occupancy superlayers would. They lower the mean track count from 20.4 to
15 to 19, and 0x3f (superlayers 0 to 5) lowers it to 9.5. The outer pattern 0x3f0 (9 entries) keeps
24.8 tracks, so the bits are not all equally harmful. The template's "HV off" cannot be told
apart from "superlayer unusable for another reason". Bit 15 (template VETO, "CDC would not have
been read out") is set in 25 entries. The 22 VETO-only entries have E_raw 9.6 GeV against
38 GeV and 8.8 tracks against 20.4, the kind of event a readout trigger could reject. Bits
10 to 14 have no template name and are set in 4 entries (0x400, 0x2400, 0x2800, 0x4400), all
abnormal: 216 to 342 clusters, or no clusters with `vxdstat` 0xffff. Within a run the word changes
almost as often as after shuffling (539 vs 686), so the MC draws it per event, not per run. The
mechanism that gives each MC event its own CDC status is not tested here.

### CRDSTAT (+62): plausible, the template bit names fit

The bit groups found from the data alone match the template names. Bit 8 (ECNOFF, north
endcap HV low) is always set, and bit 4 (ECSOFF, south endcap) is set in most runs. Bit 2 (XVCALB, poor barrel velocity
calibration) is run-level. The group 1, 5, 6, 9, 10 is NOVCALB, NOVCALES, XVCALES, NOVCALEN and
XVCALEN, the missing and poor velocity calibrations. Bit 0 (BRLOFF, barrel HV low) goes with
bit 13 (LOCRvsDC, CRID data size suspiciously low): P(13 | 0) = 0.91 against 0.02 in data and
0.84 against 0.01 in MC, r = 0.879. Bit 12 (MANGLED) is per event in very busy events. The
never-set bits 3, 7, 11, 14 and 15 are the template's unnamed bits plus NOCINFO. The MC
inheriting the data run's value fits "MC CRID now models (run-dependent) dead boxes" (R12
notes). No CRID quantity is in the context, so no test reaches the subsystem directly, and the
label stays plausible.

### +66/+68 (template CONDITI1/CONDITI2): not condition flags in the data

Both are 0 in MC, as expected for STRGCHK output, which checks raw-data records. The data content
does not behave like condition flags. Nonzero values have a median of 5 to 6 bits set
(STRGCHK mismatch flags should be sparse). The CRID mismatch bits 0, 1 and 6 do not follow
`crdstat` bit 12 (0.58 vs 0.45 and 0.25 vs 0.21). BMISSCRD (bit 6 of +68) does not follow
`crdstat` bits 12/13 (0.21 vs 0.23). noBel (bit 0 of +68) was expected to exclude the BELHDR
comparison bits of +66, but it comes with them (0.94 vs 0.49). Read as an unaligned F-float or
I*4, +66..+69 is uncorrelated with every context quantity (|Spearman r| < 0.05). The two words
are zero together (P(+66 = 0 | +68 = 0) = 0.78 against 0.03), so the pair is written or left
alone as a unit. The EVREPEAT and BCNOTINC tests need adjacent records, and the working sample
has none (index gaps within a file are 5 or more). Both stay unknown.

### +70 and the untemplated prefix

`word_70` sits where the 30 B template block leaves the extra I*2 of memo note 12. It is never
written: in data it holds a per-job leftover, in MC an arbitrary value. +0..+39 has no template
counterpart, and the template tests did not change its reading.

### Disagreements between the template and the data

- The disk bank is 72 B. The template's 30 B are its last 30 bytes before the extra I*2, and
  +0..+39 (all zero apart from the track-dependent words at +32/+36) is not documented.
- THRUST(3) is never filled. No unit-norm triple exists anywhere in the bank.
- VXDSTAT and CDCSTAT are 0 in every data entry and filled only in MC. KALSTAT and WICSTAT are
  never filled.
- ECTAUS (bit 6) is not an endcap selection. It follows energy concentration in narrow cones
  around the hardest cluster, which fits the 1997 glossary definition rather than the
  template comment.
- RNDMTRG (bit 18) is set in every MC entry.
- CDCSTAT has bits 10 to 14 set in 4 abnormal MC entries, and the template defines none of them.
- The CONDITI1/CONDITI2 slots hold non-flag content in data.

### Open questions

- The bit-to-region mapping of `vxdstat`, and whether 0xffff means "unknown".
- The per-event origin of MC `cdcstat`, and why data leaves both VXDSTAT and CDCSTAT at 0.
- What +32/+36 (0 and 12 with tracks) record, and what fills +0..+39.
- Whether data +66/+68 ever hold STRGCHK flags. An adjacent-record sample would allow the
  EVREPEAT/BCNOTINC test.
- A direct CRID test of `crdstat` once a PHCRID context is decoded.

## Full working files, PHCRID, PHWIC and the MC labels

### Expected verify results (written before the run)

The claims above were then re-tested on every record of the working raw files (all 854,933 data
and MC records, no holdout file among them). The spec changes below follow from those tests. On
the working sample the new spec should give:

- `word_36 == 12` exactly when 1 <= n_phchrg <= 63 (pass fraction >= 0.999, likely 1.0 here, since
  the working sample may hold no event with 64 or more tracks).
- `cdcstat`: bits 0 to 9 count >= 9 implies no tracks in every entry, and no tracks implies >= 7 bits in
  >= 99.9% of entries.
- MC records that share a (file, run, event) label carry identical `cdcstat` bits 0 to 9, `vxdstat`
  and `crdstat` (pass 1.0). The cdcstat superlayer count against the leave-one-out mean of the
  other records with the same label: r ~ 0.95 or higher, null ~ 0. The same for the `vxdstat`
  nonzero flag. Their charged-track counts do not agree (r < 0.2).
- `evtclass` bit 28 implies two tracks with p > 1 GeV whose reference point lies within 0.2 cm of
  the PHBM beam position (pass 1.0 on data). Among bit-24 entries, bit 28 vs that condition
  r ~ 0.8 (measured 0.806, null -0.007).
- The trigger-word implications for bits 8 and 19 and MC bit 23 keep passing, now with
  min_pass 0.999, because the full sample has 27, 3 and 21 exceptions.
- Added after the first run: MC trigger bit 0 (the bit that `evtclass` bit 18 copies in data) is set in
  more than 98% of MC entries and in fewer than 1% of data entries (full files: 0.991 and 0.002).

### Result

All 71 expectations pass on the working sample (23 s, 1.8 GB peak). Every predicted number was
reproduced: `word_36` against 1 to 63 tracks r = 1.000, the label-group correlations r = 1.000 for both `cdcstat` and `vxdstat` (nulls -0.008 and 0.004), and
bit 28 against tracks from the beam r = 0.806 within bit 24. Coverage is 72/72 bytes with no overlaps.

Three labels change. `crdstat` goes from plausible to confirmed (PHCRID test below). `vxdstat` and
`cdcstat` stay confirmed, and their meaning is now tied to data events rather than to the MC alone.
`evtclass` keeps its label, and the MC reading of bit 18 changes.

### Full working files: what changed against the working sample

The 72 PHEVCL bytes, the TOC counts (including `n_phcrid` and `n_phwic`, which the working sample
lacks) and a few PHCHRG/PHKLUS/PHCRID quantities were extracted for every record of the 73 data and
MC working files (52 s with 4 processes), and the deterministic claims were re-run on them.

| claim | full working files (623,903 data, 231,030 MC) |
|---|---|
| +0..+31, +44..+55, +60, +64 zero | every record |
| +56..+59 zero in data, +66..+69 zero in MC | every record |
| `evtclass` never-set bits, Pass-2 => Pass-1, MC bits 18/23 only | every record |
| `crdstat` bit 8 always, bits 3/7/11/14/15 never, group 1/5/6/9/10 | every record |
| bits 14/23/27 => trigger 2, 17 => 3, 21 => only trigger 4 | every record |
| bit 8 => trigger 2 and 6, bit 19 = trigger 25, MC bit 23 => MC trigger 18 | 27, 3 and 21 exceptions (min_pass now 0.999) |
| `word_36 == 12` iff tracks | **fails for 74 records**, see below |
| `cdcstat` 8+ bits => no tracks | **fails for 24 MC records** (0x3fc and 0xff with 2 to 27 tracks) |
| `cdcstat` bits 10 to 14 | 39 MC records (4 in the working sample) |

The `word_36` failures split into two groups. In the 8 records with 64 to 114 tracks (6 data, 2 MC)
both +32 and +36 are 0, while all 748,421 records with 1 to 63 tracks have 0 and 12. The routine that
writes these two words therefore runs only for 1 <= n_phchrg <= 63, which points to a 64-entry track
array or a 6-bit track index in its writer. The other 66 failures are no-track records whose unset
storage happens to hold 12: without tracks +36 holds small integers with a smooth distribution
(11 in 77 records, 12 in 66, 13 in 58). The expectation is now `word_36 == 12` iff
1 <= n_phchrg <= 63 at min_pass 0.999, plus an exact one for the zero pair above 63 tracks.

`cdcstat` patterns 0x3fc (superlayers 0 and 1 on) and 0xff (8 and 9 on) leave 2 to 27 tracks, so the
exact rule is now 9 or more bits => no tracks (every MC record). No tracks => 7 or more bits holds in
99.4% of the 2,615 no-track MC records.

### MC records reuse the labels of data random-trigger events

Each MC file has about 6,200 distinct (run, event) labels for its 30,000 records. A label returns
every 100 to 300 records, about five times per file, and the records that share it are different
simulated events (charged-track counts agree in 5% of label pairs against 3% for random pairs). The
labels are 1996 data events:

| data records matching an MC label | records | `evtclass` bit 18 | trigger bit 0 |
|---|---|---|---|
| exact (run, event) | 39 | 1.000 | 1.000 |
| label event -2, -1, +1, +2 | 5,193, 4,914, 4,555, 5,160 | 0.000 | 0.000 |
| all data | 623,903 | 0.002 | 0.002 |

The shifted labels land on ordinary Z candidates about 5,000 times each, while the exact labels hit
the data stream only 39 times, always on a random trigger. The labels are therefore random-trigger
events, which the HAD stream mostly does not keep (39 of its 158 random triggers in the MC run range
are labels). MC trigger bit 0 is set in 99.1% of MC records. This explains bit 18 (RNDMTRG) in every
MC record: it is the class of the random-trigger event behind the MC record, so the template meaning
holds in MC too. The disagreement "RNDMTRG set in every MC entry" listed above no longer holds. A
random-trigger overlay for detector background is the natural reading, but these files cannot show
whether the event's hits were overlaid or only its conditions were used.

The detector status words follow the label exactly: records with the same label
have equal `cdcstat` bits 0 to 9, `vxdstat` and `crdstat` in every case, against 0.88, 0.37 and 0.44
for random pairs in the same file. `cdcstat` bit 15 (VETO), `word_70`, `evtclass` and the trigger word
agree no better than random pairs. This answers the earlier question why MC `cdcstat` changes from
event to event within a run: it is the CDC state at the moment of the reused event.

### The MC status words describe the real detector

Data PHEVCL leaves VXDSTAT and CDCSTAT at 0, but the data show the conditions the MC words name.

- `cdcstat`: for each MC label, take the data events of the same run within 100
  event numbers that have E_raw > 20 GeV. They have no charged tracks in 0.79 of cases when the label
  has all ten superlayer bits set (419 labels), 0.82 with eight bits, and 0.07 with none. The
  correlation with the bit count is r = 0.58 (shuffled 0.003), and with the label moved by 3,000
  events in the same run it drops to 0.02. So the ten bits record CDC superlayers that were really
  off at that time. The data reconstruction did not store this.
- `vxdstat`: data tracks of the 317 1996 runs that the MC also simulates, matched
  to the nearest MC label of their run. In the south phi 0 to 45 deg cell, 0.92 of data tracks lack VXD hits
  when that label has bit 11, against 0.29 when its `vxdstat` is 0 (r = 0.33, shuffled 0.03). For
  0x2020/0x2070 and phi 270 to 315 deg the numbers are 0.93 against 0.31 (r = 0.31, shuffled 0.00). Outside
  the flagged cells the same runs show 0.32 to 0.37, the ordinary level. The word names real dead VXD
  regions.

The VXD maps in 22.5 deg phi bins over all MC tracks (fraction of tracks with VXD hits,
0.75 to 0.80 when the word is 0) still do not give a one-bit-per-region code:

| `vxdstat` | MC tracks | cells with a VXD-hit fraction below 0.4 (bins with 15+ tracks) |
|---|---|---|
| 0x2020, 0x2070, 0x2030, 0x2021 | 145,358, 50,601, 803, 1,359 | phi 270 to 315 deg, both halves (0x2020: 0.06 to 0.08) |
| 0xa020 | 356 | phi 270 to 292 deg north |
| 0x0800, 0x0a00, 0x0c00 | 103,589, 2,358, 504 | south phi 0 to 45 deg and 90 to 135 deg (0x0c00: 0 to 45 deg and 112 to 135 deg) |
| 0x8e08, 0xff08, 0x9e08 | 36,636, 13,032, 7,415 | north phi 0 to 45 deg, south phi 0 to 135 deg and 180 to 225 deg |
| 0x0200 | 4,622 | south phi 90 to 135 deg (0.38 to 0.39, where the other masks reach 0.02 to 0.30) |
| 0x0020, 0x0100, 0x0004, 0x0010, 0x0400, 0x8000 | 13,130 to 705 | none |
| 0xffff | 3,872 | none, every cell lowered to 0.41 to 0.66 |

Bits 5 and 13 together go with phi 270 to 315 deg, while bit 5 alone (0x0020) and bit 13 without bit 5
(0xff08) leave that cell live. Bit 11 goes with south phi 0 to 45 deg in every mask that has it. The code
combines bits, and its rule stays open.

### CRDSTAT against PHCRID: confirmed

PHCRID banks are matched to PHCHRG tracks by bank id (6,193 of 7,743,645 PHCRID banks have no
matching track), and per record the barrel tracks (|cos theta| < 0.6) and endcap-angle tracks
(0.75 < |cos theta| < 0.9) with a PHCRID bank are counted. Over all data records:

| `crdstat` bit (template name) | set in | barrel tracks with a PHCRID bank, set vs clear | r (null) |
|---|---|---|---|
| 0 BRLOFF, barrel HV low | 19.8% | 0.000 vs 0.746 | -0.77 (0.00) |
| 13 LOCRvsDC, CRID data size low | 19.6% | 0.028 vs 0.741 | -0.73 (0.00) |
| 2 XVCALB, poor barrel velocity calibration | 10.8% | 0.056 vs 0.666 | -0.48 (0.00) |
| 1 (with 5, 6, 9, 10) NOVCALB, no barrel velocity calibration | 1.0% | 0.000 vs 0.607 | -0.14 (0.00) |
| 12 MANGLED | 1.9% | 0.000 vs 0.616 | -0.23 (0.00) |
| 4 ECSOFF, south endcap HV low | 94.5% | 0.596 vs 0.728 | -0.08 (0.00) |

MC gives the same picture (bit 0: 0.000 vs 0.741, r = -0.83). Every bit whose template name predicts
missing or unusable barrel CRID information comes with records that have no barrel PHCRID banks.
With bit 0 set, no track at any angle has a PHCRID bank (endcap-angle tracks 0.000 against 0.553), so
the banks of endcap-angle tracks come from the barrel CRID and the endcap CRID, flagged low by bit 8 in
every record, contributes none. ECSOFF has a weak effect that the 5.5% of records without it cannot
separate from the run period. The spec cannot carry this test, because the working sample has no
`n_phcrid` column and no PHCRID context (the sample builder in `bank_lab/sample.py` would need
`n_phcrid` in `SAMPLE_COUNT_FIELDS`).

### MUPAIR and MUPAIR2 against PHWIC and the beam position

The template describes the Pass-1 mu-pair filter as "a pair of WIC strip tracks roughly
back-to-back" and the Pass-2 one as "two CDC tracks that come within 0.2 cm of the IP". Both
definitions hold:

- PHWIC (TOC count, all data records): two or more PHWIC banks in 0.755 of bit-28 records against
  0.042 otherwise (r = 0.43, null 0.00), and in 0.314 of bit-24 records against 0.039. In
  low-multiplicity events (1 to 3 tracks, E_raw < 15 GeV) bit 24 vs two WIC banks r = 0.49. Bit 8 (EE)
  records never have two.
- Beam position (working sample, in the spec): every bit-28 record has two tracks with p > 1 GeV
  whose reference point lies within 0.2 cm of the PHBM beam position (second-closest track 0.002 cm
  at the 90th percentile). Among the 1,108 bit-24 records, bit 28 is set in 0.77 of those with two
  such tracks and in none of the others (r = 0.81, null -0.01). The bit-24-only records have their
  second-closest track at 3.4 cm (median) to 20 cm (90th percentile) from the beam: cosmic rays,
  which a WIC-only Pass-1 filter accepts and the Pass-2 vertex cut removes.

### CONDITI1/CONDITI2 slots with adjacent records

The full working files have 622,261 adjacent data pairs in the same run. No
event number repeats or decreases in any of them, yet the template EVREPEAT (bit 12 of +66) is set
in 13% and BCNOTINC (bit 14) in 11% of data records. A raw event read twice would pass the filters
twice and appear as a repeated record, so bit 12 does not mean EVREPEAT. The bit rates of the
nonzero values fall from 0.50 at bit 0 to 0.14 at bit 15, as for integers of varying size. +66 and
+68 equal the previous record's value no more often than a random record's (0.15 vs 0.14, 0.23 vs
0.21), and their Spearman correlations with the previous record's multiplicities are below 0.05.
Both stay unknown. `word_70`, by contrast, equals the previous record's value in 0.91 of adjacent
pairs (0.18 for random pairs), which fits a per-job leftover.

### Checks that gave nothing

- LUMBHA (bit 17): its 42 working-sample events have no more forward calorimeter energy
  (|cos theta| > 0.95) than others (0.11 vs 0.13). PHKLUS does not cover the luminosity monitor, so the
  bit stays tested only through the trigger word.
- The PHCHRG `bnorm` attribute is not an impact parameter in cm (median 1.1 for tracks of bit-28
  events), so the IP test above uses the reference point `hlxpar[3:5]` instead.

### Disagreements between the template and the data (update)

- RNDMTRG in every MC record is resolved: the MC records carry random-trigger labels.
- EVREPEAT and BCNOTINC are set in data records where no repeat or decrease exists.
- CDCSTAT bits 10 to 14 are set in 39 MC records and have no template name.
- The other disagreements listed above stand.

### Open questions

- The rule that turns `vxdstat` bits into dead VXD regions.
- What +32/+36 record and why their writer stops at 64 tracks; what fills +0..+31.
- The content of data +66/+68.
- Whether the MC overlays the hits of the random-trigger event or only uses its conditions.
- The PHCRID and PHWIC tests need `n_phcrid` and `n_phwic` in the sample builder before the spec can
  carry them.

## The MC overlay and the VXD dead sectors

### Expected verify results (written before the run)

The open questions above were explored next, and six expectations were added to the spec. The 71
earlier expectations should still pass unchanged. On the working sample the new ones should give:

- `mc_same_label_records_share_clusters`: an MC entry and its partner share at least one PHKLUS cluster with identical
  (eraw, cth, phi) when the partner carries the same (run, event) label, and almost never when the partner is the next
  entry of the same file with another label. r ~ 0.98 (measured 0.980), null ~ 0.
- `mc_same_label_records_share_many_clusters`: median shared clusters with a same-label partner ~ 13 (>= 5 required),
  and P(>= 1 shared) with an other-label neighbour ~ 0.035 (< 0.05 required).
- `mc_unmatched_tracks_follow_label`: the number of MC tracks with p > 1 GeV and no MC-truth link (`imc == 0`) against
  the leave-one-out mean of the records with the same label, r ~ 0.69, null ~ 0.
- `vxdstat_2020_sector_dead_in_all_layers` and `vxdstat_0800_sector_dead_in_all_layers`: in records with 0x2020-type
  values, tracks at phi 270 to 315 deg have hits in layer 1, 2 and 3 in fewer than 0.1 of cases each (full MC files:
  0.012 to 0.032), while elsewhere each layer is above 0.6. The same for 0x0800-type values in the south half at
  phi 0 to 45 deg (full MC files: 0.014 to 0.023).
- `vxd_south_90_135_dead_while_vxdstat_0`: MC records with `vxdstat` 0 in runs 35102 to 35462 have VXD hits on fewer
  than 0.15 of their south-half tracks at phi 90 to 135 deg, against more than 0.6 in runs below 35000.

### Result

All 77 expectations pass on the working sample (28 s, 2.5 GB peak): the 71 earlier ones and the six new ones. The
predicted numbers were reproduced: shared clusters r = 0.980 (null 0.003), unmatched tracks r = 0.694 (null -0.008),
and the three VXD relations pass. Coverage is 72/72 bytes with no overlaps. No label changes, and the always-zero
regions are unchanged. The meanings of `evtclass` bit 18 in MC, `vxdstat` and `cdcstat` are sharpened below, and the
evidence for `word_32`/`word_36` and `word_66`/`word_68` gains negative tests.

### The MC label is an overlaid random-trigger event

The tests above left open whether the MC uses the hits of the random-trigger event behind its (run, event) label or
only its detector conditions. The hits are overlaid (tested on three MC files and on the working sample):

| comparison | identical PHKLUS clusters (eraw, cth, phi) | |
|---|---|---|
| MC records with the same label (71,366 pairs) | mean 15.0, at least one in every pair | |
| random MC pairs of the same file with different labels | mean 0.017, at least one in 0.016 | r = 0.984 |
| data random-trigger event vs the MC records with its label (67 pairs, 14 labels) | 77% of the data event's clusters reappear | r(data clusters, shared) = 0.97 |

The shared clusters are the soft background: median 0.027 GeV against 0.135 GeV for all MC clusters, and 28% at
|cos theta| > 0.9 against 16%. Tracks are refitted, so no helix is identical, but the number of MC tracks without an
MC-truth link (`imc == 0`) follows the data event's track count (r = 0.98 over the 67 pairs: 24 tracks in the data event
give 18 to 23 unlinked MC tracks, 36 give 27 to 34, and the labels without tracks give 0 to 2 in 22 of 23 records). In the
working sample the unlinked tracks with p > 1 GeV follow the leave-one-out mean of the same-label records with r = 0.69,
while those below 1 GeV, which include simulated tracks without a truth link, give only 0.21.

So each MC record is a simulated Z decay overlaid on the raw data of a 1996 random-trigger event. `evtclass` bit 18
(RNDMTRG) in every MC record is that event's class, and `cdcstat` bits 0 to 9, `vxdstat` and `crdstat` are its status
words. The spec now carries the cluster test (`mc_same_label_records_share_clusters`,
`mc_same_label_records_share_many_clusters`) and the unlinked-track test (`mc_unmatched_tracks_follow_label`).

### VXD dead regions: whole sectors in all three layers, set by the run

The PHCHRG word `vxdhit` holds one nibble per VXD layer in its low 16 bits (nibble k nonzero when layer k+1 has a hit;
the number of set bits equals `nhitv`, and the high 16 bits repeat the low ones in 99.5% of MC tracks and are mostly 0
in data).
For every MC track with p > 0.5 GeV and |cos theta| < 0.7, the hit pattern is mapped per layer, per 7.5 deg or
45 deg in phi, per z half, per run and per `vxdstat` value.

| `vxdstat` | runs | dead sectors (all three layers) | layer 1/2/3 hit fractions there |
|---|---|---|---|
| 0x2020, 0x2021, 0x2030, 0x2070 | 13, 1, 3, 6 | phi 270 to 315 deg, both halves | 0.01 to 0.03 |
| 0x0800, 0x0a00, 0x0c00 | 7, 6, 2 | south phi 0 to 45 deg and 90 to 135 deg | 0.01 to 0.05 |
| 0x8e08, 0x9e08, 0xff08 | 4, 1, 5 | north 0 to 45 deg, south 0 to 135 deg and 180 to 225 deg | 0.00 to 0.02 |
| 0 | 286 of 355 with 300+ tracks | none | median 0.78 to 0.84 per layer |
| 0 | 69 of 355 (runs 35102 to 35462) | south phi 90 to 135 deg | |

The dead unit is a 45 deg sector of one z half in all three layers at once, with edges at multiples of 45 deg (in some
layers one 7.5 deg bin wider). Every value maps to one dead-sector set in all its runs (for 0xff08, the two small runs have
no hits on any of 12 to 27 tracks per flagged sector). The dead sectors follow the run, not the value: in the 7 runs
with dead sectors that hold two values (0x8e08/0x9e08, 0x2020/0x2021, 0x2020/0x2070, 0x2030/0x2070, 0/0x0200,
0x0800/0x1c08, 0x0800/0x0a00) both values show the run's dead sectors, including the low-statistics ones (0x2030 S6:
0 of 10 tracks with hits, 0x0200 S2: 0 of 13). The value is also not a complete list: south phi 90 to 135 deg is dead
in all 69 runs from 35102 to 35462 with 300 or more tracks (one transition along run number) while `vxdstat` is 0.
The 1996 data show the same period: in south phi 90 to 135 deg the VXD-hit fraction is 0.055 in runs 35102 to 35462,
against 0.775 in the other sectors of the same runs and 0.765 in the same sector before run 35000. The value is
therefore a status word of the overlaid event that goes with the large dead regions of its period, not a dead-sector
bitmask. This answers the earlier question about the bit-to-region rule: there is none
to find in these files. The spec carries the per-layer death for 0x2020-type and 0x0800-type values and the dead south
sector with value 0.

### +66/+68 in data: integers, not flags, and not copies

Over all 623,903 data records:

- The frequent nonzero pairs (+66, +68) form integer sequences, (0x11, 6) to (0x15, 6) with counts 2,205 to 372, and
  (0x41, 0xa), (0x42, 0xa), (0x121, 0xa), (0x191, 0xa), plus small integers 1 to 9, 0x10 and 0x100 in +66 with +68 = 0,
  and (0, 0x8000). Read as STRGCHK flags, the CRIDWSM, KTAG and VXD mismatch bits of +66 would follow the pattern of a
  binary counter, which independent flags do not do.
- Every frequent pair is spread over all 65 files, with no run constancy (leave-one-out run mean r <= 0.04).
- No ordering between adjacent same-run records: +66, +68 and both I*4 combinations increase in 0.50 of pairs.
- The four bytes +66..+69 occur elsewhere in the same record (80 of 12,693) or the previous record (104) at the rate
  expected for patterns with two nonzero bytes, in no particular family.
- The only dependence found is a weak one on the CRID path: +68 = 0 with +66 nonzero in 0.143 of records with
  `crdstat` BRLOFF against 0.095 without (largest bit-level |r| = 0.07 with `crdstat` bits 0/13, shuffled maximum
  0.004). No class, trigger, multiplicity or period feature reaches |r| = 0.05.

This fits storage left over from earlier processing whose content depends weakly on which reconstruction path ran.
Both words stay unknown.

### +32/+36 without tracks

In the 103,889 data and 2,615 MC records without tracks, +32 is 0 in half
of the records, 0x80000000 in 5%, otherwise small integers or P0-space-like values. +36 is 0 or 1 in 61%, the F-float
1.0 in 1.6%. Neither equals any TOC count of the previous record more often than of a random record (for example
+36 = previous n_phchrg in 0.0145 against 0.0146), neither is a copy of other record bytes, and their largest
correlation with a count of their own record is Spearman -0.13 (+36 with E_raw). The labels stay plausible, and what
the writer computes for 1 to 63 tracks is still open.

### Disagreements between the template and the data (update)

- The template calls VXDSTAT a HEX*2 status with no bit list. The data show a code tied to dead VXD sectors that is
  not a sector bitmask and misses dead sectors (south phi 90 to 135 deg in runs 35102 to 35462).
- The other disagreements listed above stand.

### Open questions

- What +32/+36 record and why their writer stops at 64 tracks. What fills +0..+31.
- What the data +66/+68 integer pairs count.
- Which VXD readout condition `vxdstat` encodes. The archive has no VXD3 status bit list.
- The PHCRID and PHWIC tests need `n_phcrid` and `n_phwic` in the sample builder before the spec can carry them.

## Re-tests and final field table

Each field that carries content was re-tested three times independently, once on the holdout and twice with new
checks on the working raw files. No field was refuted. For `word_32`, `vxdstat` and `crdstat` (bits 4 and 8 only)
one of the three re-tests favoured a lower label, and every other field that carries content held in all three. The
labels are unchanged, except that `vxdstat` is plausible because the holdout cannot test it (below). The spec evidence strings now state the surviving evidence with its caveats. The
meanings and expectations were left as they were, so the corrections below still need to go into the spec text.

| Block | Offset | Type | Name | Meaning | Label | Evidence |
|---|---|---|---|---|---|---|
| PHEVCL | +0..+31 | 8 x u4 | `zero_00`..`zero_28` | Always 0, outside the 1996 template | unknown | Zero in all 854,933 working-file records (623,903 data, 231,030 MC) |
| PHEVCL | +32 | i4 | `word_32` | 0 whenever the event has charged tracks, unset storage without tracks | plausible | Exact count relation on all working-file records and on the holdout, but the written value is always 0, so the type is untested |
| PHEVCL | +36 | i4 | `word_36` | 12 with 1 to 63 charged tracks, 0 with 64 or more, unset storage without tracks, purpose unknown | plausible | 12 if and only if 1 <= n_phchrg <= 63 in 748,421 working and 57,646 holdout records (r = 1.000, null 0.001), and n_phchrg fits better than every other count |
| PHEVCL | +40 | bits32 | `evtclass` | Event-class bits with the template numbering. Data uses bits 6, 8, 14, 15, 17 to 19, 21, 23 to 25, 27 to 29. MC keeps the overlaid event's trigger-level bits and simulates only bit 23 (EIT) | confirmed | Hadronic bits r = 0.91 to 0.95 (null <= 0.024), and the Bhabha, mu-pair and track-energy bits agree with independent selections. The trigger-word implications are exact on the working and holdout files |
| PHEVCL | +44..+55 | 3 x u4 | `zero_44`..`zero_52` | Template THRUST(3) slot, never filled | unknown | Zero in all records, and no unit-norm float triple anywhere in the bank |
| PHEVCL | +56 | bits16 | `vxdstat` | MC-only VXD status code of the overlaid 1996 event, tied to dead VXD sectors. Neither a bitmask nor a complete list | plausible | Flagged sectors have hits on 0.00 to 0.05 of tracks in all three layers (0.78 to 0.84 with value 0), and the dead sectors follow the value run by run, against a run-order null. Not replicated on the holdout |
| PHEVCL | +58 | bits16 | `cdcstat` | MC only. Bits 0 to 9 mark CDC superlayers off (bit 0 innermost), bit 15 is VETO, bits 10 to 14 are unexplained | confirmed | nhit <= 80 - 8n holds with no exception in 228,415 MC records. Data events near an all-off label have no tracks in 0.79 of cases (holdout 0.98) against 0.07 (0.08) |
| PHEVCL | +60 | u2 | `zero_60` | Template KALSTAT slot, never filled | unknown | Zero in all records |
| PHEVCL | +62 | bits16 | `crdstat` | CRID status. Bits 0 BRLOFF, 12 MANGLED and 13 LOCRvsDC are physics-confirmed. Bits 1/5/6/9/10, 2, 4 and 8 carry template names only | confirmed | Barrel tracks have a PHCRID bank in 0.000 of cases with bit 0 against 0.746 without (within-run r = -0.77, permuted 0.003). MC copies the overlaid event's value in 100% of matched records |
| PHEVCL | +64 | u2 | `zero_64` | Template WICSTAT slot, never filled | unknown | Zero in all records |
| PHEVCL | +66 | u2 | `word_66` | Template CONDITI1 slot. 0 in MC, integer leftovers in data | unknown | Integer sequences together with +68, no run constancy, and no event dependence above \|r\| = 0.07 |
| PHEVCL | +68 | u2 | `word_68` | Template CONDITI2 slot, paired with +66 | unknown | Zero together with +66 (0.78 vs 0.03), and no dependence above \|r\| = 0.07 |
| PHEVCL | +70 | u2 | `word_70` | Alignment word of memo note 12, never written. A per-job leftover in data, arbitrary in MC | unknown | File-level in data (r = 0.92), and MC same-label agreement 0.13, the random rate |

Coverage is 72 of 72 bytes with no overlaps, and all 77 expectations still pass on the working sample after the edit.
The always-zero regions are +0..+31, +44..+55, +60..+61 and +64..+65. Zero by kind or condition: +32..+35 and +38..+39 whenever the track writer runs, +56..+59 in data, and +66..+69 in MC.

### Main objections from the re-tests

- **`evtclass` in MC.** The sentence "MC sets only bit 18 and bit 23" is wrong. MC also sets bits 6, 17, 19, 24 and 25
  (0.25% of working MC records, 100 holdout MC records). Whenever such a bit is set for a label, every record of that
  label carries it, and it equals the data event's bit in all 188 MC records whose label matches a data record. Bit 23
  agrees with the data in only 0.45 of them, because it is simulated. `mc_physics_bits_empty` masks only bits 0 to 15, so
  it cannot catch these bits. The meaning and that expectation need fixing in the next spec revision.
- **Template-only bit names.** The names of `evtclass` bits 17 (LUMBHA, which failed the forward-energy test), 19 (LASER),
  25 and 29 (TAUPAIR, TAUPAIR2, set in 69 to 77% of data with a median of 18 to 19 tracks) rest on the template and trigger
  coincidences only. Bit 6 (ECTAUS) measures energy concentration, not endcap taus. For `crdstat`, the bit 2 deficit
  comes from co-occurrence with bit 0 (0.776 vs 0.771 with bits 0/1/12/13 clear), and the 1/5/6/9/10 group never
  occurs without bit 0 or 13. Bit 4 leaves the endcap PHCRID rate unchanged in both z halves (+z 0.696 vs 0.695), and
  bit 8 is set everywhere. Swapping ECSOFF and ECNOFF fits the data equally well.
- **`vxdstat` on the holdout.** No holdout record carries a main value (the holdout MC covers runs 35118 to 35356), so the
  in-spec physics expectations fail or are undefined there, and the dead-sector mapping has not been replicated outside
  the working files. The label is therefore plausible, not confirmed, although the working-file run-by-run test is strong: sector death switches in lockstep
  with the value in interleaved runs (run-level r = -0.83, -0.21 with the value sequence shifted by three runs). A confirmed
  label would need a test on MC from runs 33334 to 33450 or 35476 to 35482 outside the working files. Smaller
  points: u2 (an enumerated code) fits the word better than bits16, and three low-statistics two-value runs (33447,
  35462, 35476) do not show the run's dead sectors under both values.
- **`word_32`.** A written value of 0 reads the same under every 4-byte type, and the count relation is the writer
  condition that `word_36` already carries. One re-test favoured unknown. The label stays plausible because the
  relation is exact and data-derived, but it says only "zero when tracks exist".
- **`word_36`.** I*4 12 cannot be told apart from I*2 12 at +36 followed by I*2 0 at +38. The boundary at 64 tracks
  rests on 8 records and is absent from the holdout.
- **`cdcstat`.** Bit 15 is not independent per event (r = -0.48 with MC trigger bit 18, -0.16 with E_raw). Its only
  support as a per-event draw is the negative same-label test, and the in-spec veto expectation is underpowered on the
  holdout (4 records with label partners, 5 needed). Bits 10 to 14 leave the nhit cap at 80, so they are not superlayer
  bits, and 0x3fc and 0xff keep tracks although they mark 8 superlayers off.
- **`crdstat` expectations.** `crdstat_bit12_many_clusters` fails on the holdout (r = 0.264 < 0.35), so "busy events"
  is qualitative. The three `*_mc_copies_data_run` expectations are undefined there because the holdout has no data in
  its MC runs. Cross-sample, the run copy gives r = 1.000 for bit 2 but 0.59 to 0.60 for bits 0, 4 and 13.

### Open questions, most valuable first

1. Replicate the `vxdstat` dead-sector mapping on MC files that cover runs 33334 to 33450 or 35476 to 35482 and are not in
   the working set. This is the only confirmed label without an out-of-sample physics check.
2. Test the template-only `evtclass` names that users would select on: bit 17 against the luminosity monitor or very
   forward energy, and bits 25 and 29 against a tau-pair selection. Fix the MC sentence and widen
   `mc_physics_bits_empty` to every bit except 18, 23 and the overlay copies.
3. Find a test that separates `crdstat` bits 2, 4 and 8 and the calibration group from bits 0 and 13, for example
   Cherenkov angle resolution in runs with bit 2 alone, and settle whether bit 4 is south or north.
4. What `cdcstat` bit 15 marks, given its anticorrelation with MC trigger bit 18, and what bits 10 to 14 and the
   8-superlayer patterns 0x3fc and 0xff mean.
5. What `word_36` = 12 records and why its writer stops at 64 tracks. A 64-entry track array in the classification
   routine is a candidate. What fills +0..+31, if anything.
6. Move the PHCRID and PHWIC tests into the spec once the sample carries the counts and
   the track-to-PHCRID link they need.
7. What the data integer pairs at +66/+68 count. They have the lowest value, because no event dependence was found.
