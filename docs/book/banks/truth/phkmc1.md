---
title: PHKMC1
summary: The relation table of simulated particles and calorimeter clusters, with energies and entry points.
---

PHKMC1 relates simulated particles to calorimeter clusters: the energy each particle and its
shower left in the cluster, on the raw scale of the cluster energy, and the point where the
particle reached the calorimeter, or stopped before it.

Its energies equal those of the calorimeter relations of [MCPNT](mcpnt.md). The relation
ids follow the (cluster, particle) order of the full record, and 69% of them survive. Every
kept relation points to a particle and a cluster that are in the record. The gaps fit
relations removed together with their particle, but whether the compressor also removed
relations by a criterion of their own is not known
([issue 50](https://github.com/HEP-KE/jazelle_reader/issues/50)).

A cluster without a PHKMC1 relation is, in most cases, not a particle whose link was lost
but a cluster of the overlaid random-trigger event. Among unlinked clusters, 93% of those
below 0.02 GeV and about 70% of those above 0.2 GeV have a byte-identical copy in another
record with the same overlay label, against at most 1.5% of linked clusters
([MC records](../../format/mc-records.md#overlay)).

The reader joins the two passes by the relation id, which it returns as `id`, into one
entry per relation. jazelle 0.4.0 and earlier do not read PHKMC1 and therefore read the MC
PHBM from the wrong bytes ([known issues](../../guide/known-issues.md#mc-phbm)).

![Byte map of PHKMC1: the 20-byte pass-1 row and the 4-byte pass-2 row.](../../figures/bank-phkmc1.svg)

<!-- generated:bank PHKMC1 -->
| # | Offset | Type | Field | Python | Meaning | Basis |
|---|---|---|---|---|---|---|
| 1 | pass 1 +0 | uint16 | `mcpart_id` | `mcpart_id` | MCPART bank id of the particle (low half of the packed word [own id &lt;&lt; 16 \| MCPART id]) | confirmed |
| 2 | pass 1 +2 | uint16 | `own_id` | `id` | PHKMC1 bank id (relation id), the key that joins pass 1 to pass 2 | confirmed |
| 3 | pass 1 +4 | VAX F float | `e` | `e` | MC-truth energy (GeV, raw PHKLUS scale) the particle and its shower left in the cluster | confirmed |
| 4 | pass 1 +8 | VAX F float | `x` | `x` | x (cm) where the particle entered the LAC, or its termination point if it stopped before | confirmed |
| 5 | pass 1 +12 | VAX F float | `y` | `y` | y (cm) of the LAC entry point (as x) | confirmed |
| 6 | pass 1 +16 | VAX F float | `z` | `z` | z (cm) of the LAC entry point (as x) | confirmed |
| 7 | pass 2 +0 | uint16 | `phklus_id` | `phklus_id` | PHKLUS bank id of the cluster (low half of the packed word) | confirmed |
| 8 | pass 2 +2 | uint16 | `own_id` | `id` | PHKMC1 bank id (relation id), the key that joins pass 2 to pass 1 | confirmed |

Table: Fields of PHKMC1.

Caveats:

- `e`: An estimate, equal to MCPNT econtrib: summed per cluster it follows eraw but does not partition it exactly.

<!-- /generated:bank PHKMC1 -->

<!-- generated:evidence PHKMC1 -->
??? note "Evidence for each field"
    Pass 1:

    - `mcpart_id`, confirmed: Final (three independent checks upheld it, holdout reproduced). 1..3027 (fits 13 bits), and every value is an MCPART id of the same record (878008/878008) although only 62% are &lt;= n_mcpart. Exact twin: each (MCPART id, PHKLUS id) pair equals one KAL-bit MCPNT (MCPART id, PHPOINT->PHKLUS id) pair, one to one in 878008/878008, and n_phkmc1 = n(KAL-bit MCPNT) in all 12000 records. The reader decodes MCPNT from other bytes, so the identity is independent. The momentum direction matches X (cth r=0.923, cos phi r=0.916, shuffled ~0), charged particles bend as q r_xy / pT (r=-0.645, B about 0.61 T, sign follows the charge in 94.6% against 50.1% for random charges), and for neutral particles X lies on the ray from the production vertex along p (median 1e-4 cm, 197 cm for a random MCPART of the record). X == XT bit for bit for 99.1% of cryostat entries. The high half read as MCPART id gives 85.8 deg to the momentum, and a 1-based position reading finds a particle in only 61.7%. Holdout (3000 records of qf1650): cth r=0.920, twin 218172/218172.
    - `own_id`, confirmed: Final (three independent checks upheld it, holdout reproduced). 1..405, unique, and the same set as pass 2 in all 11999 records, so the join is one to one (878008 matched). Not 1..n (max own id / n median 1.33) and not the twin MCPNT id (equal in 1.2%). Only own id = high half in both passes gives a unique join. That join reproduces every KAL-bit MCPNT pair and gives X vs cluster cth r=0.994, median angle 2.64 deg and sum E vs eraw r=0.981, against 75.7 deg and r=0.436 for a random within-record mapping. Sorted by own id the (PHKLUS id, MCPART id) pairs strictly increase in 866009/866009 steps (MCPART-first order 71%, negative control 0.454), so it is the creation rank. Each hole inside a cluster has at least h absent MCPART ids in its interval (13055/13055). For the 446 holes with span &lt;= 100 a span-matched no-hole null predicts about 295 passes (401 of 427 when also matched on local deletion density), and all pass. The earlier null of 130 used a coarse span bin and overstated the margin.
    - `e`, confirmed. MC-truth energy (GeV, raw PHKLUS scale) the particle and its shower contributed to the linked cluster (the MCPNT ECONTRIB of the same pair); an estimate, not an exact partition of eraw: Final (three independent checks upheld it, holdout reproduced). VAX F, 0..26.5 GeV, never negative, 1.7% exactly 0. Equals the reader-decoded ECONTRIB of the twin KAL-bit MCPNT bit for bit in 878008/878008 pairs (shuffled 0.03%). Sum E per PHKLUS cluster vs eraw r=0.981 (shuffled -0.001, within-record permutation 0.437, sum \|p\| of the linked particles 0.720), slope 0.996, EM-fraction slopes 0.97-1.04. It is not an exact partition: sum E matches eraw within 1e-4 in 0.15% of clusters, and single-entry clusters give eraw/E q25/q50/q75 = 0.976/1.003/1.035 at 0.1-1 GeV and 0.987/0.998/1.010 at 1-10 GeV. Per particle, sum E &lt;= \|p\| for 97.6% (antibaryons exempt) and tracks \|p\| (r=0.866). The halves-swapped IEEE reading is VAX F times 4 (slope 0.249) and fails the eraw scale and the ECONTRIB match. In log space r(sum E, eraw) is only 0.675 (0.629 for sum \|p\|), so the label rests on the exact ECONTRIB identity and the single-cluster ratios. Holdout: r=0.981, ECONTRIB 218172/218172.
    - `x`, confirmed. x (cm) of the LAC entry point: the front-face crossing, or the MCPART termination point XT if the particle stopped in front of the faces or inside the LAC: Final (three independent checks upheld it, holdout reproduced). VAX F, cm. 38.6% of entries lie on the barrel 48-gon (apothem 192.676 cm, faces centred at phi = 3.75 + 7.5k deg, IQR 0.0002 cm), with XT beyond X along p in 99.65%. 40.6% lie in the cryostat in front of the faces, where X == XT bit for bit in 99.1% (0.43% for a random MCPART of the record). Inside the LAC X == XT in only about 58%. Cos phi vs cluster phi r=0.992 (shuffled 0.001) while x/r_xy vs sin phi gives r=0.006, and of the 48 axis permutations and sign flips only the identity gives 2.64 deg to the cluster (all others >= 59 deg). The VAX F scale is fixed by the XT match and the 0.61 T bending (the 4x halves-swapped reading implies 0.15 T). X is bit-identical for all entries of one particle, and only 0.17% of e+- entries reach a face.
    - `y`, confirmed: Final (three independent checks upheld it, holdout reproduced). Same rule and tests as x. Sin phi vs cluster phi r=0.992 (shuffled -0.001), an x/y swap or a sign flip of y gives >= 59 deg against 2.64 deg, and X == XT bit for bit in all three coordinates for 99.1% of cryostat entries, which pins the word to the reader's xt_y.
    - `z`, confirmed: Final (three independent checks upheld it, holdout reproduced). 7.9% of entries lie on the endcap planes \|z\| = 228.1258 cm (both signs about 50/50, r_xy 33.7-192.7 cm), with XT beyond the plane in 99.86%. Only the +16 word read as VAX F shows these planes. Cth of X vs cluster cth r=0.994 (shuffled -0.000) and vs MCPART cth r=0.923. Forward particles born at the IP record X on the r_xy = 12.000 cm and 10.500 cm surfaces (2.3% and 0.5% of entries) instead of the endcap face. X == XT bit for bit in all three coordinates for 99.1% of cryostat entries. Holdout: plane at 228.1258 cm, cth r=0.994.

    Pass 2:

    - `phklus_id`, confirmed: Final (three independent checks upheld it, holdout reproduced). 1..885, and every value is a PHKLUS id of the same record (878008/878008) although only 51% are &lt;= n_phklus (31.7% of high halves exist). Joined by own id, every pair matches a KAL-bit MCPNT whose PHPOINT points at this cluster (878008/878008). Cluster cth vs linked MCPART cth r=0.919 and cos phi r=0.909 (shuffled ~0), and X vs the cluster has a median angle of 2.64 deg (75.7 deg for a random linked cluster of the record). Entries per cluster grow with eraw (log-log r=0.611). The high half as key gives 37 deg and sum E vs eraw r=0.066, and 1-based position or PHPOINT-id readings find a bank in only 51% and 57%. A lone unlinked cluster between two linked ones sits on an own-id gap in 82% (29% for adjacent linked clusters), and the gap grows with its eraw (r=0.453, shuffled -0.016), so its banks were deleted. Holdout: r=0.916, twin 218172/218172, lone-cluster gap 82.8%.
    - `own_id`, confirmed: Final (three independent checks upheld it, holdout reproduced). Unique, and the same set as pass 1 in all 11999 records. Sorted by own id the (phklus_id, joined MCPART id) pairs strictly increase in 866009/866009 steps. Within a PHKLUS group the order is head then descending (99.92%). Every exception starts at the group's maximum own id after an own-id gap, so its head was deleted (holdout 107/107, against 30.8% with such a gap for conforming groups). The low half as join key leaves 54.6% of keys duplicated, and the near-miss key own+1 degrades the join (6.4 deg, sum E vs eraw r=0.922). The exact join carries the MCPNT twin identity and all physics of the pass-1 spec (2.64 deg, r=0.981, against 75.7 deg and 0.436 for a random mapping).

<!-- /generated:evidence PHKMC1 -->
