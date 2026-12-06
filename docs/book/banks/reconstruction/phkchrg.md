---
title: PHKCHRG
summary: The relation table of tracks and calorimeter clusters, with the probability and the angular pulls of each match.
references:
  dubois1987trkclu: "R. Dubois, *First crack at track-cluster association*, memo to the SLD LAC software group (7 December 1987), scanned in the SLD documentation corpus of the dataset release, [doi:10.5281/zenodo.21199778](https://doi.org/10.5281/zenodo.21199778)."
---

PHKCHRG relates tracks to calorimeter clusters, in data and MC. Each relation joins one
PHCHRG track to one PHKLUS cluster and stores a match probability and two pulls; it is
stored in two passes joined on the relation id ([relation tables](../../format/relations.md#relation-tables)).

The pulls compare the track, swum to the calorimeter, with the cluster's sub-cluster in the
first electromagnetic layer, EM1:

$$
p_\theta = \frac{\cos\theta_{\mathrm{EM1}} - \cos\theta_{\mathrm{trk}}}{w_c},\qquad
p_\phi = \frac{\phi_{\mathrm{EM1}} - \phi_{\mathrm{trk}}}{w_\phi},
\label{eq:phkchrg-pulls}
$$

where $w_c$ and $w_\phi$ are the RMS widths of the EM1 sub-cluster in $\cos\theta$ and in
$\phi$, the PHKLUS fields `wcth2` and `whphi2`. The swim depth is an effective one. The
depth that best fits the stored azimuthal pulls is r = 198 cm in the barrel and
|z| = 232 cm in the endcaps, a few centimetres behind the front faces of the LAC on which
[PHKMC1](../truth/phkmc1.md) records the entry points (r = 192.7 cm and |z| = 228 cm). The
fit fixes only $B r$ = 1.19 T m, so r = 198 cm assumes a 0.6 T field.

A track has at most one relation, while a cluster can match several tracks: 16% of the
matched clusters carry two or more, and they hold 35% of the relations. The probability is
stored between 0.01 and 1, relations below 0.01 are not stored, and the track of a cluster
in [PHPOINT](phpoint.md) is its relation with the largest probability.

!!! warning "Other names in jazelle 0.4.0"
    jazelle 0.4.0 and the Parquet files on Zenodo call the probability `match_distance`,
    and the polar and azimuthal pulls `delta_phi` and `delta_theta`, which swaps the two
    angles ([known issues](../../guide/known-issues.md#relation-names)).

![Byte map of PHKCHRG: the 16-byte pass-1 row and the 4-byte pass-2 row.](../../figures/bank-phkchrg.svg)

<!-- generated:bank PHKCHRG -->
| # | Offset | Type | Field | Python | Meaning | Basis |
|---|---|---|---|---|---|---|
| 1 | pass 1 +0 | uint16 | `phchrg_id` | `phchrg_id` | id of the matched PHCHRG track (PHCHRG ids are 1..n_phchrg); each track appears at most once per record | confirmed |
| 2 | pass 1 +2 | uint16 | `phkchrg_id` | `id` | PHKCHRG id of this track-cluster relation (1..n_phkchrg); the key that joins pass-1 to pass-2 | confirmed |
| 3 | pass 1 +4 | VAX F float | `match_probability` | `match_probability` | probability of the track-cluster match, 0.01 to 1; for most relations the chi2 probability for 2 degrees of freedom of the EM1 residuals with 10 mrad added in quadrature | confirmed |
| 4 | pass 1 +8 | VAX F float | `polar_pull` | `polar_pull` | polar pull (cos theta_EM1 - cos theta_track) / wcth2 of the matched cluster's EM1 sub-cluster | confirmed |
| 5 | pass 1 +12 | VAX F float | `azimuthal_pull` | `azimuthal_pull` | azimuthal pull (phi_EM1 - phi_track) / whphi2, the track swum to an effective depth of r = 198 cm or \|z\| = 232 cm | confirmed |
| 6 | pass 2 +0 | uint16 | `phklus_id` | `phklus_id` | id of the LAC cluster (PHKLUS) matched to the track of this relation; one cluster can carry several tracks | confirmed |
| 7 | pass 2 +2 | uint16 | `phkchrg_id` | `id` | PHKCHRG id of the relation (1..n_phkchrg), the key shared with pass-1 | confirmed |

Table: Fields of PHKCHRG.

<!-- /generated:bank PHKCHRG -->

## The match probability {: #probability }

No surviving document says how the reconstruction computed the probability, and the reader
returns the stored value unchanged. The stored values fit the $\chi^2$ probability for two
degrees of freedom of the two angular residuals, with the EM1 widths and an angular error
$s$ added in quadrature:

$$
P = e^{-\chi^2/2},\qquad
\chi^2 = \frac{\Delta\theta^2}{w_\theta^2 + s^2} + \frac{\Delta\phi^2}{w_\phi^2 + s^2},
\label{eq:phkchrg-chi2}
$$

with the polar width $w_\theta = w_c/\sin\theta_{\mathrm{trk}}$ and $s = 10$ mrad. Since
$\Delta\theta \approx -\Delta\cos\theta/\sin\theta$, in terms of the stored pulls this
reads

$$
\chi^2 = p_\theta^2\,\frac{w_c^2}{w_c^2 + s^2\sin^2\theta_{\mathrm{trk}}}
       + p_\phi^2\,\frac{w_\phi^2}{w_\phi^2 + s^2},
\label{eq:phkchrg-chi2-pulls}
$$

with $\sin\theta_{\mathrm{trk}} = 1/\sqrt{1 + \tan^2\lambda}$, where $\tan\lambda$ is the
third helix parameter of PHCHRG. Two observations support the form. Solved entry by entry
where the polar pull is close to zero, the formula gives $s$ between 9.98 and 10.0 mrad
(lower and upper quartiles). Where the azimuthal pull is close to zero, the median is
10.0 mrad in every 0.1-wide bin of $|\cos\theta|$ up to 0.7. And for clusters one LAC tower
wide in $\phi$, $w_\phi = 2\pi/192/\sqrt{12} = 9.4$ mrad, the formula predicts
$-2\ln P = 0.4716\,p_\phi^2$ when the polar pull is close to zero. 84% of those relations
sit at that value (91% in the holdout), and none at the values for 9 or 11 mrad.

Equation $\eqref{eq:phkchrg-chi2}$ is a reconstruction from the data, and a partial one:

- It reproduces the stored probability to 0.001 in 62% of 305,014 relations, 61% in data
  and 63% in MC. With the widths of the whole cluster in place of those of EM1, the share
  falls to 13%.
- It does best in the barrel, 69% for $|\cos\theta_{\mathrm{trk}}| < 0.7$ against 34%
  beyond, and for small polar pulls, 78% for $|p_\theta| \le 1$ against 40% above. It does
  worse for clusters shared by several tracks and for tracks without vertex-detector hits.
- In two thirds of the misses the stored $\chi^2$ is smaller than the formula's, down to
  0.3 times at the 5th percentile, as if a further error term entered the denominator. In
  the other third it is larger, nine times in ten by less than 5%.
- The misses follow the track's extrapolation error. The formula reproduces about 70% of
  the relations whose track $\phi$ error at the calorimeter is below 5 mrad, 22% at 5 to
  10 mrad and 2 to 5% above, and 30% of those of tracks below 0.5 GeV.
- A design memo of 1987 planned to compare the $(\theta, \phi)$ error matrices of both the
  track and the cluster [@dubois1987trkclu]. The track's helix covariance from PHCHRG,
  propagated to the calorimeter, is not the missing term: adding it to the denominator
  lowers the reproduced share from 62% to 38%, and using it as a lower bound on $s$
  changes nothing. Tracks with a large error account for about a third of the misses; the
  rest have small track errors and fall in the endcaps or on shared clusters.
- The 1.1% of relations whose cluster has an empty EM1 sub-cluster use another width. The
  azimuthal residual is not wrapped consistently at $\phi = 0$, and the 0.4% of relations
  with $|p_\phi| \ge 50$ carry a jump of $2\pi$, to which the formula does not apply.

The error model of the misses therefore remains open. It matters only for recomputing the
probability: an analysis reads the stored value.

<!-- generated:evidence PHKCHRG -->
??? note "Evidence for each field"
    Pass 1:

    - `phchrg_id`, confirmed: Always in 1..n_phchrg and unique within the record (working and holdout 100%). Joined through the PHKCHRG id, track and cluster cos theta give r = 0.996 (null -0.003, holdout 0.996), against 0.003 for a random other cluster and 0.005 for a random other track, and shifting the id by -1 or +1 drops r to 0.48 and 0.47. In MC the track's imc is a PHKMC1 contributor of the joined cluster in 85.5% of the relations against 3.2% for another cluster (holdout 85.9% against 3.3%). Every relation's track has a reader PHPOINT whose cluster is this cluster or none (holdout raw files 122,079 of 122,079).
    - `phkchrg_id`, confirmed: A permutation of 1..n_phkchrg in every record, stored as 1, n, n-1, ..., 2 (311,499 of 311,499 entries, holdout 100%), the natural order of a two-key table for the PHCHRG key. Each id matches exactly one pass-2 word, and joining by it gives a track-cluster cos theta r of 0.996. The storage position lands on another cluster in 25.7% of the entries (r = 0.26 on those), and reading the low half as the id gives r = 0.40 (it is a permutation in only 9.5% of the records).
    - `match_probability`, confirmed. chi2 probability for 2 degrees of freedom, P = exp(-chi2/2), of the track-cluster match: chi2 sums the two residuals squared over w^2 + (10 mrad)^2, w the theta or phi width of the cluster's first-layer (EM1) sub-cluster, with the track's sin theta in w_theta; this reproduces P to 0.001 for about 62% of relations (24% when \|polar_pull\| > 1, 30% outside the barrel), so the error model of the rest is open; 1 = perfect; relations below 0.01 are not stored, and each cluster goes to the relation with the largest value: VAX F (raw IEEE gives values up to 1e37, a 2-byte shift \|v\| > 1e3 in 46%). Range 0.0100016..0.999996 with a hard floor at 0.01 and close to uniform deciles, as a p-value. Correlates with exp(-chi2/2) of the recomputed helix residuals over the cluster widths at r = 0.60 (independent helix: Spearman 0.56, null ~0), and its median falls from 0.74 to 0.07 as the recomputed sqrt(chi2) rises from 0-1 to 3-5. The relation is the reader PHPOINT pair exactly when its value is the largest of its cluster (228,286 of 228,286 relations, holdout raw files 122,079 of 122,079, no ties). Reader scan with the PHKLUS EM1 sub-cluster (305,014 relations, replicated on 122,079 holdout relations): with w_theta = wcth2 / sin theta, w_phi = whphi2 and s = 10.0 mrad, exp(-chi2/2) reproduces P to 0.001 in 61% (data) and 63% (MC), median \|dP\| 0.0004, against 13% with whole-cluster widths; the implied azimuthal s has quartiles 0.00999-0.0100. ndf 1 or 3, a product of 1-dof probabilities, s = 9.5 or 10.5 mrad and a momentum-dependent s all fit far worse. The track's sin theta fits better than the EM1 one (62.5% against 54.6%). In context, the floor model gives r = 0.959 (null -0.004, holdout the same) and one-tower clusters sit at W0^2 / (W0^2 + s^2) = 0.47158 in 84% (holdout 91%). The formula reproduces only 24% of the relations with \|polar_pull\| > 1 and 30% outside the barrel.
    - `polar_pull`, confirmed. polar pull (cos theta_EM1 - cos theta_track) / wcth2 of the matched cluster's first-layer (EM1) sub-cluster against the track swum to the calorimeter (the cos theta form fits better than the theta form, MAD 0.50 against 0.81 mrad); positive when the cluster has larger cos theta (smaller theta) than the track: VAX F, \|value\| &lt;= 5.4, IQR-based sigma 1.20. r = 0.58 with the recomputed cos theta residual (0.645 over wcth, holdout 0.580 and 0.758) and \|r\| &lt; 0.05 with the phi residual. An independent helix gives Spearman 0.80 with the residual over wcth (null -0.001, data 0.800, MC 0.805), and the sign matches in 97.2% of the entries with \|residual / width\| > 2. Reader scan, barrel: against the EM1 centroid and width the Spearman correlation is 0.963 (null 0.001, whole cluster 0.774, EM2 0.728, holdout 0.963, 0.771 and 0.730), and pull \* width matches the helix residual with a MAD of 0.9 mrad (whole cluster 14 mrad). The cos theta form (cos theta_EM1 - cos theta_track) / wcth2 fits better than the theta form, with a MAD of 0.50 against 0.81 mrad, and 0.18 against 1.32 mrad where \|dtheta\| > 40 mrad.
    - `azimuthal_pull`, confirmed. azimuthal pull (phi_EM1 - phi_track) / whphi2 of the matched cluster's first-layer (EM1) sub-cluster against the track swum to the calorimeter (r = 198 cm barrel, \|z\| = 232 cm endcap at 0.6 T), with phi wrapped inconsistently: only 29-53% of the residuals that straddle phi = 0 carry the 2 pi jump: VAX F, IQR-based sigma 1.21. r = 0.53 with the recomputed phi residual (0.61 over wphi, MC alone 0.575, holdout 0.557, 0.661 and 0.546) and ~0 with the cos theta residual. An independent helix gives Spearman 0.675 (null -0.001), and flipping or dropping the bending lowers it to 0.23 or 0.29, so it is the residual of a curved extrapolation. Reader scan, barrel: against the EM1 centroid and width the Spearman correlation is 0.935 (whole cluster 0.755, holdout 0.930 and 0.746). pull \* whphi2 matches the helix residual with a MAD of 1.6 mrad at r = 198 cm (7 mrad at 190 and 210 cm), with the endcap optimum at \|z\| = 230-235 cm (2.2 mrad), as on the holdout; other widths are 2 to 5 times worse and the flipped sign gives 46 mrad. All entries with \|value\| > 50 (0.42%, up to 663 = 2 pi / W0) have the cluster within 0.5 rad of phi = 0 (100%, holdout too), but only 29-53% of the residuals that straddle phi = 0 carry the 2 pi jump, so the residual is usually wrapped. One-tower clusters: pull \* W0 is within 3 mrad of the recomputed residual in 48.7%, against 16.1% for pull \* wphi on the others.

    Pass 2:

    - `phklus_id`, confirmed: Always one of the record's non-contiguous PHKLUS ids (100%, values up to 854). It is at most n_phklus in only 48% and equals the 1-based list position in 1.5%, so it is an id, not a position. Joined by the PHKCHRG id, cluster and track cos theta give r = 0.996 (random other cluster 0.003, holdout 0.996) and cos phi r = 0.964 (holdout 0.965). The relation is a reader PHPOINT pair in 78-79% against 1.5% for a random cluster (holdout 77.5-79.6% against 1.5%), and in MC the track's imc is a PHKMC1 contributor of this cluster in 85.5% against 3.2% (holdout 85.9% against 3.3%). The EM1 sub-cluster of this cluster reproduces the pass-1 pulls to 0.9 mrad. Swapped halves give r = -0.02.
    - `phkchrg_id`, confirmed: A permutation of 1..n_phkchrg in every record, and each pass-1 id matches exactly one pass-2 word. All 311,499 entries are grouped by cluster, follow the natural order of the PHKLUS key and carry ids that ascend with the PHKLUS id (holdout 61,531 of 61,531). The id join gives r = 0.996 for track against cluster cos theta, while the low half lies in 1..n_phkchrg in only 7.6%.

<!-- /generated:evidence PHKCHRG -->
