---
title: MCPART
summary: One entry per stored simulated particle, with its momentum, type, charge, parent and termination point.
references:
  junk1995compress: "T. Junk, *The Compressed MiniDST*, SLD web documentation (December 1995), [web.archive.org copy](https://web.archive.org/web/20000417071834/http://www-sld.slac.stanford.edu:80/sldwww/compress.html)."
  sjostrand1987jetset: "T. Sjostrand and M. Bengtsson, *The Lund Monte Carlo for jet fragmentation and e+e- physics: JETSET version 6.3, an update*, Comput. Phys. Commun. **43** (1987) 367."
  lo2026parnassus: "Y.-F. Lo, C. L. Cheng and B. Nachman, *Cross-detector transfer learning with Parnassus: from ALEPH to SLD*, [arXiv:2609.25061](https://arxiv.org/abs/2609.25061) (2026)."
---

MCPART holds one entry per stored simulated particle, from the event generator and from
the detector simulation: its momentum, type, origin, termination point, parent and charge.

The particle code `ptype` is not a PDG code. No surviving document defines it, and the
masses of two-body decays in the bank show that it follows the numbering of JETSET 6
[@sjostrand1987jetset]. One packed word holds the entry's id, its parent's id, its charge
and a flag for an omitted energy. The energy of photons, neutrinos, electrons, muons,
pions, kaons, protons and neutrons, whose masses the compressor assumes, is omitted and
must be rebuilt from the momentum and the mass [@junk1995compress].

The MCPART of a mini-DST is not the full simulation record. About a fifth of the ids
survive, and the kept set is closed under parent links: 99.2% of the kept particles have a
kept parent and the rest have none, so the compressor removed whole branches of the decay
tree, never a link inside a kept chain. The first ids, a consecutive block 1 to k with k
between 33 and 235 (median 93), are always kept; they hold the primary quarks and the
generator history. Which rule chose the rest, an energy threshold, the origin of the
particle in the generator or in the detector simulation, or whether it or its descendants
left a track or a cluster, is not known
([issue 50](https://github.com/HEP-KE/jazelle_reader/issues/50)).

!!! warning "Charge and energy"
    jazelle 0.4.0 and earlier decode the charge with the sign inverted and the magnitudes
    1/3 and 2/3 swapped, and rebuild an omitted energy with the masses of another particle
    numbering. The [known issues](../../guide/known-issues.md#mcpart-charge) give the
    corrections.

![Byte map of an MCPART entry: 36 bytes, or 40 when the energy is stored.](../../figures/bank-mcpart.svg)

<!-- generated:bank MCPART -->
| # | Offset | Type | Field | Python | Meaning | Basis |
|---|---|---|---|---|---|---|
| 1 | +0 | VAX F float | `px` | `px` | x momentum (GeV) of the particle at its point of origin | template |
| 2 | +4 | VAX F float | `py` | `py` | y momentum (GeV) of the particle at its point of origin | template |
| 3 | +8 | VAX F float | `pz` | `pz` | z momentum (GeV) of the particle at its point of origin | template |
| 4 | +12 | uint32 | `id_word` | `id`, `parent_id`, `charge` | Packed word: own bank id, parent bank id, charge code and E-omitted flag; bits 0-12: MCPART bank id of this entry (template maximum 5000); bits 13-25: parent_id: Bank id of the parent MCPART entry (template PARENT key); bits 26-28: charge magnitude index: Index of \|charge\| in 0, 1/3, 2/3, 1, 2, 3, 4, 5 (units of e); bit 29: charge negative: Sign bit: set means the charge is negative; bit 30: E omitted: Set when E is not stored and must be rebuilt from the particle mass | memo |
| 5 | +16 | int32 | `ptype` | `ptype` | Particle type code, not a PDG id; numbering undocumented, inferred as JETSET 6 | template |
| 6 | +20 | int32 | `origin` | `origin` | Bit word recording where the particle came from and how it ended (see bits); bit 0: DECAYED: decayed by the generator; bit 1: DECAYFLT: decayed in flight in the detector simulation; bit 2: BEAMPIPE: left down the beam pipe without hitting the detector; bit 3: NOINTER: traversed the detector without interacting; bit 4: STOPPED: energy below the cut; other bits may say why; bit 5: INTERACT: interacted; bit 6: INTSHDEP: interacted; outcome depends on the shower-deposition choice; bit 8: PRIMARY: from the e+e- primary interaction vertex; bit 9: ISTOP1: GEANT ISTOP=1 with KCASE not DCAY, HADR or photon PAIR; bit 10: ISTOP2: GEANT ISTOP=2 with KCASE not STOP; bit 11: KALTOCDC: shower albedo from the calorimeter back into the central detector; bit 12: SWERROR: error while tracking the particle through the detector; bit 13: SW2MNYST: tracking aborted after too many steps; bit 14: SWOUTOFT: tracking aborted outside the detector's sensitive time; bit 15: EMAXTERM: EM shower axis terminated at sufficient depth; bit 16: NOTTRACK: not tracked by request (e.g. neutrinos); bit 17: ISR: initial-state radiation; bit 18: BEAM: initial-state beam particle; bit 19: PREFRAG: pre-fragmentation particle (parton, gluon); bit 20: SWUM: produced by the detector simulation | template |
| 7 | +24 | VAX F float | `xt_x` | `xt_x` | x (cm) of the termination point, where the particle decayed, interacted or stopped | template |
| 8 | +28 | VAX F float | `xt_y` | `xt_y` | y (cm) of the termination point, where the particle decayed, interacted or stopped | template |
| 9 | +32 | VAX F float | `xt_z` | `xt_z` | z (cm) of the termination point, where the particle decayed, interacted or stopped | template |
| 10 | +36 (if stored) | VAX F float | `e` | `e` | Energy (GeV); stored only for species outside the compressor's fixed mass list | template |

Table: Fields of MCPART.

Caveats:

- `id_word`: The memo fixes the content (13-bit ids, 4-bit charge, one E flag) but not the bit positions, which come from the reader. jazelle 0.4.0 and earlier swap the charges 1/3 and 2/3 and invert the sign ([known issues](../../guide/known-issues.md#mcpart-charge)).
- `ptype`: The template names no numbering. The JETSET 6 reading (1 gamma, 7 e-, 8 nu_e, 9 mu-, 10 nu_mu, 12 nu_tau, 17 pi+, 18 K+, 23 pi0, 37 K0S, 38 K0L, 41 p, 42 n; quarks 501-505; negative for antiparticles) is inferred from two-body decay masses and production patterns, not documented. The Parnassus study [@lo2026parnassus] independently identifies codes 7-10 and 41-42 as e, nu_e, mu, nu_mu, p, n. The C++ header and the README of jazelle 0.4.0 call it a LUND or PDG code.
- `origin`: Bit 8 (PRIMARY) was not seen set in a check of mini-DST MC records, so it cannot select generator particles.
- `e`: jazelle 0.4.0 and earlier rebuild an omitted E with the masses of another particle numbering ([known issues](../../guide/known-issues.md#mcpart-energy)).

<!-- /generated:bank MCPART -->
