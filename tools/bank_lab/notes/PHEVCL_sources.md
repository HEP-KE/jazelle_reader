# PHEVCL sources

Documentation context for the PHEVCL block (data and MC, 72 B), compiled 2026-11-17.
It collects what the archived SLD documents, the current reader, the existing word
profiles and earlier hex dumps of raw MC records say about the event-classification bank,
and turns that into hypotheses to test against the data. Nothing here is a validated layout.
Short quotes are verbatim from the source.

Archived SLD web pages are cited by their original URL, with `WA/` standing for
`https://www-sld.slac.stanford.edu/`. Reader files are cited by their path in this
repository.

## Templates are dated hints

The only PHEVCL template is `WA/ducs/prod/dst/phevcl.template`, **v0.07 of 15 Apr
1996** (owner R. Dubois, co-owner T. Johnson, `Maxid=1`). It describes 30 B; the disk
block is 72 B. It predates most of the 1996-98 data and the R17 reprocessing the files
come from, so it may not match the disk. Known template-vs-disk drift elsewhere:
PHPSUM dropped a pointer, MCPART was reordered, the PHPOINT mask order differs, and
PHEVCL itself is 72 B against 30 B. The 1995 memo warns that template changes break the
hard-wired compressor: "Templates defining the banks listed above do not change."
(`WA/sldwww/compress.html`, item 7). Agreement with the template never raises a label.

Template history (verbatim change notes):

| Version | Author | Date | Change |
|---|---|---|---|
| 0.00 | mDST group | 06 Jan 1994 | "Replaces old PHCLASS" |
| 0.01 | mDST group | 11 Apr 1994 | "context changed to DST" |
| 0.02 | RICHARD | 16 Jun 1994 | "usurp fullword for CONDITIO" |
| 0.03 | RICHARD | 21 Jun 1994 | "gulp. Split CONDITIO into 2 I*2" |
| 0.04 | HOMER | 22 Jun 1994 | "added values for cdcstat" |
| 0.05 | DAVEA | 12 Oct 1994 | "added values for crdstat" |
| 0.06 | Muller | 09 Nov 1994 | "add bit for Tracking Hadron filter" |
| 0.06 | RICHARD | 10 Apr 1996 | "set EVTCLASS.ECTAU=6" |
| 0.07 | GRB | 15 Apr 1996 | "set EVTCLASS.TAKAL2=14" |

Template field order and sizes: `Bits EVTCLASS` (4 B), `Real Thrust(3)` (12 B), then
seven 2-byte words `HEX*2 VXDSTAT`, `Bits2 CDCSTAT`, `HEX*2 KALSTAT`, `Bits2 CRDSTAT`,
`HEX*2 WICSTAT`, `Bits2 CONDITI1`, `Bits2 CONDITI2` (14 B). Total 30 B, which is 2 mod 4.

## Sources consulted

| Source | Date / revision | What it contributes |
|---|---|---|
| `WA/ducs/prod/dst/phevcl.template` | v0.07, 15 Apr 1996 | Field list, EVTCLASS / CDCSTAT / CRDSTAT / CONDITI1 / CONDITI2 bit names |
| `WA/sldwww/compress.html` (T. Junk) | 2 Dec 1995 | PHEVCL in the compressed list, note 12 (alignment), item 7 (I*4 vs 2 x I*2) |
| `WA/sldwww/mdst/mdst.html` (M. Strauss) | v1.0, 1 Mar 1994 | Role of PHEVCL, relation to PHCLASS |
| `WA/sldwww/p1p2.html` (R. Dubois; identical copy at `https://slacvx.slac.stanford.edu/sldwww/000000/`) | undated, describes 1993 running | Pass-1 / Pass-2 filter definitions, where results are written |
| `WA/sldwww/workbook/data.html` | 9 May 1995 | Pass-2 results "written into the SFCLASS bank" (conflicts with p1p2) |
| `WA/sldwww/workbook/procjob1.html` | 31 May 1995 | RECSLDP flag `EVCL` "fill PHEVCL" |
| `WA/sldwww/workbook/procjob3.html`, `workbook/SHAPE.IDA` | 7 Feb 1995 | PHCLASS layout, `THRUST(3)` used as cos(theta) |
| `WA/sldwww/RECON12.HTML` | 2 Feb 1996 | MC CDCSTAT VETO bit flipped in R11, fixed in R12; MC CRID run dependence |
| `WA/sldwww/perl/do/index.html` | "Fourth Week of August 97" | Unfilled PHCLASS thrust elements hold -0.17014e+39 |
| `WA/sldwww/webtables/sld/glossary/p1_*.html`, `p2_*.html`, `P2_*.HTML` | "Last Updated: 11-DEC-1997" | One-line definitions of every Pass-1 and Pass-2 filter, CDC-on definition |
| `WA/sldwww/sldruns/sldrun.html` | undated run summary | "CDC-on Z's" definition |
| `WA/sldwww/epem_rth.html` | mentions the 1993 run | KZ0F is the standard offline Z filter |
| `WA/sldwww/physics/heavy/rbrc/rbrc-physnote-v31.ps` (de Groot, Dong, Wright, Walston) | Draft 3.1, "Feburary 28, 2005" (the PS CreationDate 1991 is wrong) | R17 sample counts and BBESEL switches that read PHEVCL-type information |
| `WA/HELP/@PRODZXFIND%3aZXFIND.HLB` | undated index | ZXFIND help topic names only (subpages not archived) |
| `include/jazelle/banks/PHEVCL.hpp`, `src/banks/PHEVCL.cpp` | commit e056ffe | Template bitmasks transcribed; reader reads 30 B and returns 72 |
| Dataset paper, Mach. Learn.: Sci. Technol. 7, 050602 (2026), doi:10.1088/2632-2153/aea5d7 | published 2026-09-30 | "All reconstructed" record counts |
| `bank_lab.profile` tables of PHEVCL, data and MC | 2026-11-17 | Word profile of the working sample (19,500 data, 12,000 MC entries) |
| Hex dumps of raw MC records | 2026-07-06 | Six raw MC PHEVCL blocks (72 B before `XBEAM   `) |
| Live mirror `https://www-sldnt.slac.stanford.edu/sld/Home/sldwww/compress.html` | fetched 2026-11-17 | Same text as the archived copy |

The live path `https://www-sldnt.slac.stanford.edu/sld/Home/ducs/prod/dst/phevcl.template`
returns 404, and the Wayback Machine could not be reached when this note was compiled.
No PHCLASS, SFCLASS, PHEVNT or PHMTOC template is in the web archive.

## What the documents say

### Role, position and filler
- PHEVCL "Contains information about the global event classification." It "partially
  replaces PHCLASS" (`WA/sldwww/mdst/mdst.html`, 1994).
- One bank per event: `Maxid=1` (template). PHEVNT holds "one pointer to PHBM and one
  pointer to PHEVCL" and is rebuilt by the decompressor, not stored
  (`compress.html`). In the TOC, `n_PhEvCl` is count index 13
  (`src/PHMTOC.cpp`).
- The compressor drops Jazelle headers: "Each bank benefits from not having its Jazelle
  header stored" (`compress.html`). The v3 header is only 4 words
  (`WA/ducs/prod/jazelle/jheader.template`, v3.00, 1987), so the 42 B the template does
  not cover are not a stored bank header.
- RECON fills it: `logical EVCL / .TRUE./ "fill PHEVCL"` (`workbook/procjob1.html`,
  1995).
- Pass-2 results go into this word: "The filter results are written into
  PHEVCL.EVTCLASS" (`p1p2.html`). Pass-1 results are "written into SFCLASS.EVTCLASS and
  added to the RAWDATA" (same page). The 1995 workbook instead says Pass-2 results are
  "written into the SFCLASS bank (variable evtclass)" (`workbook/data.html`). The
  template labels bits 6 and 22-25 "- PASS1", so Pass-1 results were probably copied
  into PHEVCL too.

### EVTCLASS bits (template v0.07, plus filter definitions)
"Further bits will be defined as algorithms become available" (template). Bits 3, 7,
11 and 13 have no name in v0.07.

| Bit | Name | Template comment | Filter definition elsewhere |
|---|---|---|---|
| 0 | BACK | Background (unspecified) | |
| 1 | BEAMGAS | Beam gas interaction | |
| 2 | COSMIC | Cosmic | |
| 4 | GAMGAM | n-Gamma candidate | |
| 5 | NUNUGAM | Nu-Nu-Gamma candidate | |
| 6 | ECTAUS | Endcap tau filter - PASS1 | EC TAU: "sufficient energy in a cone around the maximum energy direction" (glossary `p1_flt88.html`, 1997) |
| 8 | EE | e+e- candidate | Pass-2 WABs "tagged via KWABID, looking at the highest energy towers" (`p1p2.html`); WAB filter: "two back-to-back large EM-like energy deposits in the LAC" (`p2_flt33.html`) |
| 9, 10 | MUMU, TAUTAU | mu+mu-, tau+tau- candidates | |
| 12 | EEGG | e+e- gamma gamma candidate | |
| 14 | TAKAL2 | Alr tracking filter - PASS2 | A_LR filter, "also known as the TACAL", "is the EIT1 filter plus tracks" (`P2_FLT22.HTML`) |
| 15 | TRKHAD2 | passed tracking hadron filter - PASS2 | added 9 Nov 1994 |
| 16 | QQ | qqbar (unspecified quarks) | |
| 17 | LUMBHA | Luminosity bhabha | LUM Bhabhas are streamed to separate files (`p1p2.html`) |
| 18 | RNDMTRG | random trigger | "fires at preset regular intervals" (`p1_flt22.html`); calibration stream |
| 19 | LASER | CDC laser record | calibration stream |
| 20 | QOMPTON | Compton-only data | calibration stream |
| 21 | TRK | track trigger | Pass-1 track triggers: "at least two good tracks, one of which must have p > 0.75 GeV" (`p1p2.html`) |
| 22 | KZ0F | KAL Z filter - PASS1 | "the '92 KAL" filter (`p1p2.html`); "the standard offline KZ0F Z filter" (`epem_rth.html`) |
| 23 | EIT | LAC energy trigger - PASS1 | EIT "combines low and high energy sums in the LAC" (`p1_flt77.html`) |
| 24 | MUPAIR | passed mu-pair filter - PASS1 | "a pair of WIC strip tracks roughly back-to-back" (`p1p2.html`) |
| 25 | TAUPAIR | passed tau-pair filter - PASS1 | "requiring at least one good track with p > 1 GeV" (`p1p2.html`) |
| 26 | KZ0F2 | KAL Z filter - PASS2 | Pass-2 KZ0F "applies the energy imbalance cut" (`p1p2.html`) |
| 27 | EIT2 | LAC energy trigger - PASS2 | "starts from the PASS1 EIT filter" (`P2_FLT11.HTML`); the KAL Z count is "KAL (EIT2 filter) Z's" (`sldrun.html`) |
| 28 | MUPAIR2 | passed mu-pair filter - PASS2 | "two CDC tracks that come within 0.2 cm of the IP" (`p1p2.html`) |
| 29 | TAUPAIR2 | passed tau-pair filter - PASS2 | sum of track momenta and cluster energy above 10 GeV: "really a tracking-hadron filter" (`p1p2.html`) |
| 30 | TRGVETO | trigger veto bit | |
| 31 | NOINFO | No information yet stored in EVTCLASS | |

Two rules relate the bits. "Each PASS2 class requires that the respective PASS1 class
has been passed." (`p1p2.html`), and the A_LR filter is the Pass-1 EIT filter plus
tracks (glossary). The data stream is "Z decay products (hadrons, taus, mu-pairs)" plus
track triggers (`p1p2.html`). The Rb/Rc note confirms that the data files we hold
contain lepton pairs too: "The 'HAD' data is in fact all Z0 decays including lepton
pair events."

### THRUST(3)
- Template: "Thrust axis used by ZXFIND to sign hemispheres." No mini-DST document says
  who fills it or when. The archived ZXFIND help index lists topics `ZXFTRU`, `ZXFLTRU`
  and `ZXFGTRU`, whose names suggest thrust routines; their pages are not archived.
- In PHCLASS (the bank PHEVCL partly replaces), `Thrust(9)` holds "Thrust, Minor, major
  axis", and the workbook reads `THRUST(3)` as "Costheta of thrust axis"
  (`workbook/procjob3.html`, `SHAPE.IDA`, 1995). So the three components are most likely
  (x, y, z) of a unit vector, with the axis sign arbitrary.
- Unfilled float slots carry a marker rather than zero in PHCLASS: in the first event of
  REC30064 the "last six elements of PHCLASS%(THRUST) do not contain meaningful values"
  and hold "- 0.17014e+39" (`perl/do/index.html`, Aug 1997). That is the largest-magnitude
  VAX F value (raw 0xFFFFFFFF, about -1.70141e+38).
- The Rb/Rc analysis recomputed shapes: "Don't use stored PHCLASS. Recalculate."

### Detector status words
- VXDSTAT, KALSTAT and WICSTAT are `HEX*2` with no bit list.
- CDCSTAT bits 0-9: "1 ==> high voltage for SL #n is off", one per superlayer. Bit 15
  VETO: "1 ==> CDC would not have been read out".
- In MC the VETO meaning changed with the recon version: "The MC PHEVCL.CDCSTAT word VETO
  bit definition for R11 was accidentally flipped". In R11 "VETO bit set actually meant
  READSLD", and in R12 they "changed this back" (`RECON12.HTML`, 1996). The note says it
  is "only relevant for MC of course".
- The Rb/Rc note (R17 MC and data) sets `bbeselp.checkvet = F` with "PHTRIG veto sim
  problem. Don't use." It sets `checktkr = T` to "Avoid CDC layer 0,1 trip events",
  which matches CDCSTAT bits 0 and 1.
- CDC-on definition: "> 8 layers with HV > 90%" (`p1_f_cdcon.html`, `P2_HAD_CDC.HTML`,
  1997) and "EIT2-hadrons with the CDC having at least 9 layers on" (`sldrun.html`).
- CRDSTAT bits: 0 BRLOFF "Barrel HV is low", 1 NOVCALB, 2 XVCALB "poor barrel velocity
  calibration", 4 ECSOFF and 8 ECNOFF "EC HV is low", 5/6 and 9/10 EC calibrations,
  12 MANGLED, 13 LOCRvsDC "CRID/DC data size suspiciously low", 15 NOCINFO.
- MC CRID since R12 "now models (run-dependent) dead boxes" (`RECON12.HTML`), so MC CRID
  status bits may follow the simulated run.

### CONDITI1 and CONDITI2
- Both are "CONDITION output from STRGCHK". CONDITI1 compares BELHDR with each subsystem
  (bits 0-11), flags repeats (12 EVREPEAT "same event twice in a row", 13 EVREPSEQ) and
  14 BCNOTINC "bcnums not monotonically increasing". CONDITI2 flags a missing or
  inconsistent BELHDR and missing subsystem records (0 noBel, 4-8 BMISSVXD..BMISSWIC,
  9-15 slot and evaluator mismatches).
- They began as one fullword: "usurp fullword for CONDITIO" (16 Jun 1994), then "Split
  CONDITIO into 2 I*2" (21 Jun 1994). The memo warns about exactly this kind of change:
  "Likewise do not swap an I*4 for two I*2's." The VAX-VM conversion differs and
  "(This case has happened!)" (`compress.html`, item 7). If a converter treated the pair
  as one I*4, the two halves are swapped relative to the template order.
- STRGCHK checks raw-data records, so MC has nothing to compare and should leave both at
  zero.

### Alignment (memo note 12)
- "PHEVCL is not aligned at the end": "it has one more I*2 (or one fewer) than it
  needs." The memo adds "This needs to stay this way." (`compress.html`, item 12, 1995).
- The v0.07 template has seven I*2 words, so its 30 B ends 2 B short of a 4-byte
  boundary, which is what note 12 describes. The disk block (72 B) is a multiple of 4,
  and MCBEAM floats start aligned at PHEVCL + 72 (`notes/BEAM_sources.md`). So one I*2
  in the 72 B is most likely the extra or pad word that note 12 refers to.

### Provenance of the sample
- Rb/Rc note Table 1 ("Both data and MC are from the R17 processing"): 1996 data
  102699, 1997-98 data 555541, 1996 MC all flavours 260948.
- The dataset paper's "All reconstructed" row gives 102,699 and 555,542 (Mach. Learn.:
  Sci. Technol. 7, 050602 (2026)). The MC of Zenodo record 22732257 holds 260,948 events.
  658,241 + 260,948 = 919,189, which matches the ~919k records of the structural check of
  the record tail (`bank_lab.tail`). So the files are very likely the R17 "HAD" samples
  of that note, and the R17-era meaning of the bits applies, not the 1994-96 one.
- For the hadronic subset, the paper selects 51,118 (1996) and 334,465 (1997-98) Z to
  qq events.

## Observations from the profile and the raw MC hex dumps (pointers, not a layout)

From the `bank_lab.profile` tables of the working sample. Offsets are within the 72 B
block. Bit lists come from expanding the profile's top values.

| Offset | Data (19,500) | MC (12,000) |
|---|---|---|
| +0..+31 | always 0 | always 0 |
| +32 | 92% zero; top 0x80000000, 0x00000001 | >99% zero |
| +36 | 7.6% zero; top 0x0000000c (bits 2, 3), 0, 1 | 0.7% zero; top 0x0000000c |
| +40 | top 0x2A80C000 = bits {14, 15, 23, 25, 27, 29}; 0x2A80C040 (+ bit 6); 0x00000040 (bit 6 only) | top 0x00840000 = bits {18, 23}; 0x00040000 (bit 18); 0x008C0000 (bits 18, 19, 23) |
| +44..+55 | always 0 | always 0 |
| +56 | always 0 | 87% zero; I*2 at +56 top 0x2020, 0x0800; I*2 at +58 values include 0x8000 |
| +60 | I*2 at +60 always 0; I*2 at +62 = 0x0110 {4, 8}, 0x2111 {0, 4, 8, 13}, 0x2115 {0, 2, 4, 8, 13} | same: +60 = 0; +62 = 0x0110, 0x0100, 0x2115 |
| +64 | I*2 at +64 always 0; +66 = 0x0003 {0, 1}, 0x0004 {2}, many others | always 0 |
| +68 | I*2 at +68 varied; +70 top 0x00f0, 0x00f1 | +68 always 0; +70 varied (const_run 0) |

The six MC events of the hex dumps agree: nonzero I*2 only at +36 (0x000c), +42 (0x0084
or 0x0004), +58 (0x8000 in one event), +62 (0x0110, 0x0111, 0x2111) and +70 (0x0024,
0xff9c, 0xac42 or 0).

Read against the template, the top values line up as follows. Every one of these still
has to be tested against the data.
- The data word at +40 expands to TAKAL2, TRKHAD2, EIT, TAUPAIR, EIT2 and TAUPAIR2.
  That is the set a hadronic Z should fire under the filter definitions above. In these
  top values the Pass-2 bits appear with their Pass-1 partners (27 with 23, 29 with 25).
- The I*2 at +62 expands to CRDSTAT bits ECSOFF and ECNOFF (both endcap CRIDs low),
  plus BRLOFF with LOCRvsDC. Low barrel HV and a suspiciously small CRID data size are
  expected to go together.
- If the template block sits at +40 with the extra I*2 at the end, the template order
  puts CRDSTAT at +62. That arrangement is EVTCLASS +40, THRUST +44..+55, VXDSTAT +56,
  CDCSTAT +58, KALSTAT +60, CRDSTAT +62, WICSTAT +64, CONDITI1 +66, CONDITI2 +68,
  extra +70. It also puts the MC 0x8000 at CDCSTAT bit 15 (VETO) and leaves CONDITI1
  and CONDITI2 at zero in MC. Under it, THRUST is never filled, and +0..+39 is a 40 B
  region the 1996 template does not describe.
- No word in the profile looks like a unit-vector component. The float-like readings at
  +40 and +68 come from bit words whose first I*2 has a nonzero exponent field.
  -1.70141e+38 at +32, +36 and +68 is the raw 0xFFFF... pattern (cf. the 1997 PHCLASS
  note).

## Testable hypotheses

Labels follow the lab rules: confirmed requires a physics check that beats the shuffled
null, and plausible requires a data-derived consistency check. Offsets marked S1 assume
the arrangement above. Each should also be tried at +/-2 B and with I*2 halves swapped
(memo item 7).

| ID | Field, offset | Likely type | Hypothesis | Check that could confirm it |
|---|---|---|---|---|
| H-S1 | template block at +40..+69, extra I*2 at +70 | layout | The 30 B v0.07 bank sits at the end of the 72 B block, and +0..+39 is an undocumented prefix | Every H-E/H-R/H-C check below passes at the S1 offset and fails at +/-2 B and at a word shift |
| H-S2 | +0..+31 | padding | Unused or unfilled, possibly a later addition | Zero in every data and MC record of the full sample (profile on the full set, not only the working sample) |
| H-S3 | +32, +36 | u4 / bits32 | Undocumented words added after Apr 1996. +36 (mostly 12) looks like a version or configuration value, +32 like a rare flag word (bit 31 or bit 0) | `constant_within` file or run. Dependence on period (rec96/97/98) and kind. If +32 bit 31 behaves like NOINFO: set only when +40 is 0 |
| H-E1 | EVTCLASS, +40 (S1) | bits32 | Template bit numbering is still valid in R17 data | Hadronic selection (`ctx.n_phchrg >= 7`, PHPSUM visible energy > ~0.5 sqrt(s)): bits 27 (EIT2), 23 (EIT), 29, 15, 14 set in >95% of events. Rate difference against 2-6-track events beats the shuffled null |
| H-E2 | EVTCLASS Pass-1/Pass-2 pairs | relation | "Each PASS2 class requires" its Pass-1 class | Exact implications in >=99.9% of data: 26 => 22, 27 => 23, 28 => 24, 29 => 25, and 14 => 23 (TACAL is EIT1 plus tracks) |
| H-E3 | MUPAIR bits 24, 28 | bit | Mu-pair filters | Two opposite-charge PHCHRG tracks, back to back, p near 45 GeV, small PHKLUS energy: bit 28 rate far above its rate in hadronic events and above the null |
| H-E4 | ECTAUS bit 6 | bit | Endcap tau filter (energy in a cone around the maximum energy direction) | The highest-energy PHKLUS cluster has \|cos theta\| > ~0.8 far more often when bit 6 is set than when it is not |
| H-E5 | WAB / EE bit 8 (or 12) | bit | KWABID Bhabha tag | Two back-to-back EM clusters with E near 45 GeV each and 0-2 tracks select bit 8 (or 12) |
| H-E6 | TRK bit 21, TAUPAIR2 bit 29 | bit | Track trigger and the tracking-hadron Pass-2 tau filter | Bit 21 events: 2+ tracks, one above 0.75 GeV, low calorimeter energy. Bit 29: sum of track p plus cluster E > 10 GeV in >=99% of set events |
| H-E7 | EVTCLASS in MC, +40 | bits32 | MC carries the Pass-1 EIT emulation (Rb/Rc: "Check EIT-1 result (as for data pass1)") in bit 23. Bit 18 has an MC-specific meaning, not RNDMTRG | MC bit 23 vs PHKLUS energy sum, beating the null. Bit 18 rate and `constant_within` file. Report other MC bits as unknown unless a check passes |
| H-T1 | THRUST(3), +44..+55 (S1) | f4 x3 | Unfilled in the stored mini-DST (ZXFIND fills it later, if at all) | Zero everywhere (padding by the profile rule). If any record is nonzero: norm 1 and \|cos\| agreement with `ctx.thrust_x/y/z` far above the null |
| H-V1 | VXDSTAT, +56 (S1) | u2 / bits16 | VXD status; 0 in data, simulated run-dependent status in MC | MC: `constant_within` run. Events with bits set have fewer VXD hits per PHCHRG track (PHCHRG carries VXD hit counts and hit layers) than the null |
| H-C1 | CDCSTAT, +58 (S1) | bits16 | Bits 0-9 superlayer HV off, bit 15 VETO | Data: HV bits `constant_within` run; events with >=2 HV bits have fewer CDC tracks. MC: VETO (0x8000) rate, and n_phchrg independent of VETO (the MC is reconstructed anyway, cf. "PHTRIG veto sim problem") |
| H-K1 | KALSTAT, +60 (S1) | u2 | Unfilled | Zero in all data and MC (padding by the profile rule) |
| H-R1 | CRDSTAT, +62 (S1) | bits16 | Template CRDSTAT bits are valid | Bits 4 and 8 set in ~all records and constant within runs. P(bit 13 \| bit 0) much larger than P(bit 13 \| not bit 0). Bit 0 and 2 constant within runs. Events with BRLOFF have fewer PHCRID banks (`ctx.n_phcrid`) than the null |
| H-W1 | WICSTAT, +64 (S1) | u2 | Unfilled | Zero in all data and MC |
| H-D1 | CONDITI1, +66 (S1) | bits16 | STRGCHK conditions; 0 in MC | Bit 12 EVREPEAT set when (run, event) equals the previous record's in file order. Bit 14 BCNOTINC when the event number decreases within a run. CRID bits 0, 1, 6 co-occur with CRDSTAT 12/13 |
| H-D2 | CONDITI2, +68 (S1) | bits16 | STRGCHK conditions; 0 in MC | Bit 6 BMISSCRD co-occurs with CRDSTAT bits 12/13/15 and with n_phcrid = 0. Bit 0 noBel excludes the BELHDR comparison bits of CONDITI1 |
| H-X1 | extra I*2, +70 (S1) | u2 | The note 12 "one more I*2": pad holding leftover memory | No run constancy and no correlation with any context (MC const_run is 0). Alternative, given the data's 0x00f0/0x00f1 structure: a real status word, which would mean the status block starts at +58 and +56 is the pad. Decide by H-R1 at +62 vs +64 |
| H-X2 | I*2 order inside each 4-byte word | layout | Memo item 7: a pair converted as I*4 has its halves swapped | For each pair (VXD/CDC, KAL/CRD, WIC/COND1, COND2/extra), the order whose bit semantics pass H-C1, H-R1 and H-D1 |

Useful counts for rate checks: 102,699 / 555,542 data records and 51,118 / 334,465
selected hadronic events (1996 / 1997-98, dataset paper). The EIT2 rate in the
hadronic selection should be near 1, and its rate over all records well below 1,
because the files also hold lepton pairs and track triggers.

## Gaps in the documentation
- No PHEVCL template later than v0.07 (15 Apr 1996) survives in the web archive or on
  the live mirror. Nothing documents the 42 B beyond the template, the words at +32/+36,
  or the bit numbering in force for R17.
- No document says who fills THRUST(3) or whether the mini-DST stores it. ZXFIND help
  pages are not archived.
- No bit lists exist for VXDSTAT, KALSTAT or WICSTAT. No archived document says
  directly whether the endcap CRID ran in 1996-98, which the CRDSTAT reading needs.
- No document describes MC EVTCLASS beyond the Rb/Rc switch `checkeit`. The meaning of
  bit 18 in MC is undocumented.
- The PHCLASS, SFCLASS and PHMTOC templates and the STRGCHK source were not archived.
