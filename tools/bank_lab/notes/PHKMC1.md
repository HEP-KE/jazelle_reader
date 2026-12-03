# PHKMC1: calorimeter-cluster to MC-particle relation (MC only)

Specs: `specs/PHKMC1_PASS1.yaml`, `specs/PHKMC1_PASS2.yaml`.

## Layout from the data alone

The layout was first inferred from the data alone. Inputs were the `bank_lab.profile` tables
of both blocks on the 12,000 MC records of the working sample (878,008 PHKMC1 banks, 0 to 187
per record, mean 73.2; one record has none) and the decoded PHKLUS and MCPART context. No
template, memo or other archived document was used. Both specs cover every byte, have no
overlaps, and pass all their expectations.

### Structure

PHKMC1 is a two-key relation table. Each bank links one MCPART particle to one PHKLUS
cluster and is written in two passes. Pass 1 (20 B) holds the MCPART id, the bank's own id,
the energy E the particle contributed to the cluster and the point X where it entered the
calorimeter. Pass 2 (4 B) holds the PHKLUS id and the own id. Both first words are packed as
`own_id << 16 | key`, which on disk is two u2 halves with the key first.

The own id joins the passes, and its rules are exact on every record:

- The own ids of each pass are unique within the record, and the two passes hold the same
  set, so the join is one-to-one (878,008 matched, none unmatched).
- Own ids are not 1..n. The largest own id is a median 1.33 times n, and the first bank has
  own id 1 in only 88% of records.
- Own ids were assigned in PHKLUS order. Sorted by own id, the PHKLUS ids never decrease.
- Pass 1 is grouped by MCPART and pass 2 by PHKLUS, with each group's entries contiguous.
  Neither pass is sorted by its key. Each list follows a "head, then descending" order: the
  smallest element comes first and the rest follow in strictly decreasing order. This holds
  for the own ids inside each group, for the order of the pass-1 groups (by their smallest
  own id) and for the order of the pass-2 group keys (PHKLUS ids). The one exception is 404
  pass-2 groups (0.08% of entries) that are strictly decreasing from the first element. In
  all 404 the own id just below the group minimum is missing from the record, which means
  the head was dropped.
- Missing own ids are banks left out of the mini-DST. A gap in the own ids falls at a
  cluster boundary 89% of the time (37% for consecutive ids). A gap is followed by a PHKLUS
  cluster that has no PHKMC1 entry 29% of the time (5% otherwise). A cluster with a gap
  inside its own-id range lacks energy: for clusters with 2 entries, eraw exceeds sum E by a
  median 19%, against 0.4% for clusters without a gap. Clusters with no PHKMC1 entry (37% of
  PHKLUS) are soft (median eraw 0.030 GeV, against 0.269 GeV for linked clusters).

Every MCPART id is an MCPART bank id of the same record, although only 62% are <= n_mcpart.
Every PHKLUS id is a PHKLUS bank id of the record, although only 51% are <= n_phklus. Neither
family's ids are 1..n. A particle has 1 to 14 entries (one per cluster it reached) and a
cluster has 1 to 43.

### PHKMC1_PASS1 (20 B)

| offset | field | type | label | evidence |
|---|---|---|---|---|
| +0 | `mcpart_id` | u2 | confirmed | 1..3027. Exists in MCPART in 878,008/878,008 entries. The momentum direction of the linked particle matches X (cos theta r = 0.923, cos phi r = 0.916, shuffled ~ 0). For neutral particles on the front faces the median opening angle is 0.16 deg. Charged particles are offset in azimuth by an amount set by charge x r_xy / p_T (r = -0.645 for p_T > 1 GeV, shuffled -0.001), and the median per-entry estimate of the field is 0.61 T (interquartile 0.59 to 0.63) for barrel-face entries. |
| +2 | `own_id` | u2 | confirmed | 1..405, unique per record, with the same set as pass 2 (see Structure). Joining by it puts X on the linked cluster and makes sum E track eraw (below). |
| +4 | `e` | f4 | confirmed | 0 to 26.5 GeV, never negative, 1.7% exactly 0. Sum E over the entries of a PHKLUS cluster gives eraw: r = 0.981 (shuffled -0.001), least-squares eraw = 0.996 sum E + 0.015, ratio of sums 1.009. The binned median of eraw/sum E is 0.99 to 1.00 from 0.1 to 50 GeV and rises to 1.5 below 0.05 GeV, where unlinked energy dominates. E <= the particle's MCPART energy in 98.8% of entries. Summed over all clusters, a photon delivers a median 0.64 of its energy. E is thus the particle's share of the cluster's raw (uncalibrated) energy. |
| +8, +12, +16 | `x`, `y`, `z` | f4 | confirmed | X is the same, bit for bit, for all entries of one particle (181,340 multi-entry particles), so it is a property of the particle and not of the cluster. Its direction matches the linked cluster: cos theta r = 0.994, cos phi and sin phi r = 0.992, all shuffled ~ 0. The median opening angle to the cluster centroid is 2.6 deg (shuffled 90 deg), and the E-weighted X direction of a cluster lies a median 0.96 deg from its centroid. The geometry is described below. |

**X geometry.** The surfaces are measured from the data.

- Barrel front face: a 48-sided polygon with apothem 192.676 cm and faces centred at
  phi = 3.75 deg + 7.5 deg k. With that phase the perpendicular distance has q05/q50/q95 =
  192.6756/192.6759/192.6760 cm, while other phases smear it by +-0.3 cm. r_xy then runs from
  192.676 to 193.0 cm across each face. 38.6% of entries lie on it, at |z| up to 309 cm.
- Endcap front face: the planes z = +-228.1258 cm, symmetric in sign, for r_xy from 33.7 cm
  to the barrel face. 7.9% of entries lie on them.
- Material in front of the faces: a band from the cylinder r_xy = 177.50 cm to about
  181 cm (no phi structure, density falling with r), an empty gap from 181 to 186 cm, and a
  band from 186 cm up to the barrel face. The endcap has the matching bands |z| =
  217.60 to 221 cm and 221 to 228.1 cm. In the barrel, 19.3% of entries sit in the inner band
  and 12.9% in the outer band. In the endcap the figures are 5.6% and 2.8%.
  Particles in the bands have no daughters in MCPART (0 to 0.7%, against 6% on the faces).
  The inner bands are mostly e+ and e- in equal numbers whose parent is a photon, plus
  photons. Particles that share a bit-identical X are siblings or parent and daughter in
  99% of cases (93% siblings), as for the two legs of a conversion.
- Beyond the faces inside the LAC: 6.1% (barrel) and 3.0% (endcap), mostly soft (median E
  0.016 to 0.022 GeV) with hadron parents, i.e. interaction products.
- Inner populations: 2.2% on the cylinder r_xy = 12.000 cm at |z| 20 to 50 cm and 1.3% at
  r_xy < 12 cm with |z| 30 to 60 cm. Both lie at forward polar angles (13 to 31 deg) and point
  along the particle momentum. 65 entries have X = (0, 0, 0). Only 0.085% of entries fall in
  the tracker volume (12 < r_xy < 177.5 cm, |z| < 217.6 cm), mostly on r_xy = 20.0 cm.

For a particle that reaches the LAC without interacting, X is where it crosses the front
face. For a particle created or first interacting in the cryostat or the LAC, X is that
point. This reading fits the bands, the shared X of siblings and the photons from
non-material parents found in the inner wall. It is not proven bank by bank.

The front faces are therefore the 48-gon with apothem 192.676 cm (barrel) and |z| = 228.126 cm
(the endcap). The ranges r_xy 177.5 to 192.7 cm and |z| 217.6 to 228.1 cm are the material in
front of them.

### PHKMC1_PASS2 (4 B)

| offset | field | type | label | evidence |
|---|---|---|---|---|
| +0 | `phklus_id` | u2 | confirmed | 1..885. Exists in PHKLUS in 878,008/878,008 entries. The cluster direction matches the X of the pass-1 entry with the same own id (cos theta r = 0.994) and the momentum of the MCPART linked through pass 1 (cos theta r = 0.919, cos phi r = 0.909, shuffled ~ 0). The number of entries per cluster grows with eraw (log-log r = 0.611, shuffled 0.001), and sum E per cluster matches eraw (pass-1 table). |
| +2 | `own_id` | u2 | confirmed | Unique per record and found among the pass-1 own ids in every entry. Own ids increase with PHKLUS id. Group and list order as described under Structure. |

### Expectations and how they join

`verify` decodes one block at a time, so both specs join the other pass straight from the
record's `tail` bytes, which start at PHKMC1. Pass-1 entry i is ten u2 words at offset
20 i, `[mcpart_id, own_id, E, X]`. Pass-2 entry i is the u2 pair at offset 20 n + 4 i,
`[phklus_id, own_id]`. The expressions use `np.frompyfunc` with `np` passed as a default
argument, because builtins are disabled in the namespace. The same join done with pandas
gives identical numbers.

### Checked and not used

- The PHKLUS context columns `wcth` and `wphi` range over 0.002 to 0.52 and 0.009 to 0.41.
  They are not directions, and X does not correlate with them (r = -0.01). Only `cth` and
  `phi` were used.
- Pairing pass-1 entry i with pass-2 entry i, without the own-id join, gives much weaker
  numbers (sum E vs eraw r = 0.64, median angle 8.9 deg). The passes are in different orders,
  so the own-id join is required.

### Open questions

- What decides which banks the mini-DST dropped (own-id gaps)? The gaps go with soft
  unlinked clusters and with missing cluster energy, but the selection rule is not known.
- The r_xy = 12.000 cm cylinder and the r_xy < 12 cm points at |z| 20 to 60 cm. They look
  like entry points into forward material (masks or the luminosity monitor region), but the
  data here do not identify the volume.
- Why the barrel inner wall (r_xy = 177.50 cm) is a cylinder while the face is a 48-gon.

## Tests of the documented hypotheses

This part tests the hypotheses of `notes/PHKMC1_sources.md`. It also uses three
reader-decoded families that are not lab context columns: MCPNT, PHPOINT and the MCPART
termination point XT. They are read with the jazelle reader from the same 12,000 MC records
of the working sample, located by (file, index) in the working raw files, and not from the
holdout.

### Expected results, written before the verify runs

New PASS1 expectations:

- `mcpart_id_fits_13_bits` (range 1..8191) and `own_id_below_1000` (range 1..999): pass on every
  entry, since the observed maxima are 3027 and 405.
- `n_phkmc1_at_most_n_mcpnt`: passes on every entry. The join with MCPNT shows that every
  PHKMC1 bank has a KAL-bit MCPNT twin, so n_phkmc1 cannot exceed n_mcpnt.
- `linked_mcpart_not_decayed_untracked_or_prefrag` (ORIGIN bits 0, 16 and 19 clear): passes on
  every entry. On the working sample these bits are set in 0 of the linked particles and in
  24%, 7.6% and 13% of the others.
- `particle_sum_e_at_most_its_momentum`: about 0.98 of entries.
- `particle_sum_e_tracks_its_momentum`: r about 0.85, against a null near 0.
- `electrons_stop_before_the_faces` (ptype +-7 X not on a face): above 0.999 of entries, since
  0.2% of e+- entries lie on a face and e+- are 18% of the entries.

New PASS2 expectations:

- `linked_clusters_at_most_n_phklus` and `n_phkmc1_at_most_n_mcpnt`: pass on every entry.

All earlier expectations should pass unchanged.

### Results

Both specs cover every byte without overlaps, and all expectations pass on the working
sample. The new ones came out as expected, except `particle_sum_e_at_most_its_momentum`. It
passed 0.970 of entries against the 0.98 expected, because antiprotons and antineutrons
(ptype -41, -42) fail the bound in 22 to 26% of entries. They annihilate, so they are now
exempt, and the check passes 0.976 (the other species fail in 1 to 4%).
`particle_sum_e_tracks_its_momentum` gives r = 0.866 (shuffled -0.001). No label changed.
All eight fields stay confirmed, now with an exact identity against an independently decoded
bank.

### PHKMC1 is the KAL half of MCPNT (H-K5, H-E2)

PHKMC1 is joined to the reader's MCPNT and PHPOINT banks. MCPNT REASON takes only the
values 256, 1 and 257, so bit 8 is the KAL bit and bit 0 the tracking bit. The results are exact:

- In all 12,000 records, n_phkmc1 equals the number of MCPNT banks with bit 8 set.
- Each PHKMC1 (MCPART id, PHKLUS id) pair matches exactly one KAL-bit MCPNT (MCPART id, PHKLUS id
  of its PHPOINT): 878,008 matched, none unmatched on either side.
- E equals ECONTRIB bit for bit in all 878,008 pairs, against 0.03% for shuffled pairs. ECONTRIB is
  exactly 0 in every MCPNT without the KAL bit.
- The own id is not the twin's MCPNT id (equal in 1.2%, r = 0.59). The two tables number their
  banks separately.

This confirms the key at +0 of each pass, the energy word and the own-id join together, through a
bank the lab did not decode. The six-event result of `notes/PHKMC1_sources.md` (43 of 43
particles) holds on the whole sample. Every PHKLUS cluster in the mini-DST is referenced by a
PHPOINT, so PHPOINT coverage does not explain the 37% of clusters without a PHKMC1 entry.

### X is the LAC entry point, or the termination point if the particle stops first (H-X1, H-X5)

X is compared here with the MCPART termination point XT read by the jazelle reader. XT is not
a lab context column. The X classes are redefined cleanly: the barrel face is now any |z| (the
earlier classes cut it at 228 cm), and `front` is the cryostat region in front of both faces.

| X region | share | X == XT (bit for bit) | what X is |
|---|---|---|---|
| barrel 48-gon face, rho = 192.676 cm | 38.6% | 0.03% | face crossing. XT lies beyond X along the momentum in 99.65% of entries, by a median 2.1 cm for neutral particles and 16.7 cm for charged ones |
| endcap plane, \|z\| = 228.1258 cm | 7.9% | 0.03% | face crossing (XT beyond X in 99.86%) |
| cryostat in front of the faces | 40.6% | 99.1% | the termination point of a particle that stopped before the face |
| inside the LAC | 9.3% | 58% | XT, or the production point (the parent's XT) in 25%. For the rest, with a charged parent, X lies a median 0.65 cm from the parent's path |
| forward surfaces near the beam line | 3.5% | 0% on r = 12 | crossing points, see below |

The same physics separates the species. Particle types follow the JETSET 6 numbering. ptype 23
is the pi0, whose daughters are ptype 1 (gamma) plus equal numbers of +-7, a 1.2% Dalitz
fraction, so +7 and -7 are e- and e+. Then +9 and -9 are mu- and mu+, +-17 pi+-, +-18 K+-,
41/42 p/n.

- e+- terminate as soon as they enter the cryostat. 88% of their entries have X == XT in front of
  the faces, at r_xy q05/50/95 = 177.50/178.10/186.5 cm, and only 0.2% reach a face
  (`electrons_stop_before_the_faces`). 97% of them have a photon parent whose XT lies a median
  74 cm away, so these are conversions in the tracker material. Their legs travel to the cryostat
  wall at r_xy = 177.50 cm and stop there. This is why the inner edge of the material band is a
  cylinder while the LAC face is a 48-gon.
- Photons stop in front of the face in 50% of entries, spread over both cryostat walls
  (r_xy q25/50/75 = 179.1/187.0/189.3 cm), and reach a face in 43%. Hadrons reach a face in
  49 to 67% and muons in 74%.

So the template's "position where particle 1st enters active KAL" holds for particles that reach
the LAC. For particles that stop in the cryostat, X is the stopping point instead, which is where
the shower that reaches the LAC starts.

The X geometry above described particles that share a bit-identical X as conversion legs. That
was wrong. The 16,700 particles that share X lie inside the LAC (98%), with X == XT == the
parent's XT in 99.6%. They are untracked products of one interaction, mostly neutrons
(ptype 42) from pi+- interactions.

**Forward surfaces.** Particles produced at r_xy < 12 cm (at the IP) that go forward record X on a
set of surfaces near the beam line:

- a cylinder r_xy = 12.000 cm for |z| = 29.70 to 43.01 cm, holding 2.2% of entries
- a step at |z| = 43.0 to 44.0 cm between r_xy 10.5 and 12 cm
- a cylinder r_xy = 10.500 cm out to |z| = 73 cm
- the plane |z| = 29.70 cm for r_xy < 10.5 cm (23 entries)

In the polar band 15.6 to 22 deg, 68% of the particles that reach the LAC have X on the r = 12
cylinder and 31% on the endcap face. The r = 12 share is 96% for particles produced at
r_xy < 12 cm and 0.8% for those produced in the tracker. It rises with momentum (53% below
0.5 GeV, 91% above 5 GeV) and does not depend on phi, charge or file. These particles go on to
terminate in the endcap LAC (70%) or in front of it (30%), so the forward surfaces bound a volume
that the simulation counts as part of the calorimeter. The data do not say which volume. About
70 entries have X at |z| = 101 to 103 cm and polar angles of 1.9 to 3.4 deg, the LUM position
and acceptance. Their clusters carry no LUM layer energy: `elayer[0:2]` is zero in every linked
cluster, so no LUM cluster appears in PHKMC1 (H-X7).

### Other documented hypotheses

- **H-M1, linked particles.** ORIGIN bits 0 (DECAYED), 16 (NOTTRACK) and 19 (PREFRAG) are never set
  in linked MCPARTs. They are set in 24%, 7.6% and 13% of the others. Bit 6 (INTSHDEP) is set in
  92% of linked particles against 14% of the others, and in 99.3% of those that stop in the
  cryostat. The names are template labels. The separation is in the data.
- **H-E3, energy scale by cluster type.** Fitting eraw against sum E in bins of the cluster's LAC
  EM fraction ((EM1+EM2)/(EM1+EM2+HAD1+HAD2) from `elayer`) gives slopes of 0.972 (EM fraction
  < 0.5), 1.007, 1.033 and 1.037 (EM fraction >= 0.99), with medians of eraw/sum E between 0.976
  and 1.012. E is on the raw cluster scale for EM and hadronic clusters alike, with no e/pi
  correction.
- **H-E4, energy bound.** Sum E over all clusters of a particle is <= |p| for 97.5% of particles
  other than antibaryons (shuffled 69.4%), with r(sum E, |p|) = 0.866 (shuffled -0.000). The
  median sum E/|p| for p > 1 GeV is 0.69 for photons, 0.40 for e+-, 0.36 for pi+- and 0.33 for
  neutrons.
- **H-K6, unlinked clusters.** 37% of PHKLUS clusters (233,518) have no PHKMC1 entry. All are
  referenced by a PHPOINT, and they are soft (median eraw 0.030 GeV, against 0.269 GeV for linked
  clusters). This fits clusters made of overlaid background, which the overlay test below confirms for most
  of them.

### Own-id gaps (open question above)

The question is whether banks vanished with their MCPART, as the compressor memo describes for
deletions. The mini-DST keeps a median 258 MCPARTs per record, while the median record is missing
996 MCPART ids below its highest id. The kept set is closed under ancestry: no kept particle has a
deleted parent. Per record, the number of missing MCPART ids correlates with the number of missing
PHKMC1 own ids (r = 0.64, shuffled -0.01), but the record size drives both (r = 0.84 with the
highest own id). Clusters with one missing own id inside their own-id range lack no more energy
than clusters with none (median deficit 0.2% against 0.8% of eraw). With 2, 3 and 5 or more missing
ids, the median deficit is 1.2%, 3.2% and 16%. A single dropped bank therefore carried almost no
energy. Many dropped banks inside one cluster account for real missing energy. The selection rule
is still not known.

### For the MCPART decoding

The reader rebuilds omitted MCPART energies from a ptype mass table that follows another numbering
(`src/banks/MCPART.cpp`, `massForPtype`). It assigns the e+- (+-7) the K+- mass and the mu+- (+-9)
the proton mass, and gives pi+-, K+-, p and n (+-17, +-18, +-41, +-42) zero mass. The decoded
masses of +-7 and +-9 are 0.4937 and 0.9383 GeV at q10, q50 and q90 alike, so nearly all of these
energies are rebuilt. The PHKMC1 checks therefore use |p| instead of `mcpart_e` where it matters.
The old `e_at_most_particle_energy` (0.988) is kept, but it is loose for e+-.

### PHKLUS context

The reader source labels `wcth` and `wphi` as cluster widths (`src/banks/PHKLUS.cpp`), and the
header labels them as energy-weighted directions. The result of the layout from the data settles
it: they range over 0.002 to 0.52 and 0.009 to 0.41 and do not correlate with X (r = -0.01), so
the source comment is right.

### Open questions

- What selection made the mini-DST drop PHKMC1 banks (own-id gaps) and MCPARTs?
- Which simulated volume do the forward surfaces bound (r_xy = 12.000 cm for |z| 29.7 to
  43.0 cm, r_xy = 10.500 cm out to |z| = 73 cm, the plane |z| = 29.70 cm)?
- What point is X for the 3.9% of in-LAC entries where it is neither XT nor the parent's XT? For
  charged parents it lies near the parent's path, which fits secondaries produced along the track.

## Own-id rank and deleted banks

The measurements here use the same 12,000 MC records of the working sample, on which the specs
above pass every expectation.

### Expected results, written before the verify runs

New PASS1 expectations:

- `own_id_ranks_phklus_then_mcpart`: sorted by own id within a record, the (PHKLUS id, MCPART id)
  pairs strictly increase in lexicographic order. Expected to pass on every entry, since no
  failure is found in 866,009 consecutive steps.
- `holes_inside_a_cluster_sit_on_absent_mcpart_ids`: for two consecutive own ids a < b of one
  cluster with b - a > 1, at least b - a - 1 MCPART ids strictly between the two MCPART ids are
  absent from the record. Expected to pass on every entry (13,055 of 13,055 holes).

New PASS2 expectation:

- `own_id_ranks_phklus_then_mcpart`: the same rule read from the pass-2 side, with the MCPART id
  joined from pass 1 by own id. Expected to pass on every entry.

All earlier expectations should pass unchanged.

### Results

Both specs cover every byte without overlaps, and every expectation passes on the working
sample. The three new ones pass on every entry, as expected. Negative controls show that the
new checks can fail: requiring the MCPART order to descend inside a cluster passes only 0.454 of
entries, and requiring 300 more absent MCPART ids than holes fails 4,660 entries. The layout and
the labels are unchanged. All eight fields stay confirmed.

### The own id ranks the (PHKLUS id, MCPART id) pairs

Own ids follow PHKLUS order (see Structure). Inside a cluster they also follow MCPART order:
sorted by own id, the MCPART id increases at every step inside one cluster. Together, the
(PHKLUS id, MCPART id) pairs strictly increase in lexicographic order in all 866,009 steps of all
11,999 records, and each pair occurs once. The MCPART-first order holds for only 71% of steps.
The producer therefore looped over clusters in increasing id, and within a cluster over its
particles in increasing MCPART id, giving each new bank the next id. The own-id order is the
creation order, and the "head, then descending" order of both passes fits a key chain in which
each new bank is linked in right after the head.

The own id is not the twin MCPNT id, and it does not follow its order: inside a cluster the twin
MCPNT id decreases at 77% of steps.

### Holes in the own ids are banks deleted with their MCPART

The rank rule fixes where a missing bank was. A hole of h own ids between two entries of the same
cluster stands for h banks of that cluster whose MCPART ids lie strictly between the two MCPART
ids. Counting the MCPART ids in that interval that are absent from the record gives:

- There are 13,055 such holes (median h = 2, at most 43). Every one has at least h absent MCPART
  ids in its interval (`holes_inside_a_cluster_sit_on_absent_mcpart_ids`).
- The test bites only where the interval is short. 97% of the holes span more than 100 MCPART ids,
  against 30% of the steps without a hole, and such long intervals almost always hold absent ids.
  For the 446 holes with a span of at most 100, a step without a hole and the same span holds even
  one absent id in only 6 to 30% of cases. That null predicts about 130 of the 446 to pass, and
  all 446 pass. A control that counts present ids instead fails only 114 entries, which shows
  that the long intervals carry no information.

So a PHKMC1 bank vanished with the MCPART it pointed to, which is the deletion the compressor memo
describes ("Jazelle will delete a bank pointing to a bank which has been deleted"). The rule that
picked the deleted MCPARTs belongs to MCPART and is still open.

### Unlinked clusters: mostly overlaid background

H-K6 above read the 37% of PHKLUS clusters without a PHKMC1 entry as possibly overlaid
background. The rank rule tests this. A cluster that lost all its banks leaves an own-id gap
between its linked neighbours. A cluster that never had a bank leaves none. The table classes
the PHKLUS-id range between two consecutive linked clusters:

| between the two linked clusters | own-id gap present | slots |
|---|---|---|
| nothing (adjacent ids) | 29.3% | 196,579 |
| one present unlinked cluster, no absent id | 82.4% | 5,644 |
| any number of present unlinked clusters | 43 to 50% | 76,183 |
| absent PHKLUS ids only (1, 2 to 3, 4 to 10, > 10) | 16.9%, 12.0%, 10.6%, 10.8% | 114,232 |

For the lone unlinked clusters, the gap grows with the cluster's eraw (r = 0.453 against log eraw,
shuffled -0.016). The mean gap is 0.41 own ids below 0.02 GeV, 3.3 at 0.05 to 0.2 GeV and 10.8
above 1 GeV. Below 0.02 GeV the gap rate (28.5%) equals that of adjacent linked clusters. The
gaps do not show that the unlinked clusters themselves lost their banks, because a hole between
two linked clusters can as well hold deleted banks of either neighbour. No PHKLUS status bit
separates linked from unlinked clusters: the best, bit 10, gives P(linked) = 0.35.

A direct test shows that most unlinked clusters are overlaid background. Each MC record overlays
a random-trigger event that 4 or 5 other records of the file also use (they carry the same
(run, event) label), so a cluster made only of overlay reappears bit for bit in those records.
In record 174 of `qf1569`, label (33344, 1693), the hardest unlinked clusters (0.53, 0.44, 0.24,
0.16, 0.15 and 0.15 GeV) all reappear in records 74, 274 and 372. Over two full MC files (60,265
records, 3.28 M clusters):

| cluster energy | unlinked clusters that are identical copies | linked clusters that are identical copies |
|---|---|---|
| < 0.02 GeV | 93% | 1.5% |
| 0.05 to 0.2 GeV | 67% | 0.1% |
| 0.2 to 1 GeV | 73% | 0.0% |
| > 1 GeV | 73% | 0.0% |

74% of the unlinked energy is pure overlay. An overlay cluster that also picked up simulated
energy does not match, so these fractions are lower bounds. The remaining unlinked clusters above
0.05 GeV are either overlay mixed with simulated energy or showers of deleted particles.

PHKLUS ids have holes too: a median 72% of the ids below the record's highest id are absent, in
every record. A slot that holds only absent ids has a lower gap rate (11 to 17%) than adjacent
linked clusters, so the clusters missing from the record took almost no PHKMC1 banks with them.
Whether those ids were deleted or never assigned is a PHKLUS question.

### E is an estimate on the raw scale, not an exact partition of eraw

Sum E over a cluster equals eraw within 1e-4 in only 0.15% of clusters, and eraw is below sum E
in 44%. For single-entry clusters with no own-id gap on either side (143,664), eraw/E has
q25/q50/q75 = 0.979/1.012/1.087. It narrows with energy: 0.976/1.003/1.035 at E = 0.1 to 1 GeV,
0.987/0.998/1.010 at 1 to 10 GeV, and it rises to a median 1.115 below 0.1 GeV, where noise and
overlaid energy matter. E is therefore the simulated energy the particle deposited, on the raw
cluster scale. eraw is the reconstructed sum, which adds fluctuations and other energy. The
meaning of `e` now says so. The label stays confirmed (E == ECONTRIB bit for bit, sum E vs eraw
r = 0.981).

### Open questions

- Which MCPARTs did the mini-DST delete? PHKMC1 inherits the selection, which belongs to MCPART:
  the kept set is closed under ancestry, and the deleted particles inside a cluster sit at MCPART
  ids far (> 100) from the kept ones.
- Are the PHKLUS id holes deleted clusters or ids never assigned? They took no PHKMC1 banks with
  them.
- The forward surfaces (r_xy = 12.000 cm for |z| 29.7 to 43.0 cm, r_xy = 10.500 cm out to
  |z| = 73 cm, the plane |z| = 29.70 cm) and the 3.9% of in-LAC X that are neither XT nor the
  parent's XT remain open, as above.

## Result

Each of the eight fields was checked in three independent ways. Both specs were rerun on a
holdout of 3,000 MC records of `qf1650`, a file not in the working sample. The tail bytes were
decoded a second time, independently of the specs, and tested against within-record nulls.
Alternative readings of each field were also tested. All 24 checks upheld the specs, with no field
refuted and no label lowered. All 29 PASS1 and 15 PASS2 expectations pass on the holdout with
the working-sample values. The labels are unchanged, and the spec `evidence` strings carry the
evidence that held and the corrections below.

| block | offset | type | name | meaning | label | evidence |
|---|---|---|---|---|---|---|
| PASS1 | +0 | u2 | `mcpart_id` | MCPART bank id of the linked particle (low half of `own_id << 16 \| mcpart_id`) | confirmed | Exists in MCPART in 878,008/878,008. Pairs equal the KAL-bit MCPNT pairs one to one, and X follows the momentum (cth r = 0.923) and bends as in a 0.61 T field. The high half gives 85.8 deg to the momentum. |
| PASS1 | +2 | u2 | `own_id` | PHKMC1 bank id, the creation rank of the (PHKLUS id, MCPART id) pair, with holes where banks were deleted with their MCPART | confirmed | Unique and the same set as pass 2. Its join gives X vs cluster 2.64 deg and sum E vs eraw r = 0.981 (75.7 deg and 0.436 for a random mapping), and the pairs follow the rank order in 866,009/866,009 steps. |
| PASS1 | +4 | f4 | `e` | MC-truth energy (GeV, raw PHKLUS scale) the particle and its shower deposited in the cluster, equal to MCPNT ECONTRIB | confirmed | Equals ECONTRIB bit for bit in 878,008/878,008. Sum E vs eraw r = 0.981, slope 0.996. Single-entry eraw/E median 1.00 above 0.1 GeV. |
| PASS1 | +8 | f4 | `x` | x (cm) of the LAC entry point: the front-face crossing, or XT if the particle stopped first | confirmed | 38.6% on the barrel 48-gon (apothem 192.676 cm), 40.6% in the cryostat with X == XT bit for bit in 99.1%. Only the identity axis assignment gives 2.64 deg to the cluster. |
| PASS1 | +12 | f4 | `y` | y (cm) of the same point | confirmed | Sin phi vs cluster phi r = 0.992, and swapping or flipping y gives >= 59 deg. |
| PASS1 | +16 | f4 | `z` | z (cm) of the same point | confirmed | 7.9% on the endcap planes \|z\| = 228.1258 cm, cth of X vs cluster cth r = 0.994. |
| PASS2 | +0 | u2 | `phklus_id` | PHKLUS bank id of the linked cluster (low half of `own_id << 16 \| phklus_id`) | confirmed | Exists in PHKLUS in 878,008/878,008, and every joined pair matches a KAL-bit MCPNT whose PHPOINT points at this cluster. Cluster cth vs MCPART cth r = 0.919. The high half gives 37 deg and sum E vs eraw r = 0.066. |
| PASS2 | +2 | u2 | `own_id` | PHKMC1 bank id, the key that joins pass 2 to pass 1 | confirmed | Same set as pass 1 in all 11,999 records, and the rank order holds in every step. The low half as key is 54.6% duplicated, and the key own+1 degrades the join to 6.4 deg. |

The measured geometry is a barrel front face that is a 48-sided polygon with apothem
192.676 cm (faces centred at phi = 3.75 deg + 7.5 deg k), and endcap front faces at
|z| = 228.1258 cm. Both reproduce on the holdout (apothem IQR 0.0002 cm, endcap plane at
228.1258 cm). The slope of eraw against sum E is 0.996 (0.993 on the holdout).

### Corrections

- **The hole null was overstated.** The holes section above says a no-hole step of the same span
  predicts about 130 passes for the 446 short-span holes. That figure averaged over the whole
  11 to 100 span bin, while the holes sit near its top (median span 63, against 2 for no-hole
  steps). Matched span by span, the null predicts about 295 of 446 on the working sample and 83
  of 115 on the holdout. Matched on span and local deletion density it predicts 401 of 427. All
  holes still pass, which has a chance probability of about 1e-17 under the strictest null, and
  hole intervals are a median 85% absent ids against 0% for no-hole steps. The deletion reading
  stands, with a smaller margin. The `own_id` label rests on the join physics and does not
  depend on this check.
- **The meaning of `x` simplifies the in-LAC case.** Inside the LAC X == XT for only about 58% of
  entries, and the forward entries are crossings of the r_xy = 12.000 and 10.500 cm surfaces, not
  XT. The coordinate reading is not in question.
- **The e+- figure is a pass rate over all entries.** `electrons_stop_before_the_faces` passes
  0.9997 of all entries. Among e+- entries alone 0.17% have X on a face, so the per-electron rate
  is 0.998.
- **The sum E vs eraw correlation is driven by energetic clusters.** In log space r = 0.675,
  against 0.629 for sum |p| of the linked particles. The exact ECONTRIB identity and the
  single-cluster ratios carry the `e` label.
- **The passes are stored in correlated orders.** Pairing entry i with entry i gives 8.9 deg and
  r = 0.86, which is not a null. The own-id join is still far better and alone carries the exact
  MCPNT identity. The independent decoding did not re-derive the head-deleted exception of the
  pass-2 order, but the holdout confirms it: all 107 exceptions there start at the group's
  maximum own id after an own-id gap.

### Open questions, ranked by value

1. Which MCPARTs did the mini-DST delete? PHKMC1 inherits that selection. Most unlinked clusters
   are overlay, but up to a third of those above about 0.05 GeV may be showers of deleted
   particles, whose truth link is then missing.
   The rule belongs to MCPART (the kept set is closed under ancestry).
2. The reader rebuilds omitted MCPART energies from a ptype mass table in another numbering
   (`src/banks/MCPART.cpp`, `massForPtype`). It gives e+- the K+- mass and mu+- the proton mass,
   which affects every user of `mcpart_e`. This is a reader fix to check against the JETSET 6
   table.
3. Are the PHKLUS id holes (a median 72% of ids below the highest) deleted clusters or ids never
   assigned? They took almost no PHKMC1 banks with them.
4. Which simulated volume do the forward surfaces bound (r_xy = 12.000 cm for |z| 29.7 to
   43.0 cm, r_xy = 10.500 cm out to |z| = 73 cm, the plane |z| = 29.70 cm)? This decides how to
   read X for about 2.8% of entries.
5. What point is X for in-LAC entries where it is neither XT nor the parent's XT? For charged
   parents it lies near the parent's path, which fits secondaries produced along the track.
