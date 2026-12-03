# PHKMC1 sources: PHKMC1_PASS1, PHKMC1_PASS2 (MC only)

Documentation context for the calorimeter-cluster to MC-particle relation table,
compiled 2026-11-17. It collects what the archived SLD documents, the reader and
earlier hex dumps of raw MC records say about PHKMC1, and turns that into
hypotheses the data can test. Nothing here is a validated layout. Short quotes
are verbatim from the source.

`WA/<path>` below stands for the archived SLD web page
`https://www-sld.slac.stanford.edu/<path>`. Reader paths are relative to the
jazelle_reader repository and refer to jazelle 0.4.0.

## Templates are dated hints

Every template below predates the 1996-98 files and may not match the disk.
Known drift between templates and disk: PHPSUM dropped a pointer, MCPART was
reordered, the PHPOINT mask order differs, and PHEVCL is 72 B on disk against a
30 B template. The compressor memo itself says a template change forces matching
changes in the hard-wired packing code (`WA/sldwww/compress.html`, assumption 7:
"Templates defining the banks listed above do not change."). Agreement with a
template never raises a label.

| Template | Revision / date | Status for this group |
|---|---|---|
| `WA/ducs/prod/dst/phkmc1.template` | v0.11, 11 Apr 1994 (HOMER); v0.00 07 Nov 1989, v0.10 02 Jul 1991 (RICHARD) | The only PHKMC1 description. Owner R. Dubois |
| `WA/ducs/prod/mc/mcpnt.template` | v0.01, 04 Jan 1994 (Homer) | Sister two-key MC relation table (MCPART to PHPOINT) |
| `WA/ducs/prod/mc/mcpart.template` | v0.52, 1 Apr 1991 (RXD) | ORIGIN bits of the key target |
| `WA/ducs/prod/jazelle/key.template` | v0.00, 30 Aug 1987 | Jazelle KEY block (DATA, SAME, FIRST pointers) |
| PHKLUS, PHKCHRG, PHMTOC templates | none archived | Live mirror `https://www-sldnt.slac.stanford.edu/sld/Home/ducs/prod/dst/phklus.template` and `.../phkmc1.template` return 404 (fetched 2026-11-17) |

## Sources consulted

| Source | Date | What it contributes |
|---|---|---|
| `WA/ducs/prod/dst/phkmc1.template` | v0.11, 11 Apr 1994 | Keys and the two data words E, X(3) |
| `WA/sldwww/compress.html` (T. Junk) | 2 Dec 1995 | Two-key packing rule, key ordering, id ranges, bank deletion |
| `WA/ducs/prod/mc/mcpnt.template` | v0.01, 04 Jan 1994 | REASON bit KAL, ECONTRIB |
| `WA/ducs/prod/mc/mcpart.template` | v0.52, 1 Apr 1991 | ORIGIN bits for shower and swimmer particles |
| `WA/ducs/prod/jazelle/key.template` | v0.00, 30 Aug 1987 | SAME and FIRST chains |
| `WA/HELP/@PRODJAZELLE%3aJAZELLE.HLB/JBADD/index.html` | undated help page | Default bank-id assignment, 16-bit id range |
| `WA/sldwww/primer/calorimetry.html` (SLD primer 4.2.3) | undated | LAC barrel/endcap coverage, segmentation, 0.6 T field |
| `WA/sldwww/taus/taulife/section3_3.html` | undated paper draft | LAC EM depth (21 X0), 2.75 mm argon gaps |
| `WA/sldwww/RECON12.HTML` (E. Vella, KAL section) | page signed R. Dubois, 2 Feb 1996 | MC EM showers use the GFLASH parametrization |
| `WA/sldmcwww/mc/farm.html` | updated May 1994 | MC events carry overlaid random-trigger background |
| `WA/sldmcwww/mc/status.html` | 1996-1999 processing lists | "KAL flawed" and "KAL fixed" R15 MC productions in 1998 |
| `WA/sldwww/talks/langston/lum_review/tsld003.htm`, `tsld004.htm`, `tsld007.htm` (M. Langston) | undated, after VXD3 by content | LUM position and acceptance |
| `src/JazelleFile.cpp` | jazelle 0.4.0 | MCPNT and PHKCHRG two-pass readers. No PHKMC1 step |
| `src/banks/MCPNT.cpp`, `src/banks/PHKCHRG.cpp` | jazelle 0.4.0 | Id packing in the pass-1 header word |
| `src/banks/PHKLUS.cpp`, `include/jazelle/banks/PHKLUS.hpp` | jazelle 0.4.0 | PHKLUS field meanings (the two disagree) |
| `src/PHMTOC.cpp` | jazelle 0.4.0 | `n_PhKMC1` is TOC count index 10 |
| `tools/bank_lab/bank_lab/config.py` (`TAIL_SIZES`) | bank lab | Lab block sizes 20 B + 4 B per bank |
| Hex dumps of raw MC records | by 2026-07-06 | Raw MC tails with PHKMC1, labelled here by the number of the notebook cell that printed them (cells 21, 27, 28, 30, 41, 60, 64, 72, 75) |
| arXiv:2609.25061 v1 (LaTeX source) | 2026-09 | MCPART content: GEANT secondaries, termination points |
| INSPIRE record of D. Axen et al., NIM A328 (1993) 472, DOI 10.1016/0168-9002(93)90664-4 | 1993 | LAC reference. The abstract gives no dimensions |

The live mirror copy of `primer/calorimetry.html` also returns 404. No archived or
live source gives the LAC inner radius or the endcap z position in numbers, so the
geometry must come from the data.

## What the documents say

### The bank
- Purpose (`phkmc1.template`, v0.11): "Cluster-MC relation", described in the header
  as a table relating KAL DST clusters to MC parents.
- Declaration: `Bank PHKMC1 Context=DST Maxid=1000`.
- First key: `Key MCPART --> MCPART` with comment "Monte Carlo parent particles".
- Second key: `Key PHKLUS --> PHKLUS` with comment "Associated cluster".
- Data: `Real E` "Energy contributed by this particle" and `Real X(3)` "position
  where particle 1st enters active KAL". That is 4 floats, 16 B, which leaves 4 B of
  the 20 B pass-1 entry for the packed ids.
- PHKMC1 is in the 1995 compressed bank list (`compress.html`, bank table). Nothing
  else in the archive mentions it (case-insensitive search of the archived
  www-sld.slac.stanford.edu and slacvx.slac.stanford.edu pages: the template,
  `compress.html` and its `.ps` copy only).

### The two-key packing rule (`compress.html`, 2 Dec 1995)
- "A bank with two keys (MCPNT, for example) can be handled analogously."
- Pass 1: "Most of the bank (including the first key)" is written in first-key order.
  The ordering principle: "write the banks out in the natural order that the key
  imposes", so that SAME and FIRST pointers come from position, not storage.
- Pass 2: own ids with the second key's target id, "two I*2's to save space",
  "written in the natural order of the second key."
- Ids, not positions, restore the bank order: "each bank already comes with its own
  ID". This is why own ids need not be 1..n.
- Deletion leaves holes: "Sometimes Jazelle will delete a bank pointing to a bank which
  has been deleted" ("this happens with MCPART"). A PHKMC1 bank whose MCPART was dropped
  would vanish with it, which could explain gaps in the own ids.
- Relation tables are the intended form for many-to-many links: "To express many-to-one
  or many-to-many relationships, relational tables should be used."
- Id width: MCPART "The maximum bank ID is 5000, and can fit in 13 bits" (assumption 1
  requires MCPART id < 8192). Packing caution: "Likewise do not swap an I*4 for two
  I*2's." The VAX bytes are the same for a packed I*4 and two I*2's, so the data cannot
  tell which the compressor used.

### Jazelle key and id conventions
- KEY block (`key.template`, 1987): `Same` is "Pointer to next occurence of key with same
  value" and `First` is "Pointer to next first occurence of a key". Pass order therefore
  follows the FIRST chain across targets and the SAME chain within one target. No archived
  page states the order in which new entries are linked into these chains.
- Bank ids (`JBADD` help): ids satisfy "(0 < ID < 2**16)", and by default a new bank is
  "linked onto the end of the family with ID one greater" than the last. Own ids are then
  creation order, with holes where banks were deleted.

### The sister table MCPNT (`mcpnt.template`, v0.01, 1994)
- Two keys, MCPART then PHPOINT, with `ECONTRIB` "Energy contributed by MCPART to KAL
  cluster".
- REASON bit `KAL=8`: "This MCPART contributed energy to the KAL cluster".
- MCPNT relates a particle to a reconstructed PHPOINT, while PHKMC1 relates it to a
  cluster. PHPOINT carries a PHKLUS pointer (`include/jazelle/banks/PHPOINT.hpp`), so
  each KAL-bit MCPNT could have a PHKMC1 twin (see H-E2).

### Key-target particles (`mcpart.template`, v0.52, 1991, and the memo)
- ORIGIN bits that touch the calorimeter: `KALTOCDC=11` "Shower particle albedo from KAL
  back into CD", `EMAXTERM=15` "EM shower AXis TERMinated for sufficient depth",
  `Swum=20` "this particle was produced by the swimmer".
- The memo: "This does not hold true for particles of type 98, GEANT shower axes."
  Shower-axis pseudo-particles may therefore appear as PHKMC1 key targets.
- Parnassus paper (arXiv:2609.25061 v1, LaTeX source line 264): MCPART holds "particles
  produced during detector simulation". Line 270: the MCPART positions "correspond to
  particle termination points, associated with a decay or interaction". There is no
  production vertex, but a daughter's production point is its parent's termination point.
- Lepton and nucleon codes are identified (codes 7-10 e, nu_e, mu, nu_mu, 41-42 p, n).
  The photon code is not documented in any source here. It could be identified from
  pi0 daughters.

### Calorimeter context
- LAC inside the solenoid: liquid argon "can reside inside the 0.6 T magnetic field of
  the SLD solenoid" (`primer/calorimetry.html`).
- Coverage: the barrel covers roughly 80% of the solid angle with 48 modules in
  azimuth, and the endcap, 16 wedge modules, covers "8 deg.<theta < 35 deg." (same
  page).
- Depth: "The first 16 layers (EM1) are readout in parallel", then 40 layers EM2, with
  2.00 mm lead and 2.75 mm argon gaps in the EM section. EM1 is about 6 X0 and EM2
  15 X0. A 2.75 mm gap plus a 2 mm plate gives 4.75 mm per EM layer, so EM1 is about
  7.6 cm and EM is about 26.6 cm deep (derived, not quoted).
- Segmentation: "In the barrel, 192 EM towers span the azimuth" (33 mrad), 34 polar
  towers per half barrel, 17 polar segments in the endcap.
- Material in front: the EM resolution "is dominated by the presence of the aluminum
  dewar in front of the calorimeter". In the endcap, extra material "causes
  preshowering". So a particle can start showering before the active argon.
- MC shower model: "The EM shower simulation is based on the GFLASH parametrization"
  (`RECON12.HTML`, Feb 1996). A parametrized shower is started where the particle enters
  the calorimeter, which fits the template's X definition.
- KAL in PHKLUS also includes the luminosity monitor: the reader labels the first two
  `elayer` entries "Lum Em1, Lum Em2" (`src/banks/PHKLUS.cpp`). The LUM consists of
  "two Bhabha counters, 1m on either side of IP" with acceptance 28 to 68 mrad
  (`lum_review/tsld003.htm`, `tsld004.htm`). MASiC was "Removed ... to accommodate VXD3"
  (`tsld007.htm`).
- Background overlay in MC: the MC farm stages "the random background overlay events"
  (`WA/sldmcwww/mc/farm.html`, May 1994). Clusters built only from overlaid real
  background would have no MC parent, so some PHKLUS ids should never appear in PHKMC1.
- MC production quality: 1998 R15.4 MC tasks are labelled "KAL flawed" and later "KAL
  fixed" (`status.html`). The raw MC files used here are `mc74_96r18` (R18) and one
  `mcwab_96r14` file, so the R15 flaw does not apply to the Z MC directly. The `mcwab`
  Bhabha file may behave differently.

### PHKLUS field meanings disagree in the reader
- `include/jazelle/banks/PHKLUS.hpp`: `cth` "Cosine(theta) of the geometric cluster
  centroid", `wcth` "Energy-weighted cosine(theta) of the centroid".
- `src/banks/PHKLUS.cpp`: `cth` "Mean cluster cos(theta), energy weighted", `wcth`
  "Width of cluster energy in cos(theta)", and `eraw` "Raw cluster energy before e/pi
  correction", `elayer` on the "MIP scale".
- The lab hint follows the header. The direction test (H-X3) should try both `cth` and
  `wcth` (and `phi`, `wphi`). A width would not correlate with the X direction.

## The reader and the lab tail

- `JazelleFile::parseMiniDst` reads MCPNT ("two-pass: Pass 1 in MCPART-key order, Pass
  2 in PHPOINT-key order") and PHKCHRG ("Pass 2: Cluster Key"), then PHBM. It has no
  PHKMC1 step, although `n_PhKMC1` is TOC count 10 (`src/PHMTOC.cpp`). In MC the
  reader's PHBM offset is therefore the start of PHKMC1.
- Id packing in the sister tables, read as a little-endian I*4:
  - MCPNT pass 1: "Packed header: (MCPNT_id << 16) | MCPART_id" (`MCPNT.cpp`). Pass 2:
    own id in the high 16 bits, PHPOINT id in the low 16 bits.
  - PHKCHRG pass 1: `phchrg_id = header & 0xffff`, own id `(word >> 16) & 0xffff`. Pass
    2: own id high, `phklus_id = word & 0xffff` (`PHKCHRG.cpp`, `JazelleFile.cpp`).
  - In both, the low half is the key target and the high half the own id. In byte terms,
    the key target is the u2 at +0 and the own id the u2 at +2.
- Lab sizes (`config.py`): `"PHKMC1_PASS1": 20` "packed ids, E, X(3); two-key relation
  table" and `"PHKMC1_PASS2": 4` "(own id << 16) | PHKLUS id".
- Size check from a raw MC dump (cell 21): "BEAM" lies 1237 B after the reader's PHBM
  offset with `n_phkmc1 = 46`, and 46 x 24 + 60 (PHBM) + 72 (PHEVCL) + 1 = 1237. So
  PHKMC1 takes 24 B per bank in total.

## Earlier raw dumps (six MC events)

Every distinct PHKMC1 block in the hex dumps of raw MC records was located by placing
the block end 132 B before `XBEAM   `. `n` was taken from the dump where printed
(cells 28, 60, 64). Otherwise it was inferred as the only count for which the pass-1
and pass-2 own-id sets agree (cells 41, 72, 75). Each block was tested against the
ordering rule below and its X tabulated, and MCPNT was compared with PHKMC1 for
cell 60, the only dump that starts exactly at MCPNT. Cells 28 to 64 read the first MC file of the list, and
cells 72 and 75 the first input file (an MC file, since MCBEAM is present). All MC
files there match `mc74_96`.

Ids are read with the hint layout: pass 1 low16 = MCPART id, high16 = own id; pass 2
low16 = PHKLUS id, high16 = own id.

| Cell (event index, 0-based) | n | own ids | distinct MCPART / PHKLUS | sum E (GeV) | own sets equal | ordering rule p1 / p2 | PHKLUS nondecreasing in own id |
|---|---|---|---|---|---|---|---|
| 28 (7) | 44 | 29..108 | 36 / 31 | 18.5 | yes | yes / yes | yes |
| 41 (0) | 51 | 1..56 | 37 / 26 | 37.8 | yes | yes / yes | yes |
| 60 (1) | 69 | 1..167 | 43 / 38 | 23.4 | yes | yes / yes | yes |
| 64 (10) | 71 | 1..125 | 52 / 37 | 19.3 | yes | yes / yes | yes |
| 72 (6) | 88 | 1..169 | 40 / 26 | 31.3 | yes | yes / yes | yes |
| 75 (14930) | 8 | 1..24 | 6 / 7 | 2.1 | yes | yes / yes | yes |

What the six events show (motivating, not validating):
- **Two-key rules.** Own ids are unique and the same set appears in both passes. Own ids
  are not 1..n: the largest is up to 2.4 n (167 for n = 69), and in cell 28 the smallest
  is 29.
- **Grouping and order.** Entries with the same key target are contiguous in each pass,
  but the key values are not sorted. Every event follows one rule in both passes:
  the group holding the smallest own id comes first, then the other groups in
  descending order of their smallest own id. Inside a group the smallest own id comes
  first, then the rest in descending order. This is what a linked list gives when each
  new element is inserted right after the head. Example, cell 41 pass 1, MCPART 76:
  own ids 34, 42, 37.
- **Creation order.** In every event the PHKLUS id never decreases as the own id
  increases. The producer apparently looped over clusters in increasing id and created
  one bank per contributing particle. PHKLUS ids reach 195 (cell 64), so PHKLUS ids are
  not 1..n_phklus either, or n_phklus is large. Existence must be checked with `lookup`.
- **X is a property of the particle.** All 77 MCPARTs with more than one entry have the
  same X in all their entries.
- **E.** E >= 0 with exact zeros (cells 41, 60, 64, 72) and values down to 1.3e-9. Per-
  event sums of 18 to 38 GeV in hadronic events suggest E is a total contributed
  energy, not the energy deposited in the argon alone.
- **Front faces.** Barrel-like entries cluster at r_xy = 177.5-178.6 cm and at
  r_xy = 192.5-193.0 cm. The outer cylinder is seen out to |z| = 266 cm, which at
  r_xy = 192.8 cm is theta = 36 deg, close to the 35 deg endcap edge from the primer.
  Endcap-like entries (r_xy 120-160 cm) cluster at |z| = 217.9-219 cm and
  |z| = 227-229 cm. A few entries lie at r_xy 186-191 cm with |z| 235-275 cm, between
  the two systems. So both
  the barrel and the endcap show two faces about 10-15 cm apart, perhaps the dewar
  wall and the first active gap.
- **Off-face entries.** Cell 75 (8 entries, 2.1 GeV) has six entries at r_xy 6-11 cm and
  |z| 43-56 cm (polar angles 0.11-0.26 rad). Cell 28 has one at (-11.8, -2.0, -34.0).
  These are not on the LAC, and not on the LUM at |z| = 100 cm. They could be MCPART
  termination points inside the tracker (see H-X5).
- **MCPNT twin.** Cell 60 has 78 MCPNT banks, 69 of them with the KAL reason bit, and
  69 PHKMC1 banks. The KAL-bit MCPNTs reference the same 43 MCPARTs, and for every one
  of them the multiset of ECONTRIB values equals the multiset of PHKMC1 E values (43 of
  43). Example: MCPART 72 has MCPNT ECONTRIB 1.8972 and 0.0006146 and PHKMC1 E summing
  to 1.8978.

## Testable hypotheses

Labels follow the lab rules: confirmed requires a physics check that beats the
shuffled null, and plausible requires a data-derived consistency check.

| ID | Block, offset | Likely type | Hypothesis | Check that could confirm it |
|---|---|---|---|---|
| H-K1 | PASS1 +0 / +2 | u2 / u2 | +0 = MCPART bank id (first key), +2 = own PHKMC1 id | Every +0 value is an MCPART `mcpart_id` of the record (`lookup('mcpart_id', ...)` not NaN). +0 < 8192 (memo assumption 1). Own ids unique per record |
| H-K2 | PASS2 +0 / +2 | u2 / u2 | +0 = PHKLUS bank id (second key), +2 = own id | Pass-2 own-id set equals pass-1 set in every record. Every +0 is a `phklus_id` of the record |
| H-K3 | both passes | ordering | Groups contiguous. Smallest-own-id group first, others by descending smallest own id. Inside a group smallest own id first, then descending | Exact `relation` per record, in both passes (held in the six dumped events) |
| H-K4 | PASS1 +2 | u2 | Own ids are creation order with holes from deleted banks. Producer loops over PHKLUS in increasing id | PHKLUS id nondecreasing in own id (exact, per record). Max own id >= n, max own id < 1000 (template Maxid) and < 2^16 (JBADD) |
| H-K5 | count | n_phkmc1 | One PHKMC1 bank per KAL-bit MCPNT | n_phkmc1 = number of MCPNT with REASON bit 8, per record. Needs MCPNT from the jazelle reader (not a lab context family) |
| H-K6 | key targets | n/a | Clusters made only of overlaid background have no MC parent | Fraction of PHKLUS ids with no PHKMC1 entry is above 0. Unlinked clusters have lower `eraw` than linked ones |
| H-E1 | PASS1 +4 | f4 | E, energy contributed by the particle to the cluster (GeV) | E >= 0 everywhere (exact zeros allowed). No NaN or reserved operands |
| H-E2 | PASS1 +4 | f4 | E equals MCPNT ECONTRIB of the matching pair: same MCPART, PHPOINT's PHKLUS = PHKMC1 PHKLUS | Exact equality per pair (43 of 43 MCPARTs in cell 60). Joins PHKMC1 to MCPNT and PHPOINT through the jazelle reader |
| H-E3 | PASS1 +4 | f4 | Sum of E over a cluster's entries tracks PHKLUS `eraw` | `correlation` of sum E with `lookup('phklus_eraw', klus)` against the null. Report the slope. Fit EM-like (elayer EM fraction high) and hadronic clusters separately, since `eraw` is raw, before e/pi correction |
| H-E4 | PASS1 +4 | f4 | A particle cannot contribute more than its energy | Sum of E over all entries of one MCPART <= `mcpart_e` (within resolution). For photons and electrons the ratio is near 1 (EM section holds "98-99%" of a 50 GeV shower). The shuffled-MCPART null breaks the bound |
| H-X1 | PASS1 +8..+16 | f4 x3 | X(3), entry point into the active KAL (cm, SLD frame) | Histogram r_xy for barrel entries and \|z\| for endcap entries. Expect narrow peaks near 177.5 and 192.8 cm (barrel) and 218 and 228 cm (endcap), measured from the data. Endcap entries should have 8 to 35 deg polar angle |
| H-X2 | PASS1 +8..+16 | f4 x3 | X belongs to the particle, not the pair | All entries with the same MCPART id in a record have identical X (exact `relation`, held for 77 of 77 MCPARTs) |
| H-X3 | PASS1 +8..+16 | f4 x3 | X points at the linked cluster | Polar and azimuthal angles of X - IP (`ctx.mchead_ipx/ipy/ipz`) correlate with `phklus_cth`, `phklus_phi` far above the null. Test `wcth`, `wphi` too, because the reader comments disagree on which is the centroid |
| H-X4 | PASS1 +8..+16 | f4 x3 | X direction matches the linked MCPART momentum | For neutral particles from the IP, X - IP is parallel to (px, py, pz). For charged ones, z/r_xy of X matches pz/pT and phi(X) - phi(p) = q asin(0.3 B r / 2 pT), with B = 0.6 T, r in m. The sign of the bend fixes the field direction. Shuffled MCPART as the null |
| H-X5 | PASS1 +8..+16 | f4 x3 | Off-face X are termination points | Entries with r_xy < 30 cm and \|z\| < 100 cm have X equal to the MCPART termination point XT, or to its parent's XT. XT is not a lab context column (`include/jazelle/banks/MCPART.hpp` has `xt_x/y/z`) |
| H-X6 | PASS1 +8..+16 | f4 x3 | The two faces per system depend on the particle | The inner face (177.5 cm barrel, 218 cm endcap) and the outer face (192.8, 228 cm) split by particle type or ORIGIN, e.g. GFLASH EM particles against GEANT-tracked hadrons. Compare photon, electron and hadron codes |
| H-X7 | PASS1 +8..+16 | f4 x3 | Some entries may come from LUM clusters | Any X near \|z\| = 100 cm with polar angle 28-68 mrad marks a LUM cluster. Those clusters have nonzero `elayer[0:2]` (Lum Em1/Em2) |
| H-M1 | PASS1 +0 targets | n/a | Linked MCPARTs are particles that cross into the calorimeter | Linked MCPARTs never carry ORIGIN `DECAYED` (bit 0) or `PREFRAG` (bit 19). Swum secondaries (bit 20), albedo (bit 11) and shower axes (ptype 98, `EMAXTERM` bit 15) may appear. Compare the bit rates of linked and all MCPARTs |

## Gaps in the documentation
- Only the 1994 template describes PHKMC1. No later revision, filling routine or help
  page survives in the web archive or on the live mirror.
- Nothing documents the order in which Jazelle links entries into the FIRST and SAME
  chains. H-K3 rests on the six dumped events only.
- No archived source gives LAC radii or z positions. The INSPIRE abstract of the LAC NIM
  paper has none either. The full paper (NIM A328 (1993) 472) would, but no copy was at
  hand.
- The photon `ptype` code is not documented in any source consulted here.
