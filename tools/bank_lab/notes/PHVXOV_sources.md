# PHVXOV sources: PHVXOV_HEADER, PHVXOV_HIT

Documentation context for the PHVXOV bank group (per-track VXD3 hit lists), compiled
2026-11-17. It collects what the archived SLD documents, the current readers, the census of
the raw files and hex dumps of three raw MC records say about the two blocks, and turns that
into hypotheses to test against the data. Nothing here is a validated layout. Short quotes are
verbatim from the source.

`WA/` below stands for `https://www-sld.slac.stanford.edu/`, the host of the archived SLD
pages. Reader source files are cited by their path in this repository.

## Templates are dated hints

No PHVXOV template survives, in the web archive or on the live mirror
(`https://www-sldnt.slac.stanford.edu/sld/Home/ducs/prod/dst/phvxov.template` returns 404,
fetched 2026-11-17). The templates below are the closest analogs from the VXD
reconstruction code. Every one predates the 1996-98 files, and none of them describes
PHVXOV itself.

Known drift between templates and disk: PHPSUM dropped a pointer, MCPART was reordered,
the PHPOINT mask order differs, and PHEVCL is 72 B on disk against a 30 B template. The
1995 memo says any change to a compressed bank needs matching changes to the hard-wired
compressor (`WA/sldwww/compress.html`). Agreement with a template never raises a label.

| Template | Revision / date | Relevance |
|---|---|---|
| `WA/ducs/dev/vtx/VXVEC.TEMPLATE` | v1.06, 5 Feb 1993 (Strauss) | Track-linked cluster list, one block per cluster: closest structural analog |
| `WA/ducs/dev/vtx/VXCLUS.template` | v1.10, 7 Jul 1995 (Strauss) | One bank per cluster: global and local centroid, errors, pixel count, pulse height |
| `WA/ducs/dev/vtx/VXRES.template` | v1.00, 6 Jan 1993 (Strauss) | Track-cluster residuals per CCD |
| `WA/ducs/dev/vtx/VXLKINF.template` | v0.01, 16 Sep 1993 (Strauss) | CDC-VXD link summary per track |
| `WA/ducs/dev/vtx/VXMCHIT.template` | v1.01, 9 Jul 1990 (Strauss) | MC truth hit per CCD: local point and MC track number |
| `WA/ducs/dev/vtx/VX3CCDX.template` | v0.00, 5 May 1995 (Strauss) | VXD3 CCD geometry, MAXID=96 |
| `WA/ducs/dev/vtx/VXRECP.template` | v0.03, 10 Nov 1998 (Su Dong) | Reconstruction control, cluster error scale factors |
| `WA/ducs/prod/dst/phdcv.template` | v0.03, Sep 1995 (V. Serbo) | VXDHITS sub-layer bitmask, NHITV, pointer to PHVXD |
| PHVXOV, PHVXD, PHCHRG, PHMTOC | none archived | |

## Sources consulted

| Source | Date | What it contributes |
|---|---|---|
| `WA/sldmcwww/mc/guide.html` (M. Kalelkar) | "Updated 15 September 2000" | Only archived mention of PHVXOV |
| `WA/sldwww/vxddoc/vtxdoc.html` | server date 2 Nov 1997 | VXD reconstruction steps, which step writes the DST |
| `WA/HELP/@DEVVTX%3aVTX.HLB/{VXFPHV,VXAXES,VXIDLSC,VXSLDX3,VXREC1H}/index.html` | VXFPHV v1.02, 4 May 1993; others undated | CCD id utilities, local CCD axes |
| `WA/sldwww/physics/vxd3.html` (T. Johnson, after J. Brau) | server date 2 Nov 1997 | VXD3 CCD count and layer radii |
| `WA/sldwww/physics/heavy/rbrc/rbrc-physnote-v31.ps` | Draft 3.1, 28 Feb 2005 | Radii, field, hit resolution, 1996 hit efficiency |
| T. Abe, "Current Performance of the SLD VXD3", hep-ex/9909048, SLAC-PUB-8239 (via ar5iv) | Sep 1999 | CCD size, ladder overlaps, resolution |
| J. E. Brau, "VXD3: The SLD vertex detector upgrade based on a 307 Mpixel CCD system", IEEE TNS 43 (1996) 1107 (OSTI 382977) | 1996 | Design reference, not read in full |
| `WA/sldwww/compress.html` (T. Junk) | 2 Dec 1995 | Compressed-record rules (PHVXOV not yet in it) |
| `include/jazelle/banks/PHCHRG.hpp` | commit 62dc080, 2026-04-05 | PHCHRG fields usable as context (hlxpar, imc, nhitv, vxdhit, chi2v) |
| `src/PHMTOC.cpp` | jazelle 0.4.0 | TOC slot of n_phvxov |
| `src/sld_resurrect/kinematics.py` of `github.com/HEP-KE/sld-resurrect` | commit dcfaaeb, 2026-07-07 | hlxpar convention |
| Hex dumps of raw MC records | 2026-07-06 | Raw MC tails with PHVXOV banks (events 2, 11 and 7) and MCPNT of event 2 |
| Census tables (`bank_lab.census`) and the tail walk of all files (`bank_lab.tail`) | 2026-11-17 | n_phvxov per recon version, hits-per-bank histogram |

## What the documents say about PHVXOV

- The MC guide is the only archived page naming the bank. Some Recon 17 MC lacked it
  (`WA/sldmcwww/mc/guide.html`, 15 Sep 2000): "For the remaining five, the PHVXOV banks
  were missing". The fix was a regeneration: "(R17A included the PHVXOV banks)". The bank
  is optional for some analyses: "Analyses that don't need PHVXOV may wish to use these
  R17 datasets".
- PHVXOV is absent from the 1995 compressed-bank list (`WA/sldwww/compress.html`, 2 Dec
  1995), so it was added to the mini-DST after that memo. The name is never expanded in
  any archived page.
- The raw mini-DST files studied here are later than the guide: data are `rec96v18a`,
  `rec97v18`, `rec98v18_{win,spr,sum}` and MC is `e-mc74_96r18` (Recon 18, from the file
  names). One unreadable `mcwab_96r14` MC file has TOC version 3.0 instead of 4.0 (census),
  so its n_phvxov is not meaningful.
- In the TOC, `n_PhVxOv` is the last of 17 counts, index 16 (`src/PHMTOC.cpp`,
  jazelle 0.4.0). It counts banks, not hits.
- The VXD reconstruction writes its best track-cluster association to the DST in the last
  step (`WA/sldwww/vxddoc/vtxdoc.html`, 1997): "the best candidate(s) are stored in the
  DST." That step, VXFPHV, is documented as "VTX Fill PHDCV template" (HELP VXFPHV,
  v1.02, 4 May 1993). Which routine fills PHVXOV is not documented.
- Track candidates need at least two clusters, with one-hit links handled separately
  (`vtxdoc.html`): "at least one primary cluster and one secondary cluster". VXREC1H
  "constrains the CDC track to go through the IP" for one-hit links (HELP VXREC1H). The
  census agrees: 1 bank with one hit against 9.15 M banks with three (below).
- MC events carry overlaid real background (`vtxdoc.html`): "overlaying random trigger
  data events with Monte Carlo simulated events". MC hits without MC truth are expected.
- The 1995 converter rule explains a count stored early in a bank (`compress.html`): "The
  size of the block should be stored first in the compressed record". Pointers travel as
  ids: "pointers are stored as bank ID's". Jazelle headers are dropped: "Each bank
  benefits from not having its Jazelle header stored".

## VXD3 geometry and performance (for physics checks)

- Three layers, 96 CCDs (`WA/sldwww/physics/vxd3.html`, 1997): "a total of 96 CCDs which
  have 307 million pixels". Radii there: "placed at 28.0mm, 38.1mm, 48.3mm radii". The
  Rb/Rc note gives "radii of 2.7, 3.8 and 4.8 centimeters" (Draft 3.1, 2005). Abe (1999)
  quotes "the layer-1 radius of 28.0mm" with 38.2 and 48.3 mm for layers 2 and 3.
- CCDs are 80 mm x 16 mm active, 4000 x 800 pixels of 20 um (Abe 1999). Two CCDs cover the
  159 mm ladder, overlapping about 1 mm near z = 0. Ladders are "placed in a 'shingled' layout
  with a small cant angle" of 9 to 10 deg, with an azimuthal overlap of 300 um to 1 mm.
- Ladders per layer (12, 16, 20) are not stated in any source read here. They follow from
  96 CCDs, 2 CCDs per ladder and the CCD id ranges in the dumps below, so treat them as a
  data-derived hypothesis.
- Hit resolution: "~4 um in both azimuthal and z directions" after track-based alignment
  (Rb/Rc note, 2005, symbols transliterated from the PostScript). Abe gives about 3.8 um. Magnetic field: "uniform axial magnetic
  field of 0.6T" (Rb/Rc note).
- 1996 is worse: "lower overall VXD hit efficiency due to electronics problems" (Rb/Rc
  note). Expect fewer hits per bank and more 2-hit banks in `rec96v18a`.
- CCD ids: VX3CCDX has MAXID=96 and fields LAYER, SECTOR, "CCD number (0-7) on ladder"
  (5 May 1995). VXIDLSC converts "the unique CCD identifier" to layer, sector and CCD
  number (HELP VXIDLSC). The formula is not in the help text.
- Local CCD axes (HELP VXAXES): "outer CCDs (odd numbered), the position of pixel 1,1 is
  at the minimum Z". Inner CCDs: "(even numbered), pixel 1,1 is at the maximum Z".
  Across the ladder, "the pixel number ... (R-address) increases with phi", and "Pixel
  (1,1) is always at the low phi side of every ladder." "Odd/even" here is the CCD number
  on the ladder (0-based), not the unique id.
- VXSLDX3 converts local to global: "Find the SLD coordinates of a hit with local coords
  x3loc" (HELP VXSLDX3), so both coordinate sets may be stored.

## Analog templates, field by field

### VXVEC (v1.06, 5 Feb 1993): a track-linked cluster list
Bank header: NLAYS, LAYS(4), SUBLAYS(12) ("SUBLAYS(i) = 1 if sublay i is on vector"),
VECTYP, DCTK ("drift chamber trk num if VECTYP=1"), VXMCID, QUALITY, NCLUS. The cluster
block `CLUS(NCLUS<3)` holds 2 integers and 16 reals (18 words): CCDID, ICLUS, X3CLUS(3)
("SLD coordinate of cluster"), CLUSERR(3) ("dx, d(phix), dz including geometry"),
DTFIT, DZFIT ("Residual between PHDCV track & cluster"), DTNORM, DZNORM, E3CLUS(3)
("Diagonal elts of clus err mat, incl geo."), DTTKCL, DZTKCL, SIGTKCL. The shape (a track
number in the header, a CCD id and global xyz first in each block) matches PHVXOV, but
the 80 B PHVXOV hit is 20 words, not 18, and the dumps show no residual-like pairs.

### VXCLUS (v1.10, 7 Jul 1995): one bank per cluster
CCDID ("Unique CCD number"), CLCCDID, pointer VXCPXLS, X3CLUS(3) ("cluster centroid"),
X3LCLUS(3) ("cluster centroid in local CCD coords"), X3ERR(6) ("error matrix for
centroid"), X3LERR(3) ("error on center of clus in loc CCD coord"), NPXLS ("number of
pixels in cluster"), PHTOT ("total pulse height in cluster"), XSIGMA, YSIGMA, CLUDIV,
NCDCLNK, CDCLNK(5), PHI, RADIUS, FORCLUS, BAKCLUS, CLSQUAL. The sequence X3CLUS(3),
X3LCLUS(3), X3ERR(6), X3LERR(3) is 15 reals. With an MC-truth triple appended, that
gives 18 reals, which is what the dumps show.

### VXMCHIT (v1.01, 9 Jul 1990): MC truth per CCD
CCDID, MCCCDID, PXLADR(2), XYCCD(3) ("point on CCD where track hit"), ELECHIT, MCTID
("Monte Carlo track number"). Candidate source of an MC particle id and an MC local
point in each MC hit.

### VXRES (v1.00, 6 Jan 1993) and VXLKINF (v0.01, 16 Sep 1993)
VXRES block CLUS(NCLUS<2): CCDID (" CCD hit "), INTCOD, XYZ(3) ("Intersection coord of
TRACK (SLD system)"), pointer VXCLUS, DIFZ ("Z(track) - Z(clus)"), DIFT, QUALITY.
VXLKINF block LINKS: NCLUS, VCLUS(12) ("Word describing hit on layer"), NEXPLAY, NHITLAY,
NEXPCCD, NHITCCD, EXPLAY(4), HITLAY(4), QUALITY, STATUS. Both are intermediate banks.
They suggest the alternative reading of the last float triple (track intersection
instead of MC truth) and a per-layer hit word.

### VXRECP (v0.03, 10 Nov 1998): cluster error scaling
"eSclFct(3) "Scaling factor for cluster errors"", with "(1) scale the CCD local cluster
Rphi error", "(2) scale the CCD local cluster Z error" and "(3) Unused". Added after the
last run, so it applies to the final reprocessing. The dumps show a factor 2 between
local and global errors (below).

### PHDCV (v0.03, Sep 1995) and PHCHRG
PHDCV: VXDHITS "Bits 0-11 show the (sub)layers actually hit pattern", "(up to 4 hit
sublayers/barrel for VXD3)". NHITV "Number of vertex chamber hits used in fit", NDF
"(NHIT+2*NHITV)". IMC: "MCH(2,i) = MCPART ID of track i". Pointer "PHVXD-->PHVXD" to
"information about VXD track" (PHVXD appears in the guide only as an extended-mDST bank).
The reader's PHCHRG has `imc` ("Pointer/Match to corresponding MCPART"), `nhitv`,
`chi2v` and `vxdhit` ("Bitmask indicating which specific VXD layers were hit"), commit
62dc080. hlxpar is "[phi, 1/pt, tan(lambda), x, y, z]" with "(x, y, z) is the helix
reference point" (`kinematics.py`, dcfaaeb). The sign convention of 1/pt relative to
charge is not documented.

## What hex dumps of raw MC records show (MC only)

Hex dumps of three raw MC records (events 2, 11 and 7) contain 56 PHVXOV banks with
166 hits. The banks are found by walking from MCBEAM ("XBEAM   ") + 76 B + 4 B gap word.
These are observations for hypotheses, not validations: one MC sample, no data. Hit offsets
below count from the start of the 80 B entry, floats are VAX F.

- Header: `+3748 0x00000001 / 0x00000003 / 0x00000001 / 0x00000003` (event 2) is
  [id=1, n=3, link=1, n=3]. Ids run 1..n_phvxov. Both counts agree in all 56 banks, the
  bank count equals the TOC n_phvxov (19, 17, 20), and each walk ends exactly at the end
  of the record.
  Nonzero links are unique within an event and look like a permutation of track ids
  (event 11: 1, 17, 15, 13, 8, 6, ...). Some banks have link = 0.
- Link vs MC truth (event 2 with its MCPNT entries): in all 15 banks with
  link > 0, the hit's MC id (word 0 high half) is among the MCPNT entries whose
  `phpoint_id` equals the link. The 4 banks with link = 0 carry MC ids that MCPNT assigns
  to PHPOINT 16, 17 and 19 (and several for id 33), beyond the 15 nonzero links of that
  event.
- Word 0 low half: values 2..96, split by radius into 2..24 (r 2.66-3.02 cm), 26..56
  (3.72-4.04 cm) and 58..96 (4.72-5.04 cm). Even ids always have z > 0 and odd ids
  z < 0 (0 exceptions in 166). Hit phi lies within +-16, +-12, +-9 deg of the centre of
  ladder (id - offset + 1) // 2 for 12, 16 and 20 ladders. On average z > 0 CCDs sit
  1.2-1.5 mm further out than z < 0 CCDs in every layer (opposite ladder faces, mixed with
  the shingle offsets).
- Word 0 high half: constant within 54 of 56 banks. Two banks hold consecutive values
  (309/310 and 306/307), consistent with two MC particles. Value 55537 (0xD8F1, -9999 as
  i2) appears in two banks, whose last three floats are all 0.
- Word 1: low half 1..8, high half 12..643, correlation 0.25. Every hit with low half 1
  (24 of 24) has both local errors at the maximum value (below). With low half 2, one of
  the two errors is usually at the maximum (53 of 56).
- +8, +12, +16: x, y, z in cm (radius as above).
- +20: 0.006..1.597 cm. +24: equals |z| + 0.0500 cm in all 166 hits, range 0.051..7.73.
- +28: -0.0013 in every hit.
- +32..+52 (6 words): +36, +40, +48 are 0 in every hit. +32 + +44 = 4 x (+56)^2 and
  +32 / (+32 + +44) = sin^2(phi_hit) to 1e-4 in all hits. +52 = 4 x (+60)^2 exactly.
- +56, +60: 9e-5..3.433e-4 cm, maximum 3.4329e-4 shared by both.
- +64: 0 in every hit.
- +68, +72: within 3.1 um (rms) of +20 and 4.0 um (rms) of +24 in 161 hits. +76 is
  -0.001195 in those hits. All three are 0 in the 5 hits whose word 0 high half is -9999.

## Census facts

From the tail walk of all files (`bank_lab.tail`) and the per-file census
(`bank_lab.census`), 2026-11-17. Hits per bank: 1: 1, 2: 1,449,996, 3: 9,154,744,
4: 1,182,901, 5: 106,582, 6: 43,869, 7: 2,256, 8: 501, 9: 27, 10: 1, 11: 1. Per recon version:

| Files | Records | mean n_phvxov | n_phvxov = 0 | n_phvxov > n_phchrg |
|---|---|---|---|---|
| rec96v18a | 89,915 | 10.3 | 21.9% | 19.6% |
| rec97v18 | 165,505 | 12.0 | 16.8% | 17.1% |
| rec98v18_win | 158,642 | 12.7 | 12.7% | 27.7% |
| rec98v18_spr | 105,811 | 13.9 | 7.7% | 33.8% |
| rec98v18_sum | 104,030 | 14.3 | 6.7% | 42.6% |
| e-mc74_96r18 | 231,030 | 17.6 | 0.06% | 12.5% |

Records with more banks than charged tracks are common, so some banks cannot link to a
PHCHRG track. Data maxima reach 575 banks in one record, which points to background
clusters or VXD-only vectors.

## Testable hypotheses

Labels follow the lab rules: confirmed requires a physics check that beats the shuffled
null, plausible requires a data-derived consistency check. Offsets are within the block.

### PHVXOV_HEADER (16 B)

| ID | Word | Likely type | Hypothesis | Test |
|---|---|---|---|---|
| H-H1 | +0 | i4 | Bank id, 1..n_phvxov in order | relation `f.id == entry index + 1` within record, max = ctx n_phvxov |
| H-H2 | +4 | i4 | Hit count written first for the converter (memo rule) | equals the number of hit entries walked, range 1..11 |
| H-H3 | +12 | i4 | Hit count as the bank's own field (VXVEC NCLUS analog) | `f[+4] == f[+12]` in every record and kind. Any mismatch would make one of them a different count (layers, CCDs) |
| H-H4 | +8 | i4 | PHCHRG id of the linked track, 0 for none | 0 <= link <= n_phchrg, nonzero links unique within record. PHCHRG(link).nhitv vs n_hits (equal or n_hits >= nhitv). popcount(vxdhit) vs n_hits. Hit phi and z vs the helix of PHCHRG(link), against shuffled links. In MC, hit MC id vs PHCHRG(link).imc |
| H-H5 | +8 | i4 | Alternative: PHPOINT id rather than PHCHRG id | Same tests through PHPOINT. The hex-dump match used MCPNT.phpoint_id, so check whether PHCHRG and PHPOINT ids coincide for charged tracks |
| H-H6 | +8 = 0 | | Bank without a CDC track (VXD-only vector or unlinked cluster set) | link = 0 rate is higher in 1998 summer data (more records with n_phvxov > n_phchrg). Its hits still line up on a straight line through the IP region |

### PHVXOV_HIT (80 B)

| ID | Offset | Likely type | Hypothesis | Test |
|---|---|---|---|---|
| H-W1 | +0 low | u2 | Unique CCD id 1..96: layer 1 = 1-24, 2 = 25-56, 3 = 57-96, ladder = (id - offset + 1) // 2, even id = z > 0 CCD | Hit radius vs layer from id. z sign vs parity. Hit phi vs ladder centre for 12/16/20 ladders. Two hits of one bank on the same layer should sit on adjacent ladders (phi overlap) or on the two CCDs of one ladder near z = 0 |
| H-W2 | +2 high | i2 | MC particle id of the hit (VXMCHIT MCTID analog), -9999 without MC truth | MC: equals PHCHRG(link).imc for most hits, <= n_mcpart, MCPART charge nonzero. Data: expected constant (-9999 or 0). Constancy within bank should hold for most but not all MC banks |
| H-W3 | +4 low | u2 | Number of pixels in the cluster (NPXLS) | 1 <= value <= ~10. Value 1 coincides with both local errors at maximum. Pixel count rises with \|tan(lambda)\| of PHCHRG(link), since the charge spreads along z through the epitaxial layer (beats shuffled tracks) |
| H-W4 | +6 high | u2 | Cluster pulse height (PHTOT, ADC counts) | Positive, correlates with pixel count. Rises with path length, roughly sqrt(1 + tan^2 lambda) of the linked track (beats shuffled tracks). Data and MC scales may differ |
| H-F1 | +8, +12, +16 | f4 x3 | Global cluster position x, y, z in cm (X3CLUS) | r = sqrt(x^2 + y^2) near 2.8, 3.8, 4.8 cm by layer. phi and z match PHCHRG(link) extrapolated from (x0, y0, z0) with phi0 and tan(lambda): residuals of tens of um or less against cm for shuffled tracks. A 0.6 T curvature term (about 4 mrad at r = 4.8 cm and pt = 1 GeV) matters only at the um level |
| H-F2 | +20 | f4 | Local coordinate across the ladder, cm (X3LCLUS x) | Range 0-1.6 cm (800 x 20 um). Monotonic in hit phi within a ladder (VXAXES: R-address increases with phi) |
| H-F3 | +24 | f4 | Local coordinate along the ladder, cm (X3LCLUS y) | `+24 == abs(z) + 0.05` exactly (0.5 mm of each CCD past z = 0, matching the ~1 mm overlap). Range 0-8.0 cm |
| H-F4 | +28 | f4 | Local depth coordinate of the centroid, cm, fixed at -0.0013 | constant_within file, in data and MC |
| H-F5 | +32..+52 | f4 x6 | Global 3x3 position error matrix, upper triangle row-wise: xx, xy, xz, yy, yz, zz (X3ERR(6) analog) | xx + yy = (2 x local rphi error)^2, xx / (xx + yy) = sin^2(phi_hit), zz = (2 x local z error)^2. Diagonals positive. Off-diagonal slots (+36, +40, +48) zero everywhere. The factor 2 would be VXRECP eSclFct. Check whether it is the same in 1996, 1997, 1998 and MC |
| H-F6 | +56, +60 | f4 x2 | Local cluster position errors in rphi and z, cm (X3LERR(1:2)) | Positive, capped at 3.433e-4 cm. At the cap when the cluster is one pixel wide in that direction. Typical values a few um, as the quoted 3.8-4 um resolution suggests |
| H-F7 | +64 | f4 | Third local error (X3LERR(3), depth), unused | Zero everywhere: name as padding only if the profile is zero in both kinds |
| H-F8 | +68, +72, +76 | f4 x3 | MC truth point in local CCD coordinates (VXMCHIT XYCCD analog) | MC: +68 and +72 within a few um of +20 and +24, +76 constant (-0.001195), all zero when +2 = -9999. Data: all zero. If data are nonzero, the alternative is the track intersection in local coordinates (VXRES XYZ analog); test that against PHCHRG(link) |

### Cross-checks between blocks
- Sum of n_hits over banks with link = k against PHCHRG(k).nhitv, per record.
- Per track, the layer pattern from the CCD ids against the vxdhit bitmask. PHDCV says up
  to 4 sub-layers per barrel in bits 0-11, so try bit = 4 x (layer - 1) + sub-layer, with
  sub-layer built from the ladder face (id parity) and the shingle position.
- Banks per record against the TOC count: the walk already relies on n_phvxov. A
  mismatch would show as leftover bytes.

## Open questions
- What "OV" stands for. No archived page expands the name.
- Whether link is a PHCHRG or a PHPOINT id. Both are bank ids in the compressed record
  and may coincide for charged tracks.
- Why some banks have link = 0 while their MC ids map to existing PHPOINT entries
  (event 2 of the hex dumps). The PHCHRG count of that event is not in the dumps.
- Whether the last float triple is MC truth (zero in data) or a track intersection.
- The ladder counts 12/16/20 and the CCD id formula. VXIDLSC defines the mapping, but its
  help text has no formula.

## Searched without result
- Web archive: a case-insensitive search for "phvxov" over the archived pages of both hosts
  finds only the two copies of the MC guide (`WA/sldmcwww/mc/guide.html`,
  `https://slacvx.slac.stanford.edu/sldmcwww/mc/guide.html`, identical). No PHVXOV or PHVXD
  template, no PHMTOC template, no Java reader source.
- Live mirror (2026-11-17): `.../Home/sldwww/vxddoc/vtxdoc.html` has the same content as
  the archived copy and names no DST VXD bank. `.../Home/ducs/prod/dst/phvxov.template`
  returns 404. A web search for "PHVXOV" returns nothing relevant.
