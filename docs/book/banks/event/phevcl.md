---
title: PHEVCL
summary: Event class and detector status, one 72-byte bank per record.
references:
  junk1995compress: "T. Junk, *The Compressed MiniDST*, SLD web documentation (December 1995), [web.archive.org copy](https://web.archive.org/web/20000417071834/http://www-sld.slac.stanford.edu:80/sldwww/compress.html)."
  duboisp1p2: "R. Dubois, *Pass1 & Pass2 Processing of Data*, SLD web documentation, [web.archive.org copy](https://web.archive.org/web/20000419221751/http://www-sld.slac.stanford.edu:80/sldwww/p1p2.html)."
---

PHEVCL classifies the event and records the state of the detector, in one 72-byte bank per
record. The 30-byte block of the 1996 template sits at +40: the event-class bit word, a
slot for the thrust axis, status words for the vertex detector, the drift chamber, the
calorimeter, the CRID and the muon system, and two condition words.

The 40 bytes before that block lie outside the template. The words that are always zero
are zero in all 919,189 readable records, and the thrust slot is among them, so PHEVCL
carries no thrust axis. The reader skips the words that are always zero and returns the
others.

![Byte map of PHEVCL, 72 bytes.](../../figures/bank-phevcl.svg)

<!-- generated:bank PHEVCL -->
| # | Offset | Type | Field | Python | Meaning | Basis |
|---|---|---|---|---|---|---|
| 1 | +0 | uint32 | `zero_00` | not read | always 0 (unfilled slot or padding; not in the 1996 template) | unknown |
| 2 | +4 | uint32 | `zero_04` | not read | always 0 (unfilled slot or padding; not in the 1996 template) | unknown |
| 3 | +8 | uint32 | `zero_08` | not read | always 0 (unfilled slot or padding; not in the 1996 template) | unknown |
| 4 | +12 | uint32 | `zero_12` | not read | always 0 (unfilled slot or padding; not in the 1996 template) | unknown |
| 5 | +16 | uint32 | `zero_16` | not read | always 0 (unfilled slot or padding; not in the 1996 template) | unknown |
| 6 | +20 | uint32 | `zero_20` | not read | always 0 (unfilled slot or padding; not in the 1996 template) | unknown |
| 7 | +24 | uint32 | `zero_24` | not read | always 0 (unfilled slot or padding; not in the 1996 template) | unknown |
| 8 | +28 | uint32 | `zero_28` | not read | always 0 (unfilled slot or padding; not in the 1996 template) | unknown |
| 9 | +32 | int32 | `word_32` | `word_32` | 0 whenever the event has 1 to 63 charged tracks, and 0 with 64 or more; unset storage without tracks (not in the 1996 template) | plausible |
| 10 | +36 | int32 | `word_36` | `word_36` | 12 with 1 to 63 charged tracks, 0 with 64 or more; leftover storage without tracks; purpose unknown | plausible |
| 11 | +40 | 32 bits | `evtclass` | `evtclass` | event-class bits in the 1996 template numbering: the results of the PASS1 and PASS2 filters, calibration streams included | confirmed |
| 12 | +44 | uint32 | `zero_44` | not read | always 0; template THRUST(3) x slot, never filled (no stored thrust axis) | unknown |
| 13 | +48 | uint32 | `zero_48` | not read | always 0; template THRUST(3) y slot, never filled | unknown |
| 14 | +52 | uint32 | `zero_52` | not read | always 0; template THRUST(3) z slot, never filled | unknown |
| 15 | +56 | 16 bits | `vxdstat` | `vxdstat` | VXD status code, MC only (0 in data), that of the overlaid random-trigger event | plausible |
| 16 | +58 | 16 bits | `cdcstat` | `cdcstat` | CDC status, MC only (0 in data): bits 0-9 one per superlayer that is off, bit 15 VETO | confirmed |
| 17 | +60 | uint16 | `zero_60` | not read | always 0; template KALSTAT slot, never filled | unknown |
| 18 | +62 | 16 bits | `crdstat` | `crdstat` | CRID status (template CRDSTAT): bit 0 BRLOFF, barrel high voltage low; the other bit names come from the template | confirmed |
| 19 | +64 | uint16 | `zero_64` | not read | always 0; template WICSTAT slot, never filled | unknown |
| 20 | +66 | uint16 | `word_66` | `word_66` | template CONDITI1 slot (STRGCHK conditions); 0 in MC; in data the content does not behave as condition flags | unknown |
| 21 | +68 | uint16 | `word_68` | `word_68` | template CONDITI2 slot (STRGCHK conditions); 0 in MC; in data the content does not behave as condition flags | unknown |
| 22 | +70 | uint16 | `word_70` | `word_70` | alignment word after the template block (memo note 12), never written: leftover content | unknown |

Table: Fields of PHEVCL.

Caveats:

- `word_32`: Only zeros are written, so the type is untested, and the relation repeats the condition of word_36.
- `word_36`: A 32-bit 12 cannot be told from a 16-bit 12 followed by a 16-bit 0.
- `evtclass`: MC simulates only bit 23; bit 18 and the rare other bits come from the overlaid random-trigger event.
- `vxdstat`: Its main values go with VXD sectors dead in all three layers, but it is not a dead-sector bit mask, the rule from bits to sectors is unknown, and the mapping has no check on the holdout. The template gives only the name.
- `crdstat`: Bit 12 failed its check on the holdout, and ECSOFF and ECNOFF could be swapped. Bits 1, 5, 6, 9 and 10 are always set together.

<!-- /generated:bank PHEVCL -->

## Event class {: #evtclass }

The word `evtclass` records the results of the PASS1 and PASS2 filters, which selected
physics events and separated calibration streams such as random triggers, laser records and
track triggers [@duboisp1p2]. Recorded data use the bits below; the others, among them the
template's classes MUMU, TAUTAU and QQ, are never set. The last column says what supports
the name: a physics selection independent of the bit, a trigger bit of
[IEVENTH](../../format/records.md#ieventh) that the bit follows, or the template alone.

| Bit | Name | Template meaning | In the data | Name supported by |
|---|---|---|---|---|
| 6 | ECTAUS | endcap tau filter, PASS1 | energy within 10 degrees of the axis of the hardest cluster; not an endcap selection | physics check |
| 8 | EE | e+e- candidate | Bhabha-like: at most 3 tracks, raw energy at least 35 GeV, electromagnetic | physics check |
| 14 | TAKAL2 | A_LR tracking filter, PASS2 | hadronic selection; implies bit 23 | physics check |
| 15 | TRKHAD2 | tracking hadron filter, PASS2 | hadronic selection on charged tracks | physics check |
| 17 | LUMBHA | luminosity Bhabha | implies trigger bit 3; central detector mostly empty | trigger bit |
| 18 | RNDMTRG | random trigger | trigger bit 0 in data; set in every MC record by the overlay | trigger bit |
| 19 | LASER | CDC laser record | trigger bit 25 | trigger bit |
| 21 | TRK | track trigger | trigger bit 4 alone among bits 0 to 7; low-energy tracks | trigger bit |
| 23 | EIT | LAC energy trigger, PASS1 | raw calorimeter energy at least 20 GeV; always with trigger bit 2; simulated in MC | physics check |
| 24 | MUPAIR | mu-pair filter, PASS1 | mu-pair-like with WIC tracks; also accepts cosmic rays | physics check |
| 25 | TAUPAIR | tau-pair filter, PASS1 | a charged track above 1 GeV | template only |
| 27 | EIT2 | LAC energy trigger, PASS2 | hadronic selection; implies bit 23 | physics check |
| 28 | MUPAIR2 | mu-pair filter, PASS2 | two tracks from the IP; implies bit 24 | physics check |
| 29 | TAUPAIR2 | tau-pair filter, PASS2 | implies bit 25, and the charged momentum plus cluster energy exceeds 10 GeV | template only |

Table: The bits of `evtclass` set in recorded data. Bits 0 to 5, 7, 9 to 13, 16, 20, 22, 26, 30 and 31 are never set.

The hadronic filter bits 14, 15 and 27 follow an independent hadronic selection with a
correlation of about 0.93. The PASS1 muon-pair bit 24 also accepts cosmic rays, which the
vertex cut of bit 28 removes. Bit 6 measures how concentrated the energy is, so its
template name, for tau pairs in the endcaps, misleads.

## Detector status {: #status }

The status words differ between data and MC. In recorded data the vertex-detector and
drift-chamber words are always zero, and the CRID word marks in bit 0 a barrel whose high
voltage was low, in which case barrel tracks have no PHCRID entry. In MC the three words are
filled. Every MC record carries the raw data of a 1996 random-trigger event, and the words,
except drift-chamber bit 15, describe that event, not the simulated Z decay: the
vertex-detector word, drift-chamber bits 0 to 14 and the CRID word are identical in all
records that share an overlay label ([MC records](../../format/mc-records.md#overlay)). Bit
18 of `evtclass`, the random trigger, is set in every MC record for the same reason.

| Word | Bit | Name | Template meaning | In the data |
|---|---|---|---|---|
| `cdcstat` | 0-9 | CDCHV0-CDCHV9 | high voltage of superlayer n is off | each set bit removes one 8-layer superlayer, bit 0 the innermost |
| `cdcstat` | 15 | VETO | CDC would not have been read out | set per simulated record |
| `crdstat` | 0 | BRLOFF | barrel high voltage is low | barrel tracks then have no PHCRID entry |
| `crdstat` | 1 | NOVCALB | no barrel velocity calibration | always set with bits 5, 6, 9 and 10 |
| `crdstat` | 2 | XVCALB | poor barrel velocity calibration | its PHCRID deficit comes from co-occurrence with bit 0 |
| `crdstat` | 4 | ECSOFF | south endcap high voltage is low | endcap PHCRID rate unchanged |
| `crdstat` | 5 | NOVCALES | no south endcap velocity calibration | always set with bits 1, 6, 9 and 10 |
| `crdstat` | 6 | XVCALES | poor south endcap velocity calibration | always set with bits 1, 5, 9 and 10 |
| `crdstat` | 8 | ECNOFF | north endcap high voltage is low | set in every record |
| `crdstat` | 9 | NOVCALEN | no north endcap velocity calibration | always set with bits 1, 5, 6 and 10 |
| `crdstat` | 10 | XVCALEN | poor north endcap velocity calibration | always set with bits 1, 5, 6 and 9 |
| `crdstat` | 12 | MANGLED | CRID raw data mangled or truncated | set per event, more often in busy events |
| `crdstat` | 13 | LOCRvsDC | CRID data size suspiciously low against the drift chamber's | set together with bit 0 |

Table: Bits of the drift-chamber and CRID status words. Only `crdstat` bit 0 is supported by a physics check; the other names come from the template. `crdstat` bits 3, 7, 11, 14 and 15 are never set.

The vertex-detector word is a code, not a bit mask. Its main values go with VXD sectors
dead in all three layers, but the rule from code to sectors is unknown.

## Open questions {: #open }

1. **`word_32` and `word_36`.** They hold (0, 12) when the event has 1 to 63 tracks and
   (0, 0) with 64 to 114 tracks, a case seen in only 8 records. Without tracks they hold
   leftover storage, for example (0x93c908, 0x906c3c).
2. **Data words +66 and +68**, the template's condition words. They are nonzero in 64% of
   data records and take about 270,000 different pairs of values. Even the most frequent
   pairs are rare: (0x1, 0) occurs in 3,480 and (0, 0x8000) in 3,156 of the 401,770
   nonzero records. The frequent pairs form integer sequences, such as (0x11, 6) to
   (0x15, 6), not patterns of independent flags, and they depend on nothing in the event
   beyond a weak link to the CRID status word (correlation at most 0.07). They read as
   storage left over from earlier processing. In MC they are zero.
3. **Data word +70**, the extra word that note 12 of the compressed-format memo mentions
   [@junk1995compress]. It is almost constant within a file and changes between files of
   one production job: in one 1997 job it is 0 in 95% of the first file's records and 0xF1
   in 91 to 94% of the records of the other four files. That fits a value left over from
   earlier processing in each job, not one written for the event. In MC it varies from
   record to record.
4. **Drift-chamber bits 10 to 14**, which have no template names. They are set in 39 MC
   records, 4 or 5 records for each of 8 overlay labels, with one value per label. Seven of
   the labels are busy events, with 130 to 374 clusters against a median of 52 in MC, and
   the five records of the eighth, with the vertex-detector status 0xffff, have no clusters
   at all. The bits thus mark an abnormal random-trigger event, but what each bit means is
   unknown.
5. **Drift-chamber bit 15**, VETO in the template. Unlike bits 0 to 14 it varies among
   records that share an overlay label, so it appears to be set per simulated record, by a
   condition that is not known. It is anticorrelated with MC trigger bit 18
   (r = -0.48).

!!! tip "Using PHEVCL"
    - Select events with the checked `evtclass` bits: 14, 15 and 27 for hadronic events,
      8 for Bhabha scattering and 28 for muon pairs (bit 24, its PASS1 parent, also accepts
      cosmic rays).
    - Treat the words of unknown meaning as raw integers.
    - Compute the thrust axis from the tracks and clusters, since PHEVCL holds none.
    - In MC, read the status words, except drift-chamber bit 15, as conditions of the
      overlaid random-trigger event, not of the simulated one.

<!-- generated:evidence PHEVCL -->
??? note "Evidence for each field"
    - `zero_00`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); zero_00_31 passes at 1.0; the 1996 template does not describe +0..+31
    - `zero_04`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); zero_00_31 passes at 1.0; the 1996 template does not describe +0..+31
    - `zero_08`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); zero_00_31 passes at 1.0; the 1996 template does not describe +0..+31
    - `zero_12`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); zero_00_31 passes at 1.0; the 1996 template does not describe +0..+31
    - `zero_16`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); zero_00_31 passes at 1.0; the 1996 template does not describe +0..+31
    - `zero_20`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); zero_00_31 passes at 1.0; the 1996 template does not describe +0..+31
    - `zero_24`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); zero_00_31 passes at 1.0; the 1996 template does not describe +0..+31
    - `zero_28`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); zero_00_31 passes at 1.0; the 1996 template does not describe +0..+31
    - `word_32`, plausible: count relation, exact on all 854,933 working-file records: 0 in all 748,429 records with n_phchrg >= 1 (including the 8 with 64-114 tracks), nonzero in 50.4% of the 106,504 no-track records and never with tracks. Holdout full files (64,256 records): 0 in all 57,646 records with 1-63 tracks; without tracks 0 in 0.50 (data) and 0.60 (MC), 0x80000000 in 0.05 and 0.09; no holdout record has 64+ tracks. The no-track content is not a copy of other bytes of the same or the previous record, not a TOC count of the previous record, and has \|Spearman r\| &lt;= 0.06 with its own record's counts. Caveat (unknown is also defensible): the written value is always 0, so the type is untested and the relation is the writer condition that word_36 already carries; read the word only as 'zero when tracks exist'
    - `word_36`, plausible. 12 when the event has 1 to 63 charged tracks (purpose unknown), 0 with 64 or more; unset storage without tracks (not in the 1996 template). The writer runs only for 1 &lt;= n_phchrg &lt;= 63: 12 in all 748,421 working-file records with 1-63 tracks and 0 in all 8 with 64-114 tracks (6 data, 2 MC); working sample r = 1.000 (null 0.001); holdout full files 12 in all 57,646 records with 1-63 tracks and in 2 of 6,610 without, r = 1.000 (shuffled -0.008). The cut is on n_phchrg: agreement 0.9999, against 0.959 with n_phkchrg and 0.50-0.91 with n_phpsum, n_phklus, n_phcrid, n_phvxov; all 9 records with 55-63 tracks give 12 and every record with 64+ gives 0. Without tracks it is 0 or 1 in 61% and the F-float 1.0 in 1.6%, and equals the previous record's n_phchrg no more often than a random record's (0.0145 vs 0.0146). Caveats: I\*4 12 cannot be told apart from I\*2 12 at +36 followed by I\*2 0 at +38, so the type stays open; the 64-track boundary rests on 8 records and is absent from the holdout
    - `evtclass`, confirmed. event-class bits, one VAX longword with the 1996 template numbering. Data: 6 ECTAUS (energy concentrated within 10 deg of the hardest-cluster axis); 8 EE (Bhabha: &lt;=3 tracks, E_raw >= 35 GeV, EM-like); 14 TAKAL2 (A_LR filter: EIT plus tracks); 15 TRKHAD2 (tracking hadron filter); 17 LUMBHA (trigger bit 3, central detector mostly empty); 18 RNDMTRG (= trigger bit 0, quiet events); 19 LASER (= trigger bit 25); 21 TRK track trigger (only trigger bit 4, low-energy tracks); 23 EIT (Pass-1 LAC energy, E_raw >= 20 GeV); 24 MUPAIR (Pass-1 mu pair, WIC tracks; also fires on cosmic rays); 25 TAUPAIR (Pass-1, a track with p > 1 GeV); 27 EIT2 (Pass-2 of 23, hadronic); 28 MUPAIR2 (Pass-2 of 24: two tracks from the IP, mu+mu-); 29 TAUPAIR2 (Pass-2 of 25, sum p_trk + E_clus > 10 GeV). Never set: 0-5, 7, 9-13, 16, 20, 22, 26, 30, 31. MC: bit 18 in every record, because each MC record overlays a 1996 data random-trigger event whose (run, event) label it carries (the overlaid event's own RNDMTRG flag); bit 23 is the simulated EIT (98.8%); bits 6/17/19/24/25 appear in 0.25% of MC records, copied from the overlaid data event: physics checks beat the shuffled null on the working and holdout samples: bits 14/15/27 vs (n_phchrg >= 7 and PHPSUM sum\|p\| >= 30) r = 0.93/0.93/0.91 (holdout 0.94/0.93/0.91, null &lt;= 0.024); an independent SLD-style hadronic selection (n_ch >= 7, charged E >= 20 GeV, \|cos theta_T\| &lt; 0.71) has them set in 0.986/0.993/0.978, against 0.057 for any of them in 2-6-track events; bit 8 vs (EM fraction > 0.9, E_raw > 35) r = 0.82 (holdout 0.86), two back-to-back clusters above 10 GeV give 0.881 vs 0.0045; bit 28 vs two opposite p > 30 GeV tracks with E_raw &lt; 15 GeV 0.873 vs 0.007, within bit 24 vs two tracks from the beam r = 0.79-0.81, P(n_phwic >= 2) 0.743-0.755 vs 0.04; bit 25 vs a charged track above 1 GeV r = 0.84-0.85; bit 6 energy cone r = 0.70-0.71; bit 18 vs trigger bit 0 r = 0.98-1.000. Pass-2 => Pass-1, bits 14/23/27 => trigger 2, 17 => trigger 3 and 19 == trigger 25 hold on the working and holdout full files. A 2-byte shift, a half-word swap and swaps of 14/15 or 24,28 with 25,29 fit worse. MC overlay: same-label records share a median of 13 identical PHKLUS clusters against 0.04 (r = 0.98 working, 0.992 holdout), and labels match across samples only data events with bit 18 and trigger 0. Corrections to the meaning: MC also sets bits 6/17/19/24/25 (0.25% of working MC records, 100 holdout MC records), copied from the overlaid data event (188 of 188 matched records), so only bit 23 is simulated; mc_physics_bits_empty masks only bits 0-15 and misses them. The names of bits 17 LUMBHA, 19 LASER, 25 TAUPAIR and 29 TAUPAIR2 rest on the template and trigger coincidences only, and bit 6 measures energy concentration, not endcap taus
    - `zero_44`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); thrust_slot_44_55_zero passes at 1.0; no unit-norm float triple exists anywhere in the bank, so the thrust test has no candidate and no thrust axis is stored
    - `zero_48`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); thrust_slot_44_55_zero passes at 1.0; no unit-norm float triple exists anywhere in the bank, so the thrust test has no candidate and no thrust axis is stored
    - `zero_52`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); thrust_slot_44_55_zero passes at 1.0; no unit-norm float triple exists anywhere in the bank, so the thrust test has no candidate and no thrust axis is stored
    - `vxdstat`, plausible. VXD status code, MC only (0 in data): the value of the 1996 random-trigger event that the MC record overlays. The main values go with VXD sectors that are dead in all three layers at that time: 0x2020/0x2021/0x2030/0x2070 with phi 270-315 deg in both halves, 0x0800/0x0a00 with south phi 0-45 and 90-135 deg, 0x8e08/0x9e08/0xff08 with north 0-45 and south 0-135 and 180-225 deg. Not a dead-sector bitmask and not a complete list: the dead sectors follow the run while the value can change within it, bit 5 alone (0x0020) kills nothing, 0xff08 holds bit 13 but leaves phi 270-315 deg live, and south 90-135 deg is dead with value 0 in runs 35102-35462. 0xffff (all bits) lowers the VXD-hit fraction everywhere: Plausible, not confirmed: none of the dead-sector checks passes on the holdout, whose overlay runs lack the main values; only the same-label identity (r = 1.000) holds there. working MC, PHCHRG vxdhit (one nibble per layer): in flagged sectors each layer has hits on 0.00-0.05 of tracks with p > 0.5 GeV and \|cos theta\| &lt; 0.7, against a median of 0.78-0.84 with value 0, and each main value maps to one dead set in all its runs. A run-by-run test beats a run-order null: 0x8e08/0x9e08/0xff08 runs interleaved with value-0 runs are dead while the value-0 runs between them are live (0 of 7 dead), run-level r = -0.83 drops to -0.53/-0.31/-0.21 with the value sequence shifted by 1/2/3 runs, and 0x2020/0x2070 kill phi 270-315 deg only in their 18 runs (0 of 384 runs outside). +56 vs the fraction of tracks without VXD hits r = 0.19, against -0.004 for +58, so no swap with cdcstat. 0 in every data record; same-label agreement r = 1.000 (working and holdout). South 90-135 deg dead with value 0 in runs 35102-35462 holds in the working MC, in all 49 holdout MC runs and in 1996 data (VXD-hit fraction 0.055 vs 0.775). Caveats: the holdout has none of the main values (its MC covers runs 35118-35356), so the dead-sector mapping is not replicated outside the working files and the in-spec physics expectations fail or are undefined there; the bit-to-sector rule is unknown; 3 low-statistics two-value runs (33447, 35462, 35476) do not show both values with the run's dead sectors; the word behaves as an enumerated code (u2) more than as bits16; no data record has a nonzero value, so the value is produced in the MC and keyed to the overlay label
    - `cdcstat`, confirmed. CDC status, MC only (0 in data). Bits 0-9: one per drift-chamber superlayer marked off (template 'HV off'), taken from the 1996 random-trigger event that the MC record overlays. Bit 15 VETO: drawn per MC event. Bits 10-14 (not in the template) set in 39 of 231,030 MC records: same-label leave-one-out r = 1.000 (null -0.008), working and holdout; number of bits 0-9 set vs no tracks r = 0.94 (holdout 0.92 in-spec, 0.91 on the full file, null 0.026); 9 or more bits => no tracks in every MC record. In all 228,415 MC records with tracks every track has nhit &lt;= 80 - 8n (n = bits 0-9 set), and the median per-event maximum nhite is exactly 80 - 8n for n = 1-7, so each bit removes one 8-layer superlayer. Inner patterns 0x1/0x3/0x7/0xf lower the endcap/barrel track ratio from 0.264 to 0.203/0.131/0.016/0.005 while outer patterns keep 0.31, so bit 0 is the innermost superlayer. Data events with E_raw > 20 GeV within 100 events of an all-off label have no tracks in 0.786 of cases vs 0.067 with no bits (r = 0.575, null -0.002), and 0.979 vs 0.081 on holdout data (labels shifted by 3,000 events: 0.106). Phi-sector and +56-swap readings fail. Caveats: 0x3fc and 0xff (24 records) keep tracks and do not fit 8 superlayers off; bit 15 is not independent per event (r = -0.48 with MC trigger bit 18, -0.16 with E_raw) and its per-event reading rests only on the negative same-label test; bits 10-14 (39 records) leave the nhit cap at 80 and are not superlayer bits
    - `zero_60`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); kalstat_wicstat_slots_zero passes at 1.0
    - `crdstat`, confirmed. CRID status (template CRDSTAT): bit 0 BRLOFF (barrel HV low), bit 1 with 5, 6, 9, 10 the missing velocity calibrations (always set together), bit 2 XVCALB (poor barrel velocity calibration), bit 4 ECSOFF and bit 8 ECNOFF (endcap HV low; bit 8 always set), bit 12 MANGLED (per event, busy events), bit 13 LOCRvsDC (CRID data size low). Bits 3, 7, 11, 14, 15 never set. MC carries the value of the data event whose (run, event) label it reuses: PHCRID banks matched to PHCHRG tracks (tested outside the spec, since the sample lacks n_phcrid): barrel tracks have a PHCRID bank in 0.000 of cases with bit 0 vs 0.746 without (r = -0.77, null 0.00; holdout -0.761); within the 562 runs where bit 0 toggles 0.001 vs 0.741, demeaned r = -0.769 against 0.003 for a within-run permutation; bit 13 0.025 vs 0.727 over 719 runs; bit 12 0.000 vs 0.680 over 142 runs; MC bit 0 r = -0.83 (holdout -0.674). Bit 8 in every record, bits 3/7/11/14/15 never, and the 1/5/6/9/10 group exact, on working and holdout files. MC carries the overlaid data event's value: 100% of 47 holdout MC records on 10 labels and of 40 working MC records on 8 labels (random same-run data event 0.68-0.79). Caveats: only bits 0, 12 and 13 are physics-confirmed. The bit 2 deficit comes from co-occurrence with bit 0 (0.776 vs 0.771 with bits 0/1/12/13 clear), the 1/5/6/9/10 group never occurs without bit 0 or 13, bit 4 leaves the endcap PHCRID rate unchanged in both z halves, and bit 8 cannot be tested, so XVCALB, the calibration group, ECSOFF and ECNOFF are template names only (ECSOFF and ECNOFF could be swapped). crdstat_bit12_many_clusters fails on the holdout (r = 0.264), so 'busy events' is qualitative
    - `zero_64`, unknown: zero in all 854,933 records of the working raw files (623,903 data, 231,030 MC); kalstat_wicstat_slots_zero passes at 1.0
    - `word_66`, unknown. template CONDITI1 slot (STRGCHK conditions); 0 in MC; in data the content does not behave as condition flags (median 5-6 bits set, no relation to the event): 0 in every MC record. Data: the frequent nonzero (+66, +68) pairs form integer sequences, (0x11..0x15, 6) and (0x41/0x42/0x121/0x191, 0xa), spread over all 65 files with no run constancy (leave-one-out r &lt;= 0.04); adjacent same-run records increase in 0.50 of pairs; the bytes +66..+69 occur elsewhere in the same or the previous record only at chance rate; median 5-6 bits set, and template EVREPEAT/BCNOTINC set in 13%/11% of records although no event repeats. The only dependence is weak and on the CRID path (+68 = 0 with +66 nonzero in 0.143 of records with BRLOFF vs 0.095, \|r\| &lt;= 0.07, shuffled max 0.004); no class, trigger or multiplicity feature reaches \|r\| = 0.05
    - `word_68`, unknown: 0 in every MC record; zero together with word_66 (P(word_66 = 0 \| word_68 = 0) = 0.78 vs 0.03); forms the data integer pairs described under word_66; equal to the previous record's value no more often than to a random record's; largest bit-level \|r\| = 0.07 (bit 8 with crdstat bits 0/13, shuffled 0.004), nothing else reaches 0.05
    - `word_70`, unknown. alignment word after the template block (memo note 12), never written: data holds a file-level leftover (0 in the first output file .7b1 of each production job, one constant 0xF0-0xF8 in the job's later files, arbitrary in ~7%); MC arbitrary per event: data: vs leave-one-out file mean r = 0.92 (0 in the .7b1 file of each production job, one 0xF0-0xF8 constant in its later files, arbitrary in about 7%), equal to the previous record in 0.91 of adjacent pairs (random 0.18); MC: 51,584 distinct values, same-label records agree no more often than random pairs (0.13); the 30 B template block +40..+69 leaves exactly this I\*2 before the 4-byte boundary at +72

<!-- /generated:evidence PHEVCL -->
