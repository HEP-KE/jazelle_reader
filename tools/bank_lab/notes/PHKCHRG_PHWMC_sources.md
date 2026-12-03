# PHKCHRG_PHWMC sources: PHKCHRG pass 1 and 2, PHWMC header and pairs

Documentation context for the PHKCHRG and PHWMC blocks, compiled 2026-11-17. It collects
what the archived SLD documents, the reader's code and git history, the upstream Java
reader and early hex dumps of raw MC records say about the two families, and turns that
into hypotheses to test against the data. Nothing here is a validated layout.

Path prefix: `WA/` = `https://www-sld.slac.stanford.edu/`, the SLD web site, read from an
archived copy. Reader files are cited by their path in this repository.

Quotations: the reader's code, commit messages and the hex dumps belong to the project
and are quoted directly. The archived SLD documents are paraphrased with a locator
(section, item number or template line). Template declarations are cited by their
identifiers, and one short prose quote is kept where the wording matters.

## Templates are dated hints

No PHKCHRG or PHWMC template survives. Neither is in the archived `WA/ducs/prod/` (the
`dst` and `mc` sections hold PHKMC1, PHPOINT, MCPNT, MCPART and others), the live path
`https://www-sld.slac.stanford.edu/ducs/prod/dst/phkchrg.template` returns 404
(2026-11-17), and the live `compress.html` on www-sldnt matches the archived copy. The
upstream Java reader that this reader was translated from
(`github.com/tony-johnson/Jazelle`, last commit c133050, 2021-06-18) has family classes
up to PHWIC only, and its `mdst/MINIDST.java` (created 17 Jun 2000) stops after PHKELID.
The PHKCHRG float names and the PHWMC field names in this reader were therefore chosen
by the C++ port author, not taken from SLD software. The `@see
hep.sld.jazelle.family.PHKCHRG#read` line in `include/jazelle/banks/PHKCHRG.hpp` points
to a class that does not exist upstream.

The templates below describe neighbouring banks or the Jazelle conventions. Every one
predates the 1996-98 files. Known drift between templates and disk: PHPSUM dropped a
pointer, MCPART was reordered, the PHPOINT mask order differs, and PHEVCL is 72 B on
disk against a 30 B template. The memo asks that compressed-bank templates never change
(`WA/sldwww/compress.html`, item 7), and they changed anyway. Agreement with a template
never raises a label.

| Template | Revision / date | Use for this group |
|---|---|---|
| `WA/ducs/prod/mc/mcpnt.template` | v0.01, 4 Jan 1994 (Homer) | Two-key relational table (`Key MCPART-->MCPART`, `Key PHPOINT-->PHPOINT`). Its on-disk two-pass layout is verified in commit 87df5eb. REASON bits `WIC =4`, `KAL =8` |
| `WA/ducs/prod/dst/phkmc1.template` | v0.11, 11 Apr 1994 | Two-key table (`Key MCPART`, `Key PHKLUS`) plus `E` and `X(3)`, the point where the particle first enters active KAL. Source for the LAC front-face radius |
| `WA/ducs/prod/dst/phpoint.template` | v0.02, 9 Nov 1994 | Per-particle `Pointer PHCHRG`, `PHKLUS`, `PHWIC` (for cross-checks) |
| `WA/ducs/prod/mc/mcpart.template` | v0.52, 1 Apr 1991 | `Maxid=5000`. ORIGIN bits, e.g. `NOINTER =3` (traverses the detector without interacting) |
| `WA/ducs/prod/jazelle/key.template` | v0.00, 30 Aug 1987 | A KEY is three pointers: `Data`, `Same`, `First` |
| `WA/ducs/prod/jazelle/template.template` | v2.32, 15 Oct 1989 | Variable blocks: `OFFCOUNT` is the offset of the repetition count, blocks are declared `BLOCK NAME(COUNT)`. Element types include `JZT$INTEGER2` |
| PHKCHRG, PHWMC, PHWIC, PHCHRG, PHKLUS, PHMTOC | none archived | Searched in the archived copy, on the live mirror and in the upstream Java repo |

## Sources consulted

| Source | Date / revision | What it contributes |
|---|---|---|
| `WA/sldwww/compress.html` (T. Junk), same text on `https://www-sldnt.slac.stanford.edu/sld/Home/sldwww/compress.html` | 2 Dec 1995; live copy fetched 2026-11-17 | Compressed bank list (both families), two-key rule, pointers stored as ids, variable-block rule, I*2 versus I*4 conversion |
| `WA/sldwww/cfig1.gif` | Figure 1 of the same memo | FIRST/SAME key chains, which define "natural order" |
| `WA/sldwww/mdst/mdst.html` (M. Strauss) | v1.0, 1 Mar 1994 | Bank list: PHKCHRG and PHWIC entries |
| `WA/sldwww/mdst/mdst_flow.gif` | Figure 1 of the same memo | PHKCHRG drawn as a relational table keyed to PHCHRG and PHKLUS. PHWMC drawn as a bank family in the Monte Carlo section with a pointer to PHWIC |
| `WA/sldwww/workbook/firstday.html` | page dated 31 May 1995 | IDA `INDEX` title of PHWIC |
| `WA/sldwww/ducsfiles.html` | 25 Mar 1994 | DUCS sections WIC, WMATCH, WUTIL |
| `WA/sldwww/primer/4_2beg.html`, `calorimetry.html` | server date 2 Nov 1997 | 0.6 T solenoid, LAC barrel and endcap coverage, tower sizes, WIC structure |
| `WA/ducs/prod/...` templates | see the table above | Analogs and Jazelle conventions |
| `src/banks/PHKCHRG.cpp`, `include/jazelle/banks/PHKCHRG.hpp` | commit e056ffe, 2026-04-05 | Current PHKCHRG decode and provisional names |
| `src/banks/PHWMC.cpp`, `include/jazelle/banks/PHWMC.hpp` | commit f77d82b, 2026-05-15 | Current PHWMC decode and commit-message layout |
| `src/banks/MCPNT.cpp`, commit 87df5eb | 2026-05-15 | The one verified two-pass relational layout |
| `src/JazelleFile.cpp`, `src/PHMTOC.cpp` | jazelle 0.4.0 | Stream order, pass handling, TOC order |
| `include/jazelle/banks/PHCHRG.hpp`, `PHKLUS.hpp`, `PHWIC.hpp` | 62dc080, 2026-04-05 | Context field names (`hlxpar`, `imc`, `cth`, `phi`, `wcth`, `wphi`, PHWIC `nhit`) |
| `src/sld_resurrect/kinematics.py` (`build_tracks`) of `github.com/HEP-KE/sld-resurrect` | dcfaaeb, 2026-07-07 | hlxpar convention used in the analysis |
| Hex dumps of raw MC records, with early reader decodes | 2026-07-06 | Raw PHWMC banks, MCPNT ordering, one PHKCHRG decode |
| Upstream Java (`github.com/tony-johnson/Jazelle`): `jazelle/src/main/java/hep/sld/jazelle/mdst/MINIDST.java`, `PHMTOC.java`, `family/PHWIC.java` | c133050, 2021-06-18 | No PHKCHRG or PHWMC code. TOC field `NPhWMC`. PHWIC accessors (`nhit`, `nhitpat`, `hitsused`, `phwicid`) |

## Shared packing rules

These come from the compressed mini-DST memo (`WA/sldwww/compress.html`, 2 Dec 1995)
unless stated otherwise.

- **Both families are compressed.** PHKCHRG and PHWMC are in the list of compressed
  banks (section "What It Is"). The memo says nothing else about either.
- **Two-key rule** (section "Keys", the paragraph after Figure 1). The bank body and the
  first key are "written out in the natural order imposed by the first key". A
  second list follows with the bank's own id and the second key's bank id, packed as two
  I*2, in the natural order of the second key. The SAME and FIRST pointers are rebuilt
  from this order.
- **Natural order** means Jazelle's key chains (`WA/sldwww/cfig1.gif`, `key.template`):
  entries that share a key value sit together on a SAME chain, and the groups follow
  the FIRST chain. Nothing promises ascending key values.
- **Byte order of the two I*2.** The memo names the own id first and the key second.
  The verified MCPNT layout (commit 87df5eb) has the opposite byte order: "+0..+1 uint16
  MCPART_id", "+2..+3 uint16 MCPNT_id", and the same for pass 2 with PHPOINT. The prose
  order does not give the byte order. On the VAX the first I*2 of a pair sits at the
  lower address, which is the low half of the little-endian word.
- **The rule in raw data.** In the MCPNT pass-1 hex dumps of raw MC records the entries
  are grouped by the MCPART key, and the own ids are not sorted. Event 7 has keys 122,
  122, then 119, 119, 119 with own ids 172, 177, then 121, 169, 144. Event 2 has keys
  72, 72, then 45, 45, 45.
- **Pointers are stored as bank ids** (assumption 5 and the PHPOINT section). PHPOINT
  stores them as I*2. A bank that points to others comes after them in the record
  (PHPOINT section).
- **Variable blocks.** The size of a variable block is stored first, at a fixed place,
  so the converter can read it before the block (section "The Converter").
- **I*4 versus two I*2.** Replacing an I*4 by two I*2 changes the VAX to IBM conversion
  and once broke it (item 7). A pair of half-words is a deliberate template choice.
- **Many-to-many links** should use relational tables (item 9).

## PHKCHRG (data and MC; 16 B pass 1 and 4 B pass 2 per entry)

### What the documents say
- The mini-DST memo describes PHKCHRG as the relational table between PHKLUS clusters
  and PHCHRG tracks, naming PHKLUS first (`WA/sldwww/mdst/mdst.html`, PHKCHRG entry,
  1 Mar 1994).
- Figure 1 of that memo (`mdst_flow.gif`) draws PHKCHRG as a relational table with key
  arrows to PHCHRG and PHKLUS and no link to the MC banks. It does not show which key
  comes first.
- Names do not settle the key order: MCPNT and PHKMC1 both declare `Key MCPART` first,
  although MC is the first name part of MCPNT and the second of PHKMC1.
- No document describes the 12 data bytes of pass 1. The size allows three 4-byte
  elements, Real or Integer.
- Under the two-key rule, a pass-1 word is (own id << 16) | first-key id, a pass-2 word
  is (own id << 16) | second-key id, and every own id appears once in each pass.
- Detector scale (primer, server date 2 Nov 1997): a 0.6 Tesla solenoid
  (`4_2beg.html`); the LAC sits inside the solenoid, the barrel covers about 80% of
  the solid angle and the endcap LAC covers 8 deg < theta < 35 deg, so the boundary is
  near |cos theta| = 0.82 (`calorimetry.html`). Barrel EM towers span 33 mrad in phi
  (192 in azimuth) with 34 polar towers per half barrel. The endcap has 192 towers in
  azimuth at large angles, falling to 96 and 48 near the beam, and 17 polar segments.
  These sizes set the expected width of angular residuals. No archived document gives
  the LAC radius or face position. The assumed starting values (r ~ 180 cm,
  |z| ~ 228 cm) should be measured, for example from the PHKMC1 `X(3)` entry points.
- Track parameters: `hlxpar = [phi, 1/pt, tan(lambda), x, y, z]` with 1/pt signed
  (`include/jazelle/banks/PHCHRG.hpp` and `kinematics.build_tracks`). PHCHRG also has
  `imc`, commented as the matching MCPART. PHKLUS has geometric (`cth`, `phi`) and
  energy-weighted (`wcth`, `wphi`) centroids, `eraw`, and a `status` commented as
  barrel versus endcap. All of these are reader names, and only some are validated.

### Current decoder
- `src/JazelleFile.cpp` (`parseMiniDst`, after MCPNT): pass 1 keys each entry by
  `(word >> 16) & 0xffff`, comment "Pass 1: Main Data & Track Key". Pass 2 splits each
  word into `id = (word >> 16)` and `phklus_id = word & 0xffff`, comment "Pass 2:
  Cluster Key", and attaches it with `find(id)`.
- `src/banks/PHKCHRG.cpp` (e056ffe): `phchrg_id = header & 0xffff`, then
  `match_distance`, `delta_phi`, `delta_theta` as VAX floats. It returns 16.
- `PHKCHRG.hpp` comments: "Overall spatial match distance or probability ?",
  "Azimuthal angular residual ?", "Polar angular residual ?". Its brief says "Relational
  table PHKLUS to PHCHRG", the reverse of the decode, which names the pass-1 key
  `phchrg_id`.
- The e056ffe message, "add C++ definitions for PHBM, PHKCHRG, PHPOINT, and PHEVCL",
  gives no derivation.
- `phklus_id` has no initial value. When a pass-2 own id has no pass-1 partner, the
  reader output holds garbage (an early decode of an MC record shows -690612464). Use
  the raw bytes.

### Evidence from early dumps of MC records
- One MC record (event index 1) has two entries: id [1, 2], pass-1 key [3, 7],
  pass-2 key [15, 109], f1 [0.9806, 0.4141], f2 [-0.4446, -1.8778], f3 [-0.2639,
  0.9358].
  - A pass-2 key of 109 is large for a PHCHRG id and normal for a PHKLUS id. This
    weakly supports the reader's key assignment.
  - f1 is not the plain quadrature sum of f2 and f3 (0.98 against 0.52, 0.41 against
    2.10).
  - |f2| = 1.88 is large for a residual in radians. Centimetres or a pull fit better.
  - This is two entries from one event.
- In one dump the PHKCHRG to PHBM offset gap is 40 B for two entries, which matches
  16 + 4 B per entry.
- One early reader decode is misaligned (own ids 113 to 137, keys up to 1407, -999
  sentinels in the floats). It dates from before f77d82b, when PHWMC was not parsed
  and the reader's PHKCHRG offset fell inside MCPNT. Ignore it.

## PHWMC (MC only; 20 B header and 8 B per pair)

### What the documents say
- The memo lists PHWMC among the compressed banks and says nothing more about it
  (`compress.html`).
- Figure 1 of the mini-DST memo (`WA/sldwww/mdst/mdst_flow.gif`, 1 Mar 1994) draws
  PHWMC as a family of banks (stacked rectangles, not the rounded relational-table
  symbol) inside the Monte Carlo section. It has one outgoing solid arrow, a pointer
  to PHWIC. Read together with the pointer-as-id rule, one header word is probably a
  PHWIC bank id, and PHWMC is probably the MC truth record of one PHWIC bank.
- PHWIC is the muon identification bank: one bank per identified muon, attached to
  PHCHRG tracks (`mdst.html`, PHWIC entry). The 1995 workbook's IDA `INDEX` titles it
  WIC muon id information for PHTRK (`firstday.html`). PHPOINT carries
  `Pointer PHWIC` (`phpoint.template`). The DUCS section WMATCH matches WIC to CDC
  tracks (`ducsfiles.html`, 25 Mar 1994).
- MC truth from another bank: MCPNT REASON bit `WIC =4` marks an MCPART whose WIC hits
  contributed to that particle (`mcpnt.template`, v0.01).
- In the TOC, `n_phwmc` comes right after `n_phwic` (`src/PHMTOC.cpp`, indices 5
  and 6; upstream `PHMTOC.java` names it `NPhWMC`).
- Stream position: after PHPOINT and before MCPNT (commit f77d82b). This fits the rule
  that a bank with pointers follows the banks it points to.
- WIC structure (primer, chapter V of `calorimetry.html`): 14 steel plates 5 cm thick
  with streamer-tube planes between them, 1 cm copper strips read out digitally, and
  tower segmentation following the LAC. A muon therefore leaves at most a few tens of
  hits.
- Jazelle variable blocks (`template.template`): a repetition count at a fixed offset
  (`OFFCOUNT`) followed by `BLOCK NAME(COUNT)`. The memo's converter rule puts a
  block size first. Both fit a count word in front of the pair block (`+16`), and
  either could explain a duplicated count (`+4`).

### Current decoder and the half-order dispute
- The commit message of f77d82b (2026-05-15) gives this layout: "+4 int32 word1
  (mirrors n_pairs)", "+8 int32 word2 (purpose unclear)", "+12 int32 total_count (sum
  of pair.count across all pairs)", "+16 int32 n_pairs". The pair is "+0 uint16 count",
  "+2 uint16 id", "+4 int32 value". It was checked as a byte budget only: "verified
  across 5 banks in 4 events".
- `src/banks/PHWMC.cpp` from the same commit reads the first pair word as one I*4:
  `pr.count = (packed >> 16) & 0xffff` (bytes +2..+3) and `pr.id = packed & 0xffff`
  (bytes +0..+1). The message puts count at bytes +0..+1 and the code puts it at
  +2..+3. That is the dispute.
- `PHWMC.hpp` comments: count is "probably a hit count or weight", id "probably an
  MCPART or PHWIC bank id", value "probably an MCPART id, energy code, or sub-count".
  The struct brief reads "PHWIC <-> MC relation bank (template not yet sourced)".
- Commit 1168248 (2026-05-15) renamed the binding from PHKWMC to PHWMC.
- The reader keys the family by the full I*4 at +0, with no mask. PHPSUM, PHCHRG,
  PHKLUS and PHWIC have the same id word (upstream `MINIDST.java` reads an I*4 id,
  then the body). PHKCHRG and MCPNT instead pack their own id into the high half.

### Evidence from early dumps (read by hand)
| Record | Bank | +0 | +4 | +8 | +12 | +16 | Pairs (packed word, value) |
|---|---|---|---|---|---|---|---|
| event 7 | 1 | 1 | 2 | 1 | 8 | 2 | (0x00070000, 40), (0x0001000b, 0) |
| event 7 | 2 | 2 | 2 | 2 | 9 | 2 | (0x00080000, 58), (0x0001000b, 0) |
| event 11 | 1 | 1 | 1 | 1 | 12 | 1 | (0x000c0000, 413) |
| event 11 | 2 | 2 | 1 | 2 | 6 | 1 | (0x00060000, 413) |

MCPNT starts right after the last bank in both records (0x00010112 and 0x0001003c).
Event 2 has no PHWMC. In all four banks:
- word1 (+4) equals n_pairs (+16), and word2 (+8) equals the own id (+0);
- the high halves sum to total_count (7 + 1 = 8, 8 + 1 = 9, 12, 6) and the low halves
  do not (11, 11, 0, 0). These examples favour the code's half order over the commit
  text;
- `value` is a small integer (40, 58, 413) or 0. When it is 0, the low half is 11 and
  the high half is 1;
- both event-11 banks point to the same value, 413.

Four banks decide nothing. The full-sample identity test is hypothesis W3 below.

## Testable hypotheses

Labels follow the lab rules. Confirmed requires a physics check that beats the shuffled
null. Plausible requires a data-derived consistency check.

### PHKCHRG

| ID | Block, offset | Likely type | Hypothesis | Check that could confirm it |
|---|---|---|---|---|
| K1 | PASS1 +0 | bits32: hi u2, lo u2 | hi = own id, lo = first key = a PHCHRG id | lo in `lookup('phchrg_id')` for every entry, and the rate of `lo > n_phchrg` is 0. Run the same test against `phklus_id` to show the alternative fails more often. hi unique within the record |
| K2 | PASS2 +0 | bits32: hi u2, lo u2 | hi = own id, lo = second key = a PHKLUS id | lo in `phklus_id`. The set of pass-2 hi equals the set of pass-1 hi in each record (an exact count relation) |
| K3 | PASS1/PASS2 order | n/a | Natural-order rule: equal pass-1 keys are contiguous, and equal pass-2 keys are contiguous | Count records that break the grouping (expect 0). Then check whether the groups ascend, descend or follow the FIRST chain. MCPNT is grouped but its own ids are unsorted |
| K4 | PASS1 +4, +8, +12 | f4 (check the VAX F exponent profile) | Three Real elements, not integers | Profile: exponent bytes in the normal float range, no small-integer pattern, no -999 sentinel |
| K5 | PASS1 +8, +12 | f4 | Residuals between the PHCHRG helix at the LAC face and the linked PHKLUS centroid: one in phi, one in theta (or cos theta, or z). Units are radians, cm or pulls | Extrapolate `hlxpar` in 0.6 T (R[cm] ~ 555.6 * pT[GeV]) to the barrel cylinder or the endcap plane. Correlate with dphi and dtheta against `phklus_phi`/`cth` and `wphi`/`wcth`. r must beat the null that reshuffles cluster partners within the record. A slope near 1 means radians, near the face radius means cm (r dphi). Widths of a few times 33 mrad are expected. Fix the field sign from whichever choice gives the narrower residual |
| K6 | PASS1 +8 | f4 | Alternative to K5: f2 is computed from a straight-line or IP direction, so it carries the bending | Strong correlation of f2 with `charge * |1/pt|` (`hlxpar[1]`). A residual from proper extrapolation shows none |
| K7 | PASS1 +4 | f4 | f1 is (a) a match distance or chi2 >= 0 that grows with f2^2 + f3^2 but is not their plain quadrature sum (the two-entry dump above); (b) E/p or the track's share of the cluster energy; or (c) a probability in [0, 1] | (a) f1 >= 0 always, with a Spearman correlation against f2^2 + f3^2 that beats the null. (b) Correlation with `phklus_eraw / p_track`; for sharing, the sum of f1 over the entries of one cluster equals 1 (exact relation). (c) Range [0, 1] with a pile-up near 1 |
| K8 | keys (MC) | n/a | The track's MC particle (`phchrg_imc`) is among the MC contributors to the linked cluster | Match rate against PHKMC1 (MCPART, PHKLUS) pairs once PHKMC1 is decoded, or against MCPNT entries with the KAL bit for that MCPART. It must beat the shuffled-partner null. This independently checks K1 and K2 |
| K9 | keys | n/a | Track-cluster pairs that share one PHPOINT (that PHPOINT points to both) appear in PHKCHRG | Fraction of PHPOINT (PHCHRG, PHKLUS) pairs found in PHKCHRG, against shuffled pairs. PHPOINT has to be read with the reader, since it is not in the sample context |
| K10 | all | n/a | Data and MC share the layout | The `--kind data` and `--kind mc` profiles agree, and K1 to K5 hold in each kind separately |

### PHWMC

| ID | Block, offset | Likely type | Hypothesis | Check that could confirm it |
|---|---|---|---|---|
| W1 | HEADER +0 | i4 | Own bank id, 1..n_phwmc, consecutive within the record | Exact count relation: sorted ids = 1..n_phwmc |
| W2 | HEADER +16 | i4 | Repetition count of the pair block | Already exact (bank size = 20 + 8 * n_pairs, tail structure check) |
| W3 | HEADER +12 and PAIR +0 | i4; PAIR word = hi u2, lo u2 | total_count = sum of count, with count in the high half (bytes +2..+3, as the code has it) | The exact identity on every bank fixes the half order. If only the low half satisfies it, the commit text is right. The four dumped banks favour the high half |
| W4 | HEADER +4 | i4 | word1 is (a) a leading copy of the block count for the converter (memo rule), so always n_pairs; (b) the number of distinct `value`s, 0 included; (c) the number of distinct non-zero MCPARTs, which dumped event 7 already contradicts (word1 = 2 with values 40 and 0) | Search the whole working sample for banks with word1 != n_pairs and test (b) on them. If none exist, word1 = n_pairs stays a count relation, plausible at most |
| W5 | HEADER +8 | i4 | word2 is the PHWIC bank id (the pointer in Figure 1) | 1 <= word2 <= n_phwic, n_phwmc <= n_phwic, and word2 unique within the record. `n_phwic` is not in the sample: join the census tables. If word2 always equals the own id, the two cannot be told apart without PHWIC content (W8) |
| W6 | PAIR +4 | i4 | `value` is an MCPART id, or 0 for hits without an MC parent | value in `lookup('mcpart_id')` or 0. Physics: the referenced MCPARTs are enriched in \|ptype\| = 13 and have harder momenta than the record's charged MCPARTs, beating the null. Z -> qqbar MC has few muons, so the enrichment is a sharp test. ORIGIN bit `NOINTER` (template bit 3, a dated hint) should also be enriched |
| W7 | PAIR, the half that sums to total_count | u2 | count = WIC hits from that MC particle | Range of a few to tens of hits. Cross-bank: total_count equals PHWIC `nhit` (or `nhitpat`, or the popcount of `hitsused`) of the PHWIC bank named by word2 |
| W8 | PAIR, the other half | u2 | Unknown: a hit-source code (0 when hits are attributed to `value`, 11 in the dumped banks when value = 0, which might mean overlaid background or noise), a WIC layer index (0 to about 14), or a barrel/endcap flag | Its distribution conditional on value = 0 against value != 0. Its range and constancy within a bank |
| W9 | whole bank (MC truth) | n/a | The MCPART with the largest count is the true particle of the track that the PHWIC is matched to | For PHWIC id word2, find the PHPOINT pointing to it and that PHPOINT's PHCHRG. Its `imc` should equal the dominant `value`, and an MCPNT entry (MCPART = value, that PHPOINT) should have REASON bit 4 (WIC) set. Both rates must beat the shuffled null |

## Practical notes for decoding

- The working sample stores `n_phwmc` but not `n_phwic`. The census tables
  (`bank_lab.census`, one parquet table per raw file) have `n_phwic` (and every other TOC
  count) per `(file, index)`. Join on the working sample's keys only. The census
  directory may also list holdout files, and they must not be read.
- PHWIC, PHPOINT and MCPNT contents are not in the sample context. The reader decodes
  all three, so open the raw files of working-sample records with `jazelle`. Read
  `phwicid` and the other PHWIC names as provisional.
- PHKCHRG output from the reader can carry an uninitialised `phklus_id`. Test the key
  rules on the raw `phkchrg_bytes`.
- Two banks of event 11 point to the same MCPART (413). Either one track has two PHWIC
  banks (barrel and endcap patterns, for example) or two tracks share a particle. The
  W5 and W9 checks will show which.

## Gaps in the documentation

- No PHKCHRG, PHWMC, PHWIC, PHCHRG, PHKLUS or PHMTOC template survives in the archived
  copy, on the live mirror or in the upstream Java reader.
- No document gives the meaning, units or sign convention of the three PHKCHRG floats.
  The reader's names are guesses marked with question marks.
- No document describes PHWMC beyond its name, its place in the MC section and its
  pointer to PHWIC. The low half-word of each pair has no documented candidate at all.
- The archived documents give neither the LAC face position nor the sign of the
  solenoid field. Both have to come from the data.
- The WIC and WMATCH DUCS help libraries and source code were not archived.
