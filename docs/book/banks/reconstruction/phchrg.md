---
title: PHCHRG
summary: One entry per charged track, with the helix and its error matrix, the hit counts, the fit quality and the ionization loss.
references:
  strauss1994mdst: "M. Strauss, *The SLD Mini-DST, Version 1.0*, SLD web documentation (March 1994), [web.archive.org copy](https://web.archive.org/web/20000119035549/http://www-sld.slac.stanford.edu:80/sldwww/mdst/mdst.html)."
  sldworkbook: "E. Weiss, *Workbook for SLD Offline Users: Data Exercise 1, Using Data Banks*, SLD web documentation (January 1995), [web.archive.org copy](https://web.archive.org/web/20260417000329/https://www-sld.slac.stanford.edu/sldwww/workbook/datajob1.html)."
  recon12: "SLD Collaboration, *Recon 12 description*, SLD web documentation (1995-1996), [web.archive.org copy](https://web.archive.org/web/20100708105137/http://www-sld.slac.stanford.edu/sldwww/recon12.html)."
  recon12a: "SLD Collaboration, *RECON12A: fixes to recon 12 miniDST*, SLD web documentation, [web.archive.org copy](https://web.archive.org/web/20100708121144/http://www-sld.slac.stanford.edu/sldwww/recon12a.html)."
  phdctemplate: "T. Johnson and R. Dubois, *PHDC: drift chamber track segment*, version 2.10, SLD DUCS bank template (February 1996), [web.archive.org copy](https://web.archive.org/web/20010906104219/http://www-sld.slac.stanford.edu:80/ducs/prod/dst/phdc.template)."
  phdcvtemplate: "T. Johnson and R. Dubois, *PHDCV: central drift chamber track segment*, version 0.03, SLD DUCS bank template (September 1995), [web.archive.org copy](https://web.archive.org/web/20010906105156/http://www-sld.slac.stanford.edu:80/ducs/prod/dst/phdcv.template)."
---

PHCHRG holds one entry per reconstructed charged track, from the combined fit of the drift
chamber and the vertex detector: the helix and its error matrix, the track parameters at the
first drift-chamber hit, the hit counts, the fit quality, the VXD3 layers hit and the
encoded ionization loss.

The helix parameters `hlxpar` are the azimuth $\phi_0$, the inverse transverse momentum
$1/p_T$, the dip $\tan\lambda$ and the point (x, y, z) of the track [@sldworkbook]. The
inverse momentum, `hlxpar[1]`, is stored without sign and the charge is a separate field,
so

$$
p_x = \frac{\cos\phi_0}{|\mathtt{hlxpar}[1]|},\qquad
p_y = \frac{\sin\phi_0}{|\mathtt{hlxpar}[1]|},\qquad
p_z = \frac{\tan\lambda}{|\mathtt{hlxpar}[1]|}.
\label{eq:phchrg-momentum}
$$

`dhlxpar` packs the symmetric 5 x 5 error matrix of the five fit parameters into 15
numbers, and `tkpar` with `dtkpar` do the same for the track parameters at the first
drift-chamber hit. The notes on reconstructions 12 and 12A describe the impact parameters
and the swim status [@recon12; @recon12a].

No PHCHRG template survives beyond its header, the `hlxpar` line and one note, which the
offline workbook quotes [@sldworkbook]. Apart from `hlxpar`, `dhlxpar` and `dedx`, fields
whose basis is a template take the definition of the word of the same name in the PHDC and
PHDCV templates [@phdctemplate; @phdcvtemplate], from which the 1994 memo says PHCHRG was
compiled [@strauss1994mdst].

![Byte map of a PHCHRG entry, 236 bytes after its id word.](../../figures/bank-phchrg.svg)

<!-- generated:bank PHCHRG -->
| # | Offset | Type | Field | Meaning | Basis |
|---|---|---|---|---|---|
| 1 | +0 | 6 x VAX F float | `hlxpar` | helix phi (rad), 1/pT (1/GeV), tan(lambda), and reference point x, y, z (cm) | template |
| 2 | +24 | 15 x VAX F float | `dhlxpar` | covariance of (phi, 1/pT, tan lambda, TSI, ETA), 15 packed elements | template |
| 3 | +84 | VAX F float | `bnorm` | normalisation of the 2D impact parameter | reader only |
| 4 | +88 | VAX F float | `impact` | 2D impact parameter (cm) | reader only |
| 5 | +92 | VAX F float | `b3norm` | normalisation of the 3D impact parameter | reader only |
| 6 | +96 | VAX F float | `impact3` | 3D impact parameter (cm) | reader only |
| 7 | +100 | int16 | `charge` | track charge, +1 or -1 | paper |
| 8 | +102 | int16 | `smwstat` | status of the swim (extrapolation) of the track to the beam line | reader only |
| 9 | +104 | int32 | `status` | track status bits, including a CUTFLAG bit that excludes the track from jet finding | memo |
| 10 | +108 | VAX F float | `tkpar0` | zero track parameter: radius rho (cm) of the first CDC hit | template |
| 11 | +112 | 5 x VAX F float | `tkpar` | parameters at first CDC hit: xphi (rad), z (cm), phi, lambda (rad), q/pT (1/GeV) | template |
| 12 | +132 | 15 x VAX F float | `dtkpar` | error matrix of tkpar, packed (1,1), (2,1), (2,2), (3,1), ... | template |
| 13 | +192 | VAX F float | `length` | fitted track length (cm) | template |
| 14 | +196 | VAX F float | `chi2dt` | chi-squared of the CDC drift-time fit | template |
| 15 | +200 | int16 | `imc` | MC only: Monte Carlo track id, the MCPART id of the track's particle | template |
| 16 | +202 | int16 | `ndfdt` | degrees of freedom of the drift-time fit chi2dt | template |
| 17 | +204 | int16 | `nhit` | number of CDC hits used in the drift-time fit | template |
| 18 | +206 | int16 | `nhite` | number of expected CDC hits | template |
| 19 | +208 | int16 | `nhitp` | number of potential CDC hits | template |
| 20 | +210 | int16 | `nmisht` | MC only: number of missing hits | template |
| 21 | +212 | int16 | `nwrght` | MC only: number of wrongly associated hits | template |
| 22 | +214 | int16 | `nhitv` | number of VXD hits used in the combined CDC+VXD fit | template |
| 23 | +216 | VAX F float | `chi2` | total chi-squared of the combined CDC+VXD fit | template |
| 24 | +220 | VAX F float | `chi2v` | chi-squared contribution from the VXD hits | template |
| 25 | +224 | int32 | `vxdhit` | bit pattern of the VXD3 sub-layers hit, bits 0-11 | template |
| 26 | +228 | int16 | `mustat` | muon (WIC) identification status code | reader only |
| 27 | +230 | int16 | `estat` | electron identification status code | reader only |
| 28 | +232 | int32 | `dedx` | CDC dE/dx word, a 32-bit integer of undocumented encoding | template |

Table: Fields of PHCHRG.

Caveats:

- `hlxpar`: The template gives no units, and the SLD Workbook gives HLXPAR(2) in 1/GeV. 1/pT is stored positive for both charges, and the sign is in charge. The notes on reconstruction 12A put the reference point at the closest approach to the beam line, except for tracks whose swim was not attempted (SWMSTAT 30).
- `dhlxpar`: TSI and ETA are the two distances of the helix from a reference point that note 3 of the PHCHRG template defines (TSI = TN.DELTA, ETA = TQ.DELTA). The packing order (1,1), (2,1), (2,2), (3,1), ... is stated for DTKPAR in the PHDC template, not for DHLXPAR. The data check under bnorm fits it.
- `bnorm`, `impact`: The C++ header calls bnorm the 2D impact parameter and impact its error or significance, the reverse of the C++ source. The SLD Workbook uses IMPACT as the impact parameter in cm, which sides with the source. In a data check impact/bnorm equals the square root of dhlxpar element 10 (the TSI variance), so bnorm reads as the impact-parameter significance, which no document states. The stored impact has no sign in the data checked, and its reference point is not documented.
- `b3norm`, `impact3`: The C++ header calls b3norm the 3D impact parameter and impact3 its error or significance, the reverse of the C++ source. The reconstruction-12 notes call the pair (IMPACT3, B3NORM) the 3D impact parameter values, computed with correct IP handling from reconstruction 12 on, and speak of the impact parameter and its error estimate without saying which word holds which. Both hold -999 when the 3D impact parameter was not computed.
- `smwstat`: The SLD reconstruction notes spell the word SWMSTAT. They document only the value 30, swim not attempted, for which hlxpar is not at the closest approach to the beam line. The same notes say reconstruction 12A swam those tracks. Other codes are not documented.
- `status`: The bit position of CUTFLAG in PHCHRG is not documented (it is bit 0 in the PHPSUM template). Stored tracks carry several low bits set by the reconstruction, whose meanings are not documented.
- `tkpar0`: PHCHRG does not store REFSYS. In the endcap reference system the zero parameter would be z instead of rho. The reader calls it the initial or reference-point track parameter.
- `tkpar`: The PHDC template names the first parameter PHI, the PHDCV template XPHI, the azimuth of the starting point. A data check agrees with the PHDCV order: tkpar(4) closely follows the arctangent of hlxpar tan(lambda) and the sign of tkpar(5) is the charge. The templates give no units. The reader calls tkpar alternative fit parameters, for example at the calorimeter face.
- `length`: The template gives no unit, so the cm is an assumption.
- `nhit`: PHDCV also has an NHIT, the total number of hits in the combined CDC+VXD fit, and the reader's "total number of hits on track" fits that one. The PHDC reading rests on the position of nhit among the PHDC words (chi2dt, ndfdt, nhite, nhitp).
- `nhitp`: The C++ header calls it the number of hits used in the final fit. The C++ source and the PHDC template call it the number of potential hits.
- `nwrght`: The C++ source calls them wrong-way hits and the C++ header wrong or noise hits. The PHDC template says wrong associated hits, filled for MC tracks.
- `vxdhit`: PHDCV holds this as a 16-bit word followed by the 16-bit HITEXP, the sub-layers hit by the MC track. PHCHRG stores one 32-bit word, and in MC its bits 16-27 repeat the sub-layers whose hit comes from the track's own MC particle (the PHVXOV decoding), which fits HITEXP.
- `mustat`, `estat`: The codes are not documented. The PHCHRG template, as the SLD Workbook quotes it, gives the word a nonzero default value.
- `dedx`: The encoding is not documented. PHDC stores DEDX, DDEDX and NHITDE as separate words, so the 32-bit word may pack several of them. The reader exposes the raw integer.

<!-- /generated:bank PHCHRG -->
