/**
 * @file PHKMC1.hpp
 * @brief Definition of the PHKMC1 bank (relation table PHKLUS to MCPART, MC only).
 */

#pragma once

#include "../Bank.hpp"
#include <cstdint>

namespace jazelle
{
    class DataBuffer;   // Forward-declaration
    class JazelleEvent; // Forward-declaration

    /**
     * @struct PHKMC1
     * @brief Links one generated particle (MCPART) to one calorimeter
     *        cluster (PHKLUS) it contributed energy to.
     *
     * Each PHKMC1 bank matches one MCPNT bank with the KAL reason bit: same
     * particle, same cluster, and an energy equal to its econtrib. The bank
     * is stored as two passes back to back:
     *   - Pass 1 (20 B per bank): [bank id << 16 | MCPART id], e, x, y, z
     *   - Pass 2 (4 B per bank):  [bank id << 16 | PHKLUS id]
     * Bank ids are not 1..n: ids of banks dropped together with their
     * particle are missing.
     */
    struct PHKMC1 : public Bank
    {
        int32_t mcpart_id = 0;  ///< MCPART bank id of the particle
        int32_t phklus_id = 0;  ///< PHKLUS bank id of the cluster (from pass 2)
        float   e = 0.0f;       ///< Energy (GeV, on the raw PHKLUS energy scale) the particle and its shower left in the cluster
        float   x = 0.0f;       ///< x (cm) where the particle entered the liquid-argon calorimeter, or where it stopped if it stopped before
        float   y = 0.0f;       ///< y (cm) of the same point
        float   z = 0.0f;       ///< z (cm) of the same point

        /**
         * @brief Constructor.
         * @param id The bank's unique ID.
         */
        explicit PHKMC1(int32_t id) : Bank(id) {}

        /**
         * @brief Reads one pass-1 entry from the DataBuffer.
         * @return The number of bytes read (20).
         */
        int32_t read(const DataBuffer& buffer, int32_t offset, JazelleEvent& event) override;
    };
} // namespace jazelle
