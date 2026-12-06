/**
 * @file PHKCHRG.hpp
 * @brief Definition of the PHKCHRG (Relational table PHKLUS to PHCHRG) bank.
 */

#pragma once

#include "../Bank.hpp"
#include <cstdint>

namespace jazelle
{
    class DataBuffer;   // Forward-declaration
    class JazelleEvent; // Forward-declaration
    
    struct PHCHRG; // Target declarations
    struct PHKLUS;

    /**
     * @struct PHKCHRG
     * @brief One match of a PHCHRG track to a PHKLUS calorimeter cluster.
     *
     * A track has at most one match, while a cluster can match several
     * tracks. The pulls compare the cluster's first-layer sub-cluster
     * (PHKLUS cth2 and phi2) with the track extrapolated to the calorimeter,
     * in units of that sub-cluster's widths (wcth2 and whphi2).
     */
    struct PHKCHRG : public Bank
    {
        // --- Raw IDs ---
        int32_t phchrg_id;
        int32_t phklus_id;

        // --- Match ---
        float match_probability; ///< +4:  probability of the match, 0.01 to 1
        float polar_pull;        ///< +8:  (cth2 - cos theta of the track) / wcth2
        float azimuthal_pull;    ///< +12: (phi2 - phi of the track) / whphi2

        // --- Resolved Pointers ---
        PHCHRG* phchrg = nullptr;
        PHKLUS* phklus = nullptr;

        /**
         * @brief Constructor.
         * @param id The bank's unique ID.
         */
        explicit PHKCHRG(int32_t id) : Bank(id) {}

        /**
         * @brief Reads the bank's data from the DataBuffer.
         * @return The number of bytes read (16).
         * @see hep.sld.jazelle.family.PHKCHRG#read(DataBuffer, int)
         */
        int32_t read(const DataBuffer& buffer, int32_t offset, JazelleEvent& event) override;
    };
} // namespace jazelle