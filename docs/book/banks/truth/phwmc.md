---
title: PHWMC
summary: The simulated particles behind the hits of each muon-system track.
---

PHWMC attributes the hits of each muon-system track to simulated particles. There is one
bank per [PHWIC](../reconstruction/phwic.md) track: a 20-byte header followed by 8-byte
pair slots, each filled slot holding one contribution, the particle's own hits (code 0),
hits of its interaction products (code 1) or hits with no particle (code 11). The reader returns the headers as `PHWMC` and
the pairs as `PHWMCPAIR`, numbered 1 to n over the record, whose `phwmc_id` is the id of
their bank.

Unlike the relation tables, it is not stored in two passes. The linked particles are mostly
penetrating muons. The word at +4 counts the pair slots and the word at +16 the pairs that
fill the first of them. In the released files the two are equal, so every slot is filled.
One question about the header is open: whether the word at +8, always equal to the id at
+0, points to PHWIC or repeats the id.

!!! warning "Other names in jazelle 0.4.0"
    jazelle 0.4.0 calls the header words at +8 and +12 `word2` and `total_count`, and
    returns the pairs as dicts in `PHWMC.pairs` with the keys `id` (the contribution code),
    `count` (the number of hits) and `value` (the MCPART id)
    ([known issues](../../guide/known-issues.md#relation-names)).

![Byte map of PHWMC: the 20-byte header and one 8-byte pair.](../../figures/bank-phwmc.svg)

<!-- generated:bank PHWMC -->
| # | Offset | Type | Field | Python | Meaning | Basis |
|---|---|---|---|---|---|---|
| 1 | header +0 | int32 | `phwmc_id` | `id` | bank id, 1..n_phwmc in storage order | plausible |
| 2 | header +4 | int32 | `n_pairs_word1` | `word1` | number of 8-byte pair slots that follow the header | plausible |
| 3 | header +8 | int32 | `phwic_id` | `phwic_id` | id of the PHWIC bank (muon-system track) whose hits this bank attributes to MC particles | confirmed |
| 4 | header +12 | int32 | `total_hits` | `total_hits` | total number of hits of the cluster, the sum of the pair hit counts | confirmed |
| 5 | header +16 | int32 | `n_pairs` | `n_pairs` | number of pairs, which fill the first n_pairs of the word1 pair slots (1..8) | plausible |
| 6 | pair +0 | uint16 | `contribution_code` | `contribution_code` | origin of the hits: 0 the particle's own hits, 1 hits of its interaction products, 11 hits with no MC particle | confirmed |
| 7 | pair +2 | uint16 | `n_hits` | `n_hits` | number of the cluster's hits attributed to this contribution | confirmed |
| 8 | pair +4 | int32 | `mcpart_id` | `mcpart_id` | MCPART id of the particle that produced the hits; 0 for code 11 | confirmed |

Table: Fields of PHWMC.

Caveats:

- `n_pairs_word1`: It differs from n_pairs in one known header, in an unreleased reconstruction-14 MC file.
- `phwic_id`: It always equals phwmc_id, so a pointer and a copy of the own id cannot be told apart.
- `contribution_code`: Code 11 hits are most likely background. The code describes the hits, not the particle: one particle can have a code-0 and a code-1 pair in the same bank.
- `mcpart_id`: Some ids point at particles the mini-DST did not keep, so the MCPART lookup can fail.

<!-- /generated:bank PHWMC -->

<!-- generated:evidence PHWMC -->
??? note "Evidence for each field"
    Header:

    - `phwmc_id`, plausible: Equals entry + 1 in all 3,217 working, 63,052 scanned and 7,952 holdout-file headers, and the header count equals n_phwmc, which equals n_phwic in every MC record (231,030 non-holdout, 5,942 holdout). The high half is always zero. Only exact identities support it, and the value always equals offset 8.
    - `n_pairs_word1`, plausible. number of 8-byte pair slots that follow the header, the first n_pairs of them filled; equal to n_pairs in every header of the released files (1..8): Equals n_pairs in every header of every MC file: 3,217 working, 63,052 non-holdout and 7,952 holdout-file headers, 19,718 and 2,536 of the latter two with several pairs. Rejected readings: distinct MCPART ids (88%), distinct codes (94.5%), distinct non-zero ids (60-70%), code-0 pairs (49%) and PHWIC npat (62%). Distinct (code, id) contributions equal n_pairs by construction, since (code, id) is unique per bank. The only header that differs, in a reconstruction-14 MC file, has word1 5 and n_pairs 1: one pair and four slots of zeros follow, and the record is read to its last byte only when the bank takes 5 slots.
    - `phwic_id`, confirmed. id of the PHWIC bank (muon-system track) whose hits this bank attributes to MC particles; it equals phwmc_id everywhere, so a pointer and a copy of the own id cannot be told apart: Equals phwmc_id and lies in 1..n_phwic in 100% (working, non-holdout scan and holdout file). Joined by this value, the PHWIC direction agrees with the momentum of the bank's largest MC contribution with a median cos of 0.993 (null -0.0004, holdout 0.9934 with null 0.0045), and the PHPOINT track of that PHWIC has the qpinit sign in 100%. The check shows that PHWMC bank i belongs to PHWIC bank i, and it gives the same result for offset 0, so it cannot tell a pointer from a copy of the own id.
    - `total_hits`, confirmed: Equals the sum of the pair high halves in 100% of 3,217 working, 63,052 scanned and 7,952 holdout-file headers (low halves 0.5%, both halves 49%). Never below PHWIC nhitpat and equal to it in 83% (r = 0.955, null 0.005, holdout 82.9% and 0.954). The excess follows the code-1 hit count (r = 0.78, null 0.00, holdout the same). r = 0.47 with a linked muon (null -0.005, holdout 0.44).
    - `n_pairs`, plausible: Slicing with it closes every PHWMC section: 20 \* n_phwmc + 8 \* sum(n_pairs) equals the section length in every working MC record and in all 5,942 holdout-file records, and the number of pairs under each header equals it (100%). Range 1..5 in the working sample and 1..8 in the scans. Offset 4 satisfies the same identity. In the reconstruction-14 header with word1 5 it is 1, the one nonzero slot, whose hit count equals total_hits.

    Pair:

    - `contribution_code`, confirmed. how the hits relate to the MC particle: 0 = hits the particle made itself before its termination point (73% muons in the scan; the rest pi, K, p, e), 1 = hits made after that point by the products of its interaction (never a muon), 11 = hits with no MC particle (mcpart_id = 0), concentrated in the forward WIC (\|cos theta\| 0.6-0.9) and most likely background hits. It is a property of the hits, not of the particle: one particle can have a code-0 and a code-1 pair in the same bank: Values {0, 1, 11} only. Code 11 occurs exactly when mcpart_id = 0, at most once per bank, and (code, mcpart_id) is unique per bank while one particle can carry codes 0 and 1. (code == 0) against a linked muon gives r = 0.72 (holdout 0.716). Muons never have code 1 (0 of 34,053 scanned muon contributions), and the 79 pairs of neutral particles all have code 1. For barrel hadrons with both codes the code-0 hits rise with the termination radius (r = 0.836, null 0.006, holdout 0.838) while the code-1 hits fall (r = -0.35). The code-11 share rises with the polar angle of the bank (r = 0.327, null -0.018, holdout 0.370), from below 2% of the hits at \|cos theta\| &lt; 0.6 to 18-28% at 0.6-0.9, and the forward excess of data over MC PHWIC rates fits the background reading.
    - `n_hits`, confirmed: The high half sums to total_hits in 100% of the headers (3,217 working, 63,052 scanned, 7,952 holdout file, low half 0.5%), which fixes the half order as the code reads it and against the f77d82b message. Muon contributions have more hits (r = 0.578, null 0.015, holdout 0.551), and code-0 muons go from a median of 3 hits below 1.5 GeV to 11-12 above 2 GeV. Code-1 hadron counts rise with momentum (r = 0.337, holdout file 0.364 with a 2000-shuffle null sd of 0.021), and code-0 hadron counts follow the termination depth (r = 0.836).
    - `mcpart_id`, confirmed: Non-zero ids never exceed the record's largest MCPART id, and 86% are in the mini-DST MCPART list (holdout 90%), the rest pointing at particles the mini-DST did not keep. The largest contribution's momentum matches the PHWIC direction (median cos 0.993, null 0.000, holdout 0.993). Linked muons from a pi or K have the opposite code sign to the parent in 701 of 701 (charge conservation). 65% are PHCHRG imc ids against 8.7% at random, 17% are PHKLUS ids and 0.3% lie in 1..n_phchrg, so the values are MCPART ids. A 1-based list-position reading makes 59% of the code-0 links muons, against 80% for the id reading.

<!-- /generated:evidence PHWMC -->
