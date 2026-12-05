---
title: Open questions
summary: What the files leave open about the decoded banks, in order of value, and what the data cannot decide at all.
references:
  junk1995compress: "T. Junk, *The Compressed MiniDST*, SLD web documentation (December 1995), [web.archive.org copy](https://web.archive.org/web/20000417071834/http://www-sld.slac.stanford.edu:80/sldwww/compress.html)."
  issue50: "jazelle_reader issue 50, *Which MCPART, PHKLUS and PHKMC1 entries does the mini-DST compressor drop?* (2026), [github.com/HEP-KE/jazelle_reader/issues/50](https://github.com/HEP-KE/jazelle_reader/issues/50)."
---

Some questions about the decoded banks have no answer in the files. The programs that
wrote the format, the compressor, decompressor and converter PHMKBM, PHLKBM and PHCVBM
[@junk1995compress], would settle most of them, but their sources are not available.

## In order of value {: #ranked }

1. **Which entries the compressor dropped.** The mini-DST keeps only some MCPART, PHKLUS
   and PHKMC1 entries. The kept particles include every ancestor of each kept particle,
   but the rule that chose them is unknown [@issue50]. Most calorimeter clusters without a
   truth link are background from the overlay rather than showers of dropped particles
   ([MC records](../format/mc-records.md#consequences)). The others are either overlay
   clusters that also took up simulated energy or showers of dropped particles.
2. **The PHKCHRG error model.** The $\chi^2$ formula reproduces the stored match
   probability for 62% of relations. The misses follow the track's extrapolation error,
   but the track's own helix covariance does not account for them
   ([PHKCHRG](../banks/reconstruction/phkchrg.md#probability)).
3. **The PHEVCL leftover words and drift-chamber bits 10 to 15.** Five words hold integers
   whose purpose is unknown, bits 10 to 14 mark abnormal random-trigger events, and bit 15
   is set per simulated record by an unknown condition
   ([PHEVCL](../banks/event/phevcl.md#open)).
4. **The PHVXOV hit errors.** The stored covariance is four times the squared cluster
   error, the error of a one-pixel cluster is capped below the measured residual, and the
   inclination of the track does not enter the error along a CCD. Where these factors come
   from is unknown ([PHVXOV](../banks/reconstruction/phvxov.md)).

## What the data cannot decide {: #undecidable }

Three kinds of question have no answer in any file, because the data look the same either
way:

- **Equal words.** The PHWMC header holds two equal words at +4 and +16, and an id at +8
  that always equals the one at +0. The PHVXOV header holds two copies of its hit count.
  Which copy the format reads, and whether the PHWMC word at +8 points to PHWIC or repeats
  the id, cannot be told ([PHWMC](../banks/truth/phwmc.md),
  [PHVXOV](../banks/reconstruction/phvxov.md)).
- **Which MCBEAM beam is the electron.** Reversing the beam direction and the helicity
  sign together gives the same events, so the fields are named beam 1 and beam 2
  ([MCBEAM](../banks/truth/mcbeam.md)).
- **What a zero word would hold.** A word that is zero in every record has no testable
  type or meaning ([words that are always zero](results.md#zero-words)).
