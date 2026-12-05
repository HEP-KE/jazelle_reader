---
title: PHBM
summary: Centre-of-mass energy, interaction point and electron-beam polarization of the event, one bank per record.
references:
  sldresurrect: "HEP-KE, *sld-resurrect: modern reanalysis tooling for the SLAC Large Detector experiment*, version 0.2.0 (2026), [github.com/HEP-KE/sld-resurrect](https://github.com/HEP-KE/sld-resurrect)."
  cheng2026aiready: "C. L. Cheng, S. Corrodi, T. J. Hobbs, A. S. Mete and B. Nachman, *An AI-ready, polarized electron-positron collision dataset*, Mach. Learn.: Sci. Technol. **7** (2026) 050602, [doi:10.1088/2632-2153/aea5d7](https://doi.org/10.1088/2632-2153/aea5d7)."
---

PHBM holds the beam conditions of the event, in one 60-byte bank per record: the
centre-of-mass energy with its error, the interaction point with a packed error matrix, and
the signed polarization of the electron beam with its error and the age of the polarimeter
measurement it comes from.

In data the interaction point is the fitted IP of a block of consecutive events, an IP
block, and its z is the vertex of the event where one was found. The polarization is the
helicity of the electron beam times the magnitude the polarimeter measured, so it is
negative for a left-handed beam. The dataset paper derives the left-right asymmetry from
these fields [@cheng2026aiready]. In MC records `pol` is the generated helicity, +1 or -1,
the same as in [MCBEAM](../truth/mcbeam.md).

The reader reads the first 56 bytes and returns the interaction point and its error matrix
as the arrays `pos` and `dpos`.

!!! warning "MC PHBM in jazelle 0.4.0 and earlier"
    jazelle 0.4.0 and earlier do not read PHKMC1, which comes before PHBM in MC records, so
    they read the MC PHBM from the bytes where PHKMC1 begins and every MC value is wrong. Data
    PHBM is read correctly ([known issues](../../guide/known-issues.md#mc-phbm)).

![Byte map of PHBM, 60 bytes.](../../figures/bank-phbm.svg)

<!-- generated:bank PHBM -->
| # | Offset | Type | Field | Python | Meaning | Basis |
|---|---|---|---|---|---|---|
| 1 | +0 | VAX F float | `ecm` | `ecm` | centre-of-mass energy (GeV); -999 when not measured | confirmed |
| 2 | +4 | VAX F float | `decm` | `decm` | uncertainty or spread of ecm (GeV); -999 together with ecm | confirmed |
| 3 | +8 | VAX F float | `pos_x` | `pos[0]` | interaction point x (cm); MC: 0 | confirmed |
| 4 | +12 | VAX F float | `pos_y` | `pos[1]` | interaction point y (cm); MC: 0 | confirmed |
| 5 | +16 | VAX F float | `pos_z` | `pos[2]` | event vertex z (cm); the z centre of the IP block without an event vertex; MC fallback -0.53 | confirmed |
| 6 | +20 | VAX F float | `dpos_xx` | `dpos[0]` | statistical error (1 sigma, cm) of the IP-block fit in x, the xx entry of a lower-triangle packed 3x3 matrix of sigmas; MC: a fixed assigned value | confirmed |
| 7 | +24 | VAX F float | `dpos_xy` | `dpos[1]` | xy entry of the packed IP matrix, always 0 (no x-y correlation stored) | plausible |
| 8 | +28 | VAX F float | `dpos_yy` | `dpos[2]` | statistical error (1 sigma, cm) of the IP-block fit in y; MC: a fixed assigned value | confirmed |
| 9 | +32 | VAX F float | `dpos_xz` | `dpos[3]` | xz entry of the packed IP matrix, always 0 | plausible |
| 10 | +36 | VAX F float | `dpos_yz` | `dpos[4]` | yz entry of the packed IP matrix, always 0 | plausible |
| 11 | +40 | VAX F float | `dpos_zz` | `dpos[5]` | luminous-region length sigma_z of the IP block (cm), the error of the pos_z fallback | confirmed |
| 12 | +44 | VAX F float | `pol` | `pol` | signed electron-beam polarization, helicity x \|P\| (negative = left-handed); 0 when missing; MC: helicity +-1 | confirmed |
| 13 | +48 | VAX F float | `dpol` | `dpol` | uncertainty of the polarimeter measurement assigned to the event; 1 when pol is missing; MC: 0 | confirmed |
| 14 | +52 | VAX F float | `pol_dt` | `pol_dt` | days between the event and its polarimeter measurement; 999 when none; 0 for a fixed average polarization | confirmed |
| 15 | +56 | 32 bits | `reserved_56` | not read | unused word, always 0; no status word or helicity sign (BPOL) is filled here | plausible |

Table: Fields of PHBM.

Caveats:

- `pos_x`, `pos_y`: Shared by a block of consecutive events, an IP block. The C++ header says the IP comes from the SLC and the sld-resurrect analysis [@sldresurrect] cites beam-position monitors, but a refit of the block's VXD tracks reproduces it.
- `pos_z`: The C++ header and the sld-resurrect analysis treat pos_z as the IP z; the data show a per-event vertex z.
- `dpos_xx`, `dpos_yy`, `dpos_zz`: The C++ header calls dpos a symmetric error matrix; its diagonal holds sigmas, not variances.
- `pol`: The C++ header calls it the average polarization measured by the Compton polarimeter; the data show the event's helicity sign times the measured magnitude.
- `reserved_56`: The C++ header keeps commented-out status and bpol fields; neither is stored here.

<!-- /generated:bank PHBM -->

<!-- generated:evidence PHBM -->
??? note "Evidence for each field"
    - `ecm`, confirmed: validated anchor; VAX F (IEEE and i4 readings give garbage); data 90.2-92.1 GeV, -999 in 4.1% of the data sample entries and 3.9% of the full scan and of the holdout data, with decm; MC = MCBEAM ecm smeared by 0.05 GeV (r=0.906, holdout sample 0.903, full holdout file 0.907); in MC it cannot separate MCBEAM ecm from e_total, which differ by at most 0.9 MeV
    - `decm`, confirmed: validated anchor; -999 exactly with ecm in the working and full holdout data; MC constant 0.05 = rms(PHBM ecm - MCBEAM ecm) of 0.048 (holdout 0.0475), mean offset -0.013
    - `pos_x`, confirmed: validated anchor; PHCHRG helix points are the closest approach to (pos_x, pos_y) in 97% of entries (holdout 97.6%); a weighted refit of the IP block's VXD tracks reproduces it with MAD 1.4 um against 4.2 um with the next block's IP and 11.6 um with a random block (full holdout data, 595 blocks: 1.56/4.07/14.37 um); 0 in all MC entries
    - `pos_y`, confirmed: validated anchor; block refit MAD 1.4 um against 3.9 um next block and 14.5 um random block (holdout 1.67/4.40/19.20 um); an x/y swap would move the reference by about 0.16 cm; 0 in all MC entries
    - `pos_z`, confirmed. event vertex z (cm); without an event vertex (25% of data events) the z centre of the IP block; MC fallback -0.53 (the generated mean) in 1.2% of entries: validated anchor; per event in data (lag-1 r 0.00, holdout 0.013), following the median track z of the event (rank corr 0.911, null -0.009, median \|res\| 5 um); the value repeated in 25% of data events (26.5% holdout), events with fewer than 2 good VXD tracks, equals the median z of the block's other events (corr 0.969, holdout 0.986); MC follows MCHEAD/MCBEAM ip_z (r=0.663 vs null -0.015, full holdout file 0.685) with the fallback -0.53 in 1.2% of entries (holdout 0.72%)
    - `dpos_xx`, confirmed: IP-block refit: corr(log dpos_xx/dpos_yy, log sX/sY) = +0.763 vs null +0.009+-0.011 (10828 blocks; full holdout data +0.752 vs +0.009+-0.044), corr(log sX, log dpos_xx) 0.37 (holdout 0.333), median dpos_xx/sX 1.15; independently, corr(cos 2phi_T, log dpos_xx) = +0.042 (5.3 sigma) and the ratio +0.106 (12.4 sigma) with the PHPSUM thrust azimuth; per-entry track geometry r=0.137 vs null -0.009 on working, 0.096 on the holdout sample (below the 0.1 threshold for lack of statistics); variance (110 um), beam-size and xx/yy-swap readings refuted; MC 3.5e-4 (7.0e-4 in TOC v3.0)
    - `dpos_xy`, plausible: 0 in all 854933 + 44891 records and all 64256 holdout records (raw scan and bank_lab parser agree); xy slot of the lower-triangle packing fixed by the nonzero diagonal at +20, +28, +40; the block refit has median \|rho\| 0.09 (holdout 0.091), so only the diagonal is stored; a reserved word fits equally
    - `dpos_yy`, confirmed: IP-block refit: corr(log sY, log dpos_yy) 0.36 against 0.12 for the crossed pair and a null of 0.04 (holdout 0.296 against 0.107, null -0.003+-0.034); the x/y ratio test (+0.763, holdout +0.752) fixes the assignment; independently, corr(cos 2phi_T, log dpos_yy) = -0.076 (9.0 sigma), the sign of a y error; same holdout per-entry threshold miss as dpos_xx; MC 3.5e-4 (7.0e-4 in TOC v3.0)
    - `dpos_xz`, plausible: 0 in all 854933 + 44891 records and all 64256 holdout records; xz slot of the packing fixed by the diagonal; a reserved word fits equally
    - `dpos_yz`, plausible: 0 in all 854933 + 44891 records and all 64256 holdout records; yz slot of the packing fixed by the diagonal; a reserved word fits equally
    - `dpos_zz`, confirmed. luminous-region length sigma_z of the IP block (cm): the spread of the event vertex z about the block centre, and so the error of pos_z when it falls back to that centre: per IP block, the MAD-sigma of the event pos_z over dpos_zz has median 1.006 and corr(log MAD, log dpos_zz) 0.449 vs null 0.075 (10393 blocks; full holdout data 0.443 vs -0.023+-0.048, median 1.015), regression coefficient 0.53 for the own block and 0.06 for the previous one; per event median \|pos_z - centre\|/dpos_zz 0.6726 (Gaussian 0.674, holdout 0.6767); MC 0.07 = generated sigma_z 0.0701; variance and sigma/sqrt(N) readings do not fit; dpos_zz_pair_scale checks only the scale
    - `pol`, confirmed. signed electron-beam polarization = helicity x \|P\| of the assigned polarimeter measurement (negative = left-handed); 0 when the measurement is missing or the helicity is unknown; MC: helicity +-1: validated anchor; MC = MCBEAM helicity bit for bit (all working and all 29918 holdout MC records); data A_LR = &lt;-sign(pol)>/&lt;\|pol\|> = +0.1398+-0.0022 on the 394627 working data records with >= 7 charged tracks (+0.141+-0.012 on the sample, +0.153+-0.009 on the full holdout data files, +0.129+-0.031 on the 1878-event holdout sample, below the 5 sigma requirement); data jet-charge sign (+0.145+-0.030) equals the MC helicity sign (+0.301+-0.026), also on the holdout; pol = 0 in 778 records without a measurement (dpol 1, pol_dt 999) and 81 with a neighbour's measurement but no helicity
    - `dpol`, confirmed: validated anchor; constant over the events that share one polarimeter measurement (same \|pol\| and pol_dt time line); 1 exactly where pol = 0 and pol_dt = 999 (778 data records); 0 in MC; dpol_range, missing_pol_sentinels and mc_pol_is_helicity pass on the working and holdout samples
    - `pol_dt`, confirmed. time between the event and the polarimeter measurement whose \|pol\| and dpol it carries (days, unsigned); 999 when no measurement; 0 when a fixed average polarization (0.73 +- 0.00594) is assigned; MC: 0: consecutive data events sharing one measurement (555421 pairs): the event-clock difference equals the difference or sum of pol_dt times 86400 s within 2 s in 100.00% of pairs (shuffled 1.7%), same-side slope 1/86400 per s (corr 0.99999); \|pol\| switches to the next measurement where pol_dt is smallest, implied spacing 170-350 s; 999 exactly where pol = 0 and dpol = 1; 0 exactly where \|pol\| = 0.73 and dpol = 0.00594 (32329 records, 4 files of 1998); 0 in MC; all four pol_dt expectations pass on the holdout sample
    - `reserved_56`, plausible: 0 in all 854933 working records, all 44891 TOC v3.0 records and the holdout sample, while the helicity sign of pol changes event to event and the run conditions change, so no status word or helicity sign (BPOL) is stored here; constancy only

<!-- /generated:evidence PHBM -->
