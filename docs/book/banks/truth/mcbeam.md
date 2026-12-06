---
title: MCBEAM
summary: The generated beams and their helicity, one bank per MC record.
---

MCBEAM holds the generated beams, in one 76-byte bank per MC record: the label `XBEAM`, the
generated interaction point, the four-momentum of the colliding system and its invariant
mass, the two beam four-momenta and the helicity, +1 or -1.

The helicity follows the sign convention of the polarization in [PHBM](../event/phbm.md),
which in MC equals it. The data cannot say which beam is the electron, since reversing the
beam direction and the helicity gives the same events, so the fields are named beam 1 and
beam 2. The longitudinal momenta in MCBEAM have the opposite sign to the total momentum of
the generated final state in the detector frame, a convention the data do not explain. The
reader skips the label and the words that are always zero and returns the others.

![Byte map of MCBEAM, 76 bytes.](../../figures/bank-mcbeam.svg)

<!-- generated:bank MCBEAM -->
| # | Offset | Type | Field | Python | Meaning | Basis |
|---|---|---|---|---|---|---|
| 1 | +0 | 8 characters | `name` | not read | entry label, always 'XBEAM ' | plausible |
| 2 | +8 | VAX F float | `ip_x` | `ip_x` | generated interaction point x (cm, detector frame) | confirmed |
| 3 | +12 | VAX F float | `ip_y` | `ip_y` | generated interaction point y (cm, detector frame) | confirmed |
| 4 | +16 | VAX F float | `ip_z` | `ip_z` | generated interaction point z (cm, detector frame) | confirmed |
| 5 | +20 | VAX F float | `px_total` | not read | x momentum of the e+e- system (GeV), always 0 | plausible |
| 6 | +24 | VAX F float | `py_total` | not read | y momentum of the e+e- system (GeV), always 0 | plausible |
| 7 | +28 | VAX F float | `pz_total` | `pz_total` | z momentum of the e+e- system (GeV), beam1_pz + beam2_pz, in MCBEAM's z convention | confirmed |
| 8 | +32 | VAX F float | `e_total` | `e_total` | energy of the e+e- system (GeV), E1 + E2 | confirmed |
| 9 | +36 | VAX F float | `ecm` | `ecm` | generated centre-of-mass energy sqrt(s) (GeV) | confirmed |
| 10 | +40 | VAX F float | `beam1_px` | not read | beam 1 x momentum (GeV), always 0 | plausible |
| 11 | +44 | VAX F float | `beam1_py` | not read | beam 1 y momentum (GeV), always 0 | plausible |
| 12 | +48 | VAX F float | `beam1_pz` | `beam1_pz` | beam 1 z momentum in MCBEAM components (GeV), = -beam1_e (along -z in MCBEAM's own convention) | plausible |
| 13 | +52 | VAX F float | `beam1_e` | `beam1_e` | beam 1 energy (GeV); by momentum conservation in the generated final state, the energy of the beam moving along +z in the detector frame | confirmed |
| 14 | +56 | VAX F float | `beam2_px` | not read | beam 2 x momentum (GeV), always 0 | plausible |
| 15 | +60 | VAX F float | `beam2_py` | not read | beam 2 y momentum (GeV), always 0 | plausible |
| 16 | +64 | VAX F float | `beam2_pz` | `beam2_pz` | beam 2 z momentum in MCBEAM components (GeV), = +beam2_e (along +z in MCBEAM's own convention) | plausible |
| 17 | +68 | VAX F float | `beam2_e` | `beam2_e` | beam 2 energy (GeV); by momentum conservation in the generated final state, the energy of the beam moving along -z in the detector frame | confirmed |
| 18 | +72 | VAX F float | `helicity` | `helicity` | generated electron-beam helicity, -1 = left-handed, +1 = right-handed (fully polarized) | confirmed |

Table: Fields of MCBEAM.

Caveats:

- `pz_total`: Whether MCBEAM's momenta use a z-reversed generator frame or the generator applied the boost with the opposite sign cannot be told from the data.

<!-- /generated:bank MCBEAM -->

<!-- generated:evidence MCBEAM -->
??? note "Evidence for each field"
    - `name`, plausible: constant 'XBEAM ' in all 231030 TOC v4.0 MC records, all 44891 TOC v3.0 records of qf2144 and all 29918 MCBEAM records of the holdout MC file; reading it as two hollerith words or as integers gives the same constant; a constant string admits no physics check, so the label rests on constancy
    - `ip_x`, confirmed: bit-identical to MCHEAD ipx in every working and holdout entry; the per-event fit of the PHCHRG impact parameters along the best-constrained direction follows it, r=0.439 vs null 0.021 (holdout 0.436 vs 0.004); independently, d0 of tracks with \|sin phi\| > 0.95 gives r=+0.250 with ip_x, -0.003 with ip_y (slope 0.81); x/y swap (r=-0.015), sign flip (r=-0.439), IEEE, i4 and 2-byte-shift readings are refuted, and the slope of 0.80 cm per cm fixes the unit
    - `ip_y`, confirmed: bit-identical to MCHEAD ipy; the track impact-parameter fit follows it, r=0.465 vs null 0.000 (holdout 0.480 vs -0.054); independently, d0 of tracks with \|cos phi\| > 0.95 gives r=+0.262 with ip_y, 0.000 with ip_x; joint per-track slopes 0.805 (x) and 0.815 (y), crossed x&lt;->y prediction r=-0.009
    - `ip_z`, confirmed: bit-identical to MCHEAD ipz; mean -0.529, sigma 0.0701 = PHBM dpos_zz; the median helix z of the event's VXD tracks follows it, r=0.965 vs null -0.002 (residual MAD-sigma 12.9 um), without PHBM; MC PHBM pos_z at the true offset follows it, r=0.663 vs null -0.018 on the working sample, 0.986 on the holdout sample and 0.685 on the full holdout file (15 um residual MAD)
    - `px_total`, plausible: 0 in all TOC v4.0, TOC v3.0 and holdout MC records; the summed px of the MCPART primaries is below 7e-6 GeV in every entry; the name rests on the (px, py, pz, E) pattern of the three groups, and an unused word predicts the same values
    - `py_total`, plausible: 0 in all TOC v4.0, TOC v3.0 and holdout MC records; the summed py of the MCPART primaries is below 6e-6 GeV in every entry; same naming caveat as px_total
    - `pz_total`, confirmed. z momentum of the e+e- system in MCBEAM components (GeV), = beam1_pz + beam2_pz = E2 - E1; the generated final state carries -pz_total in the detector frame: = beam1_pz + beam2_pz in every working, TOC v3.0 and holdout record; the MCPART primaries (q, qbar, ISR photons) sum to pz = -pz_total within 6.7e-6 GeV in all 12000 sample entries (corr -1.0000, per-event values up to 0.4 GeV, a shuffle fails), and mcpart_total_pz_opposite passes on the holdout; the same-sign reading fails
    - `e_total`, confirmed: = beam1_e + beam2_e to 1e-5 in every record; equals the summed MCPART primary energy with rms 0.01 MeV in all 12000 entries (energy conservation against a separate bank, also on the holdout); swapping +32 and +36 is refuted: E_fs - (+32) has slope -0.002 on pz^2/2E, E_fs - (+36) slope 0.998
    - `ecm`, confirmed: = sqrt(e_total^2 - pz_total^2) in every record; equals the invariant mass of the MCPART primaries to 0.02 MeV (r=1.0000, shuffled -0.003), which separates it from e_total by pz^2/2E; MC PHBM ecm at the true offset is this value smeared by 0.05 GeV (r=0.906 vs null 0.008, holdout 0.903, every entry within 4 decm), a consistency check only
    - `beam1_px`, plausible: 0 in every working, TOC v3.0 and holdout record; E = \|pz\| bit for bit at 45.6 GeV, so an on-shell beam has pT below about 13 MeV; a reserved word fits equally
    - `beam1_py`, plausible: 0 in every working, TOC v3.0 and holdout record; same reasoning as beam1_px
    - `beam1_pz`, plausible: bit-identical to -beam1_e in all 231030 + 44891 records and in all 29918 holdout MC records; beyond the identity its only content is the sign, which no check fixes as a detector direction: data A_LR and jet charge put the e- along -z, as this sign does, while MCPART momentum balance gives beam1_e to the beam moving along +z
    - `beam1_e`, confirmed: E1 = (E_fs + pz_fs)/2 of the MCPART primaries reproduces it to 0.01 MeV in all 12000 entries (100% within 2 MeV, 1.7% shuffled; assigning E1 to +68 leaves 102 MeV rms); mean 45.640, rms 0.072, \|corr\| &lt; 0.005 with beam2_e, IP and helicity, the same on the full holdout file; caveat: under the data helicity convention the electron of the simulated event carries beam2_e
    - `beam2_px`, plausible: 0 in every working, TOC v3.0 and holdout record; same reasoning as beam1_px
    - `beam2_py`, plausible: 0 in every working, TOC v3.0 and holdout record; same reasoning as beam1_px
    - `beam2_pz`, plausible: bit-identical to +beam2_e in all working, TOC v3.0 and holdout records; its sign has no detector-frame check, for the same reason as beam1_pz
    - `beam2_e`, confirmed: E2 = (E_fs - pz_fs)/2 of the MCPART primaries matches it to 0.01 MeV (100% within 2 MeV, 1.8% shuffled; the crossed assignment leaves 102 MeV rms); mean 45.640, rms 0.072 (holdout 45.6399, 0.0723); under the data helicity convention it is the electron energy
    - `helicity`, confirmed: exactly +-1 as f4 and drawn 50/50 (115602/115428 working, 14948/14970 holdout); equals MC PHBM pol in every record; primary-quark A_FB(+z) -0.632/+0.623 for h=-1/+1 (null 0.013; holdout -0.623/+0.609), per flavour 0.48-0.50 up-type and 0.66-0.71 down-type = (3/4)A_f at \|P\|=1; reconstructed hemisphere jet charge &lt;-h (QF-QB) tz> = +0.301+-0.026 (11.7 sigma, shuffled +0.013), with the sign of the quark charge in every flavour and the same sign as data with h=sign(pol) in four cut sets and on the holdout; caveat: '-1 = left-handed' holds relative to the data geometry and the PHBM pol convention, not for the generator's internal e- direction

<!-- /generated:evidence MCBEAM -->
