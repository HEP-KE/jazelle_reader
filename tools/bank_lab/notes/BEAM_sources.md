# BEAM sources: MCBEAM, PHBM, GAP_WORD

Documentation context for the BEAM bank group, compiled 2026-11-17. It collects
what the archived SLD documents, the current reader and earlier hex dumps of raw
MC records say about the three blocks, and turns that into hypotheses the data
can test. Nothing here is a validated layout. Short quotes are verbatim from the
source.

Paths written `WA/` stand for `https://www-sld.slac.stanford.edu/`, the original
address of the archived SLD web pages. Other file paths are relative to this
repository unless stated otherwise.

## Templates are dated hints

Every template below predates the 1996-98 files and may not match the disk.
Known drift between templates and disk: PHPSUM dropped a pointer, MCPART was
reordered, the PHPOINT mask order differs, and PHEVCL is 72 B on disk against a
30 B template. The 1995 memo itself warns that a template change forces changes
to the hard-wired compressor code (`WA/sldwww/compress.html`, item 7: "Templates
defining the banks listed above do not change."). Agreement with a template
never raises a label.

| Template | Revision / date | Status for this group |
|---|---|---|
| `WA/ducs/prod/dst/phbeam.template` | v1.22, 10 Jun 1993 (RXD) | Predecessor of PHBM, not PHBM itself |
| `WA/ducs/prod/mc/mchead.template` | v0.00, 20 Nov 1988 | Context only (IP(3), ORIGIN bits) |
| `WA/ducs/prod/jazelle/jheader.template` | v3.00, 11 Sep 1987 | Bank header, not stored in the compressed record |
| `WA/ducs/prod/jazelle/template.template` | v2.32, 15 Oct 1989 | Lists Jazelle field types, including `JZT$STRING8` |
| MCBEAM, MCSLCP, PHBM, PHVXOV, PHMTOC templates | none archived | Searched in the archived pages and on the live mirror (404) |

## Sources consulted

| Source | Date | What it contributes |
|---|---|---|
| `WA/sldwww/eventsim.html` (G. Bower) | updated 25 Sep 1995 | MCSLC writes MCBEAM |
| `WA/ducs/prod/dst/phbeam.template` | v1.22, 10 Jun 1993 | PHBEAM fields, STATUS bits, BPOL, sign notes |
| `WA/sldwww/mdst/mdst.html` (M. Strauss) | v1.0, 1 Mar 1994 | PHBM replaces PHBEAM |
| `WA/sldwww/compress.html` (T. Junk) | 2 Dec 1995 | Compressed bank list, packing rules, control words |
| `WA/sldwww/primer/POLARIMETRY.HTML` | server date 2 Nov 1997 | How per-event polarization is assigned |
| `WA/sldwww/primer/4_2beg.html`, `WA/sldwww/workbook/dev/slcsld.tex` | server date 2 Nov 1997 | SLD coordinate system |
| `WA/sldwww/s120/s120_bprmap_96.html` | 1996 beam pulse record map | Online source of the L/R polarization bits |
| `WA/sldmcwww/mc/guide.html` | updated 15 Sep 2000 | PHVXOV missing from some R17 MC |
| `src/banks/PHBM.cpp`, `include/jazelle/banks/PHBM.hpp` | commit e056ffe | Current PHBM decode |
| `src/JazelleFile.cpp`, `src/PHMTOC.cpp` | jazelle 0.4.0 | Family read order, TOC layout |
| Hex dumps of raw MC records | 2026-07-06 | Raw MC tails containing MCBEAM (five events) |
| Zenodo record 22732257 (v3 of the SLD mini-DST release) | 2026-09-13 | States that PHBM is not valid in the MC |
| Live mirror `https://www-sldnt.slac.stanford.edu/sld/Home/sldwww/eventsim.html`, `.../mdst/mdst.html` | fetched 2026-11-17 | Same text as the archived copies, no template links |

The Wayback Machine could not be reached when these sources were compiled. Live
paths `.../Home/ducs/prod/mc/mcbeam.template` and `.../Home/ducs/prod/dst/phbm.template`
return 404.

## MCBEAM (MC only, 76 B)

### What the documents say
- MCSLC is the only beam simulation and its output bank is MCBEAM
  (`WA/sldwww/eventsim.html`, 1995): "only one SLC beam simulation package, MCSLC."
- Content (same page): "an electron and positron 4-momenta, an electron (average)
  polarization and an IP location".
- Parameters are set in MCSLCP.TEMPLATE, with optional random fluctuations: "the user
  can set limits for random fluctuation of these parameters."
- MCBEAM is in the 1995 compressed list (`WA/sldwww/compress.html`, bank table). The
  memo says headers are dropped: "Each bank benefits from not having its Jazelle header
  stored". The family-name field `JB$NAME` (STRING*8) is a Jazelle 2 header item and
  is commented out of the v3 header (`WA/ducs/prod/jazelle/jheader.template`). So the
  leading ASCII is most likely a data field, not a bank name. "XBEAM" is also not the
  family name "MCBEAM".
- Jazelle has an 8-character string type (`template.template`: "JZT$STRING8").
- No MCBEAM template is archived.

### Earlier raw dumps (5 MC events)
Every distinct MCBEAM block in the hex dumps was extracted, with the word after it
and the PHBM 132 B before it. Values are VAX F floats unless marked otherwise.

| Off | event 1 | event 2 | event 3 | event 4 | event 5 |
|---|---|---|---|---|---|
| +0..+7 | `XBEAM   ` | same | same | same | same |
| +8 | 0.000413636 | -0.000631426 | -1.64708e-05 | -0.000368057 | 0.000430795 |
| +12 | 0.000284794 | 0.000840386 | 0.00132684 | -0.000400923 | -0.000730125 |
| +16 | -0.558775 | -0.531808 | -0.598756 | -0.606442 | -0.488448 |
| +20, +24 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| +28 | -0.0644302 | -0.0808182 | -0.0254211 | -0.167656 | 0.0590706 |
| +32 | 91.245796 | 91.124336 | 91.264198 | 91.354980 | 91.156006 |
| +36 | 91.245773 | 91.124298 | 91.264198 | 91.354828 | 91.155983 |
| +40, +44 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| +48, +52 | -45.6551, 45.6551 | -45.6026, 45.6026 | -45.6448, 45.6448 | -45.7613, 45.7613 | -45.5485, 45.5485 |
| +56, +60 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| +64, +68 | 45.5907, 45.5907 | 45.5218, 45.5218 | 45.6194, 45.6194 | 45.5937, 45.5937 | 45.6075, 45.6075 |
| +72 (raw) | 1.0 (0x00004080) | 1.0 | 1.0 | 1.0 | -1.0 (0x0000c080) |
| GAP_WORD | 0x00000000 | 0 | 0 | 0 | 0 |
| next 4 x i4 | (1,3,1,3) | (1,3,1,3) | (1,4,1,4) | (1,3,17,3) | (1,3,1,3) |

In all five events, to float precision:
- +32 = (+52) + (+68), the sum of the two beam energies.
- +28 = (+48) + (+64), the net longitudinal momentum of the beam pair, i.e. E(e+) - E(e-).
- +36 = 2 sqrt(E(e-) E(e+)) = sqrt((+32)^2 - (+28)^2), the invariant mass.
- MC PHBM pol (+44, true offset) equals MCBEAM +72.

These are five events only. They motivate hypotheses H-M1 to H-M7 and do not
validate them.

### Coordinate convention needed for the helicity test
- SLD frame: "the z axis is defined by the positron beam (pointing North)"
  (`WA/sldwww/primer/4_2beg.html` and `WA/sldwww/workbook/dev/slcsld.tex`, 1997). The
  electron beam therefore travels along -z. This agrees with +48 < 0 in all five events.
- `sld-resurrect` (`github.com/HEP-KE/sld-resurrect`) orients the thrust axis along the
  positive-charge hemisphere and takes cos(theta) = n.z (`src/sld_resurrect/kinematics.py`,
  `orient_thrust_by_charge`). That is equivalent to the l- direction measured against an
  e- beam along -z. The A_FB test should measure angles against the e- direction, -z.

## PHBM (data and MC, 60 B)

### What the documents say
- PHBM is the mini-DST bank that "Replaces PHBEAM" and "Contains information about the
  initial beam polarization and energy" (`WA/sldwww/mdst/mdst.html`, 1 Mar 1994). It
  gives no field list.
- PHBEAM template order (v1.22, 1993): ECM, DECM, POS(3), DPOS(6), Bits STATUS, POL,
  DPOL, Real BPOL. That is 15 words, or 60 B, the same size as PHBM on disk. In the
  template, STATUS sits at +44 and POL at +48. The validated anchors put pol at +44 and
  dpol at +48. So **the disk order differs from the template**: the two words at +52
  and +56 are where STATUS and BPOL (in some order) would end up if STATUS moved behind
  DPOL.
- DPOS: "Error matrix of X,Y,Z of interaction point" (6 words, so a packed symmetric 3x3).
- STATUS bit list in the template, all dated 1993: `MC=0` "filled from MCBEAM",
  `NOSEVT=1`, `POLBTON=2`, `POLBTOFF=3`, `DISAGREE=4`, `KVM=5`, `MACH=6`, `PMON=7`,
  `INVALID=8`, `BADSEQ=9`, `HALFWVIN=10`, `HALFWVBD=11`, `KVM_L/R=12/13`,
  `MACH_L/R=14/15`, `PMON_L/R=16/17`, `NOCOMP=21`, `WISERR=22`.
- BPOL: `Real BPOL "polarization sign (1,0,-1)"`. Note (4): "Event-to-event helicity
  flips appear in BPOL." POL is "the average polarization measured by the Compton over
  a few minutes".
- The template contradicts itself on sign. Note (4) says "Left > 0, Right < 0" for
  POL*BPOL, and note (5) says "Left < 0, Right > 0" for QKSIGN*BPOL. The data
  convention, validated by the published A_LR reproduction, is pol < 0 for left-handed.
  Take no sign convention from the template.
- The 1997 primer says what the per-event value is: "The beam polarization assigned to
  each event is a combination of the helicity" from that crossing "along with the
  polarization magnitude from the nearest polarimeter measurement"
  (`WA/sldwww/primer/POLARIMETRY.HTML`). The Compton measures "every few minutes" with
  1-2% error per three-minute run.
- The online origin of the L/R bits is the SLC beam byte of the beam pulse record: MACH
  bits 0-1, PMON bits 2-3, KVM bit 6, and "Beam-Beam deflection scan going on" bit 7
  (`WA/sldwww/s120/s120_bprmap_96.html`, 1996). These are the bits the PHBEAM STATUS
  word summarizes.
- Filled by RECBM: "The bank is filled by the routine RECBM" (template note 3), and the
  workbook processor table has `BEAM RECBM fill PHBEAM` (`WA/sldwww/workbook/procjob1.html`).
- The published dataset paper describes PHBM as holding "per-event electron-beam
  polarization with its associated uncertainty" (Mach. Learn.: Sci. Technol. 7, 050602
  (2026), doi:10.1088/2632-2153/aea5d7).

### Current decoder
`src/banks/PHBM.cpp` reads ecm +0, decm +4, pos +8..+16, dpos +20..+40, pol +44,
dpol +48, and returns 60 without reading +52..+59. `PHBM.hpp` keeps
`//int32_t status` and `//float bpol` commented out, which reflects the template
fields with no tested offsets.

### Why MC PHBM was declared invalid
- The v3 Zenodo release (record 22732257, 2026-09-13) states that "The PHBM bank is not
  valid in the simulated files" and that its beam information "must not be used".
- `JazelleFile::parseMiniDst` reads PHBM directly after the PHKCHRG pass-2 words
  (`src/JazelleFile.cpp`, the PHKCHRG and PHBM blocks). It has no PHKMC1 step, although
  the TOC has `n_PhKMC1` (index 10) and the MC records of the hex dumps have 28 to 88
  PHKMC1 banks. In MC the reader's "PHBM" therefore decodes the start of PHKMC1.
  One of the hex dumps agrees: "BEAM" sits 1237 B after the reader's PHBM offset with
  n_phkmc1 = 46, and 46 x 24 + 60 + 72 + 1 = 1237.
- At the true offset, MC PHBM holds sensible values in the five events: ecm 91.06 to
  91.32, decm 0.05, pos (0, 0, z) with z within 0.003 cm of MCBEAM +16, dpos
  (0.00035, 0, 0.00035, 0, 0, 0.07), pol = +/-1 matching MCBEAM +72, and +48, +52,
  +56 all 0.
- Hypothesis H-P4 below tests whether "invalid in MC" was only the reader offset.

## GAP_WORD (data and MC, 4 B)

### Evidence
- Position: in data it follows PHEVCL. In MC it follows MCBEAM. It always comes just
  before the PHVXOV banks (record-tail structure). It is 0 in every record so far,
  including the five events of the hex dumps.
- The `TAIL_SIZES` comment in `tools/bank_lab/bank_lab/config.py` ("data tail without PHVXOV is 72 + 4
  bytes") says the word is there even when PHVXOV is absent.
- The memo's PHEVCL quirk: "PHEVCL is not aligned at the end". PHEVCL "has one more I*2
  (or one fewer) than it needs" (`compress.html`, item 12). That cannot explain this
  word, because in MC the word comes after MCBEAM, and MCBEAM's floats are aligned
  exactly at PHEVCL + 72.
- PHVXOV is not in the 1995 compressed list. It was added later: the MC guide (2000)
  says for some R17 datasets "the PHVXOV banks were missing", fixed in R17A. In the TOC
  (`src/PHMTOC.cpp`), `n_PhVxOv` is the last of 17 counts, after `n_McBeam` (14) and
  `n_PhKElId` (15). The hex dumps show TOC version 4.0. The memo says new formats bump
  "the version number, stored in the table of contents".
- Packing rule: for a variable-length block, "The size of the block should be stored
  first ... in a fixed place" (`compress.html`, converter section). A zero word in front
  of PHVXOV, in records where n_phvxov > 0, rules out a PHVXOV byte count or bank count.
- PHKHIT, an optional bank "currently under consideration for addition" in 1995, would
  be stored with PHKLUS (memo item 11), not here.

## Testable hypotheses

Labels follow the lab rules: confirmed requires a physics check that beats the
shuffled null, and plausible requires a data-derived consistency check.

| ID | Block, offset | Likely type | Hypothesis | Check that could confirm it |
|---|---|---|---|---|
| H-M1 | MCBEAM +0..+7 | ascii8 | Constant string `XBEAM   ` (a STRING*8 data field, perhaps the beam mode or source) | `constant_within` file and over the whole MC sample (plausible at most) |
| H-M2 | MCBEAM +8, +12, +16 | f4 x3 | Generated IP (x, y, z) in cm | Exact equality with `ctx.mchead_ipx/ipy/ipz`. Correlation of +16 with `ctx.phbm_pos_z` (true offset), r near 1 against the null |
| H-M3 | MCBEAM +20..+32 | f4 x4 | Total beam four-momentum (px, py, pz, E) = p(e-) + p(e+) | Exact relations +20=+40+56, +24=+44+60, +28=+48+64, +32=+52+68. Physics: the sum of final-state MCPART (E, pz) equals (+32, +28), beating the null |
| H-M4 | MCBEAM +36 | f4 | Invariant mass sqrt(s) = sqrt(E^2 - p^2) | Relation to within 1-2 ulp. Physics: `ctx.phbm_ecm - (+36)` has mean near 0 and std near `ctx.phbm_decm` (0.05 GeV) in MC, versus a wider spread under the null |
| H-M5 | MCBEAM +40..+52 | f4 x4 | e- four-momentum (px, py, pz, E), with pz = -E (beam along -z) | pz < 0 and pz = -E in every record. If MCPART stores the incoming beams, the first e- row matches |
| H-M6 | MCBEAM +56..+68 | f4 x4 | e+ four-momentum, pz = +E | Same checks with sign + |
| H-M7 | MCBEAM +72 | f4 in {-1, +1} | Electron helicity (the "average polarization" of a 100% polarized MC) | Primary-quark A_FB against the e- direction (-z) flips with +72, with size near (3/4)A_q (about 0.5 for u/c, 0.7 for d/s/b). The N(+1)/N(-1) ratio departs from 1 by about A_LR (0.15): the larger population is left-handed. Equals `ctx.phbm_pol` per event |
| H-P1 | PHBM +20..+40 | f4 x6 | DPOS packed lower triangle (xx, xy, yy, xz, yz, zz). MC values look like sigmas in cm (3.5 um transverse, 0.07 cm longitudinal), not variances | Off-diagonals +24, +32, +36 zero or small. Physics in data: per-event track-z spread around `pos_z` (PHCHRG/PHPSUM start z) has std near +40, beating the null |
| H-P2 | PHBM +52 (or +56) | bits32 | STATUS word (1993 bit list as a dated hint) | Bit profile in data. Physics: an L/R bit pair (template bits 12-17) tracks sign(pol), beating the null. HALFWVIN-like bits stay constant within a run. MC 0 |
| H-P3 | PHBM +56 (or +52) | f4 in {-1, 0, +1} | BPOL, the per-event helicity sign | Raw words 0x00004080/0x0000c080/0. pol x BPOL keeps a constant sign within runs, or BPOL = sign(pol). Physics: data A_LR from BPOL alone matches A_LR from sign(pol) |
| H-P4 | PHBM in MC at the true offset | as data | MC PHBM is valid. "Invalid in MC" came from the reader skipping PHKMC1 | `ctx.phbm_*` ranges (ecm near 91.2, pos_x = pos_y = 0, pol = +/-1). Relations to MCBEAM: pol = +72, pos_z close to +16, ecm close to +36. The reader-offset PHBM in MC fails all of these |
| H-P5 | PHBM +44 in data | f4 | Signed per-event pol = helicity x the nearest Compton magnitude | abs(pol) piecewise constant over consecutive events (runs of identical values, updated every few minutes). Sign autocorrelation between events near 0 |
| H-G1 | GAP_WORD | u4 | Padding or reserved word | Name it padding only if the profile shows 0 in every data and MC record of the full sample |
| H-G2 | GAP_WORD | u4 | Record-level word between the 1995 compressed block and the later PHVXOV addition (a version flag or the count of an always-empty list) | Present when n_phvxov = 0 and in files from every recon version (V16A, V17, R17 MC). If always 0, it stays unknown or padding |
| H-G3 | GAP_WORD | u4 | PHVXOV family-level control word (e.g. a second-list count) | Would be nonzero in some record with n_phvxov > 0. All zero so far argues against it |

## Gaps in the documentation
- No MCBEAM, MCSLCP, PHBM, PHVXOV or PHMTOC template survives in the archived pages or
  on the live mirror. MCBEAM field names are therefore not documented anywhere we have.
- The archived HELP index lists `@PRODMCBEAM:MCBEAM.HLB` (`WA/htbin/sections.com`), but
  that help library was not archived.
- Nothing documents GAP_WORD. Every interpretation above is inferred from position and
  the memo's general packing rules.
