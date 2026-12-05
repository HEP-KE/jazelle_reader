---
title: MCPNT
summary: The relation table of simulated particles and reconstructed particles.
---

MCPNT relates simulated particles to reconstructed particles. Each relation carries a
reason word, whose bits name the subsystems through which the particle contributed, the
number of tracking hits and the energy it gave the calorimeter cluster.

The table is stored in two passes joined on the relation id
([relation tables](../../format/relations.md#relation-tables)): the first pass gives the
MCPART id with the contribution, the second the PHPOINT id of the reconstructed particle.
The calorimeter energies equal those of [PHKMC1](phkmc1.md).

![Byte map of MCPNT: the 16-byte pass-1 row and the 4-byte pass-2 row.](../../figures/bank-mcpnt.svg)

<!-- generated:bank MCPNT -->
| # | Offset | Type | Field | Python | Meaning | Basis |
|---|---|---|---|---|---|---|
| 1 | pass 1 +0 | uint32 | `header` | `id`, `mcpart_id` | MCPNT id (high 16 bits) plus MCPART id (pass 1) or PHPOINT id (pass 2); bits 0-15: MCPART id: MCPART bank id of the MC particle; bits 16-31: MCPNT id: MCPNT bank id of this entry | memo |
| 2 | pass 1 +4 | int32 | `reason` | `reason` | Bit word: why the two particles are related, by subsystem (see bits); bit 0: CDC hits of the MC particle contributed; bit 1: VTX: vertex-detector hits of the MC particle contributed; bit 2: EDCI: inner endcap drift chamber hits contributed; bit 3: EDCO: outer endcap drift chamber hits contributed; bit 4: WIC hits of the MC particle contributed; bit 8: KAL: the MC particle contributed energy to the calorimeter cluster; bit 24: VIRTUAL: the MC particle is identified with a virtual particle; bit 25: PARTIAL: one or more outgoing charged MC particles failed to be associated with the vertex | template |
| 3 | pass 1 +8 | int32 | `nhits` | `nhits` | Number of tracking-chamber hits the MC particle contributed | template |
| 4 | pass 1 +12 | VAX F float | `econtrib` | `econtrib` | Energy (GeV, raw PHKLUS scale) the MC particle contributed to the calorimeter cluster | template |
| 5 | pass 2 +0 | uint32 | `header` | `phpoint_id` | MCPNT id (high 16 bits) plus MCPART id (pass 1) or PHPOINT id (pass 2); bits 0-15: PHPOINT id: PHPOINT bank id of the reconstructed particle; bits 16-31: MCPNT id: MCPNT bank id, the key that joins pass 2 to pass 1 | memo |

Table: Fields of MCPNT.

Caveats:

- `header`: The memo describes the pass-2 pair of 16-bit ids; the pass-1 packing and the half order come from the reader. The decoding checks find the KAL-bit entries one to one with PHKMC1, which supports both ids.
- `nhits`: The reader treats -999 as no tracking hits. Calorimeter-only entries hold -999 or a positive count, whose meaning there is unchecked.

<!-- /generated:bank MCPNT -->
