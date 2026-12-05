---
title: Numbers on disk
summary: Integers, names, VAX F floating-point numbers, VMS times and the families whose entries vary in size.
references:
  vaxmacro: "Digital Equipment Corporation, *VAX MACRO and Instruction Set Reference Manual*, OpenVMS V7.3, Sec. 8.3.6, *F_floating*."
  vmsconcepts: "Compaq Computer Corporation, *OpenVMS Programming Concepts Manual*, OpenVMS V7.3, Sec. 27.1, *System Time Format*."
  junk1995compress: "T. Junk, *The Compressed MiniDST*, SLD web documentation (December 1995), [web.archive.org copy](https://web.archive.org/web/20000417071834/http://www-sld.slac.stanford.edu:80/sldwww/compress.html)."
---

The files were written on VAX computers. Integers are little-endian, names are
space-padded ASCII, and floating-point fields use the VAX F_floating format, which the
reader converts to IEEE single precision.

## Integers and names

Integers are little-endian 16-bit and 32-bit words. Names, such as the record type and
the format in the [record header](records.md#record-header), are 8-character ASCII fields
padded with spaces. Bit words, such as the event-class word of PHEVCL, are 16-bit or 32-bit
integers whose bits carry separate flags; bit 0 is the least significant.

## VAX F floating-point numbers {: #vax-f }

A VAX F_floating number has a sign bit, an 8-bit exponent with an excess of 128 and a
normalised 24-bit fraction with a hidden leading bit [@vaxmacro]. Read as a little-endian
32-bit word, the sign is bit 15, the exponent bits 14 to 7 and the high part of the
fraction bits 6 to 0, with the low part of the fraction in bits 31 to 16. Swapping the two
16-bit halves gives the bit pattern of the IEEE single-precision number that is four times
the VAX value, which is how the reader converts it.

!!! example "Two VAX words"
    The value +1.0 is the little-endian word `0x00004080` and -1.0 is `0x0000C080`.
    Swapping halves gives `0x40800000`, the IEEE encoding of 4.0, and dividing by four
    returns 1.0.

A VAX word whose exponent field is 0 reads as zero when its sign bit is clear, whatever
its fraction bits, and is a reserved operand, on which VAX arithmetic faults, when the sign
bit is set [@vaxmacro]. The reader returns 0 for every word with an exponent field below 2.

## Times {: #vax-date }

A time is a VMS system time: a 64-bit count of 100 ns intervals since 17 November 1858
[@vmsconcepts], stored as a little-endian 64-bit integer. The
event time in [IEVENTH](records.md#ieventh) is one. The reader counts the seconds from
1970-01-01 00:00 on the same clock, 40,587 days or 3,506,716,800 s after the VMS epoch.

## Entries of variable size {: #variable-size }

Several families save space with entries whose size depends on their content:

- **MCPART** omits the energy of photons, neutrinos, electrons, muons, charged and neutral
  pions and kaons, protons and neutrons, flagged by a bit of the id word. A reader rebuilds
  it from the momentum and the particle mass [@junk1995compress].
- **PHCRID** stores a liquid-radiator and a gas-radiator block in a long or a short form,
  as two bits of its first word say [@junk1995compress].
- **PHPOINT** carries one 2-byte id per set bit of its mask, padded to four bytes
  [@junk1995compress].
- **PHWMC** follows a 20-byte header with a variable number of 8-byte pairs, and
  **PHVXOV** a 16-byte header with a variable number of 80-byte hits.

[The data block](event-record.md#stream-order) lists the size of one entry of every family.
