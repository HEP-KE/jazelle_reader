---
title: Results
summary: How much of each decoded block is confirmed, the physics checks behind the labels, the words that are always zero, and the checks that fail on the holdout.
---

Every byte of the decoded blocks belongs to a labelled field, and most bytes are
confirmed by a physics check. The unknown bytes are almost all words that are always zero,
most of them in PHEVCL.

## Labels by block {: #labels }

<!-- generated:labels PHWMC PHKCHRG PHKMC1 PHBM PHEVCL MCBEAM GAP_WORD PHVXOV -->
| Block | Records | Bytes | confirmed | plausible | unknown |
|---|---|---|---|---|---|
| [PHWMC](../banks/truth/phwmc.md) header | MC | 20 | 2 (8 B) | 3 (12 B) | 0 |
| [PHWMC](../banks/truth/phwmc.md) pair | MC | 8 | 3 (8 B) | 0 | 0 |
| [PHKCHRG](../banks/reconstruction/phkchrg.md) pass 1 | data and MC | 16 | 5 (16 B) | 0 | 0 |
| [PHKCHRG](../banks/reconstruction/phkchrg.md) pass 2 | data and MC | 4 | 2 (4 B) | 0 | 0 |
| [PHKMC1](../banks/truth/phkmc1.md) pass 1 | MC | 20 | 6 (20 B) | 0 | 0 |
| [PHKMC1](../banks/truth/phkmc1.md) pass 2 | MC | 4 | 2 (4 B) | 0 | 0 |
| [PHBM](../banks/event/phbm.md) | data and MC | 60 | 11 (44 B) | 4 (16 B) | 0 |
| [PHEVCL](../banks/event/phevcl.md) | data and MC | 72 | 3 (8 B) | 3 (10 B) | 16 (54 B) |
| [MCBEAM](../banks/truth/mcbeam.md) | MC | 76 | 9 (36 B) | 9 (40 B) | 0 |
| [Gap word](../format/event-record.md) | data and MC | 4 | 0 | 1 (4 B) | 0 |
| [PHVXOV](../banks/reconstruction/phvxov.md) header | data and MC | 16 | 3 (12 B) | 1 (4 B) | 0 |
| [PHVXOV](../banks/reconstruction/phvxov.md) hit | data and MC | 80 | 16 (56 B) | 2 (8 B) | 4 (16 B) |
| All blocks |  | 380 | 62 (216 B) | 23 (94 B) | 20 (70 B) |

Table: Fields of the blocks decoded from the data, by label. A label column gives the number of fields and, in parentheses, their bytes.

<!-- /generated:labels -->

## Physics checks {: #checks }

A field is confirmed only by a check that the generator or the detector must satisfy
([labels](method.md#labels)). The table lists these checks for each bank, and the
evidence box on each bank page gives the measurements.

| Bank | Checks that confirm the readings |
|---|---|
| [PHBM](../banks/event/phbm.md) | $\sqrt{s}$ near 91 GeV with its error; the interaction point of a block of events, to which the tracks point; the signed polarization, whose sign reproduces the left-right asymmetry; the time to the polarimeter measurement, which follows the event clock |
| [MCBEAM](../banks/truth/mcbeam.md) | the generated interaction point, which the track impact parameters follow; beam energies equal to $(E \pm p_z)/2$ of the generated primaries, with the total energy equal to theirs and the total $p_z$ opposite; $\sqrt{s}$ equal to $2\sqrt{E_1 E_2}$ and to the mass of the primaries; a helicity of +1 or -1 that drives the forward-backward asymmetry of each quark flavour and the jet charge |
| [PHKMC1](../banks/truth/phkmc1.md) | entry points on the 48-sided barrel face of the calorimeter (apothem 192.7 cm) and on the endcap planes at $z = \pm 228.1$ cm; energies equal to the calorimeter contributions of MCPNT; charged particles displaced in azimuth as by a 0.61 T field |
| [PHVXOV](../banks/reconstruction/phvxov.md) | hits on three radii, 2.82, 3.83 and 4.83 cm, that match the CCD numbering; linked hits on the helix of their track, with a median z residual of $3\,\mu\mathrm{m}$ against 2.8 cm for shuffled links; an azimuthal residual that grows with the track curvature as a 0.60 T field predicts |
| [PHEVCL](../banks/event/phevcl.md) | event-class bits against independent hadronic, Bhabha and muon-pair selections and against trigger bits; the CRID status bit against the presence of CRID banks; the drift-chamber superlayer bits against the hits on tracks |
| [PHKCHRG](../banks/reconstruction/phkchrg.md) | the stored probability equal, for 62% of relations, to a $\chi^2$ probability for two degrees of freedom built from the pulls, the EM1 widths and a 10 mrad term; pulls closer to the EM1 sub-cluster than to the whole cluster; the PHPOINT track of each cluster is its most probable relation |
| [PHWMC](../banks/truth/phwmc.md) | pair hit counts that add up to the total in the header; contribution codes that separate a particle's own hits from those of its interaction products; the direction of the muon-system track against the momentum of the linked particle |

Table: The physics checks behind the confirmed fields of each bank decoded from the data.

## Words that are always zero {: #zero-words }

A word that is zero in every record has no testable meaning, so its label says only that
it is zero. Every such word was checked in all 919,189 readable records, with their
38,682,502 VXD hits, and every one is zero in every record:

- PHBM +24, +32, +36 and +56;
- MCBEAM +20, +24, +40, +44, +56 and +60;
- PHEVCL +0 to +31, +44 to +55, +60 and +64, in data also +56 to +59, and in MC also +66
  to +69;
- the [gap word](../format/event-record.md#gap-word);
- PHVXOV hit +36, +40, +48 and +64.

## The overlay {: #overlay }

One result concerns all MC banks at once. Each MC record is a simulated Z decay merged
with the raw data of a 1996 random-trigger event and reconstructed together, and it
carries that event's run and event numbers and detector status. This explains why MC
labels repeat, why bit 18 of the PHEVCL event class, the random trigger, is set in every
MC record, why the MC status words describe the overlaid event, and why most calorimeter
clusters without a truth link are copies of background clusters in other records
([MC records](../format/mc-records.md#overlay)).

## Checks that fail on the holdout {: #holdout }

The thresholds were not changed after the [holdout](method.md#samples) was opened. The
expectations below fail on its samples because they lack the content or the statistics,
not because a reading changes.

| Bank | Expectation | On the holdout | Reason |
|---|---|---|---|
| PHBM | `dpos_ratio_vs_event_track_geometry` | r = 0.096, threshold 0.1 (1,716 entries) | too few events; the block-refit ratio test gives 0.752 on the full holdout files |
| PHBM | `data_left_right_asymmetry` | $4.1\sigma$, threshold $5\sigma$ | too few events; the full holdout files give $A_{LR} = 0.153 \pm 0.009$ |
| PHEVCL | eight checks of `vxdstat` | fail | the holdout has none of the main values, so `vxdstat` stays plausible |
| PHEVCL | `crdstat_bit2_mc_copies_data_run` and the same for bits 4 and 13 | no entries | the holdout data runs are not among the overlaid runs |
| PHEVCL | `crdstat_bit12_many_clusters` | r = 0.264, threshold 0.35 | bit 12 keeps its template name only |
| PHEVCL | `mc_cdc_veto_does_not_follow_label` | 0 | the meaning of drift-chamber bit 15 is open |
| PHEVCL | `word_70_zero_in_first_job_file` | 0 | the word at +70 stays unknown |
| PHKCHRG | `one_tower_azimuthal_weight` | 23 relations, 50 needed | too few entries; 91% sit at the predicted value |
| PHWMC | `hadron_hits_rise_with_momentum` | r = 0.327 against a null of 0.095 (207 entries) | a single shuffle gives a noisy null at this size |

Table: Expectations that fail on the holdout, with the reason. The names are those of the expectations in the specs.
