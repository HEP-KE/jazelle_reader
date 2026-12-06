/**
 * @file PHVXOV.hpp
 * @brief Definition of the PHVXOV bank (VXD3 hits of a track candidate) and its hits.
 */

#pragma once

#include "../Bank.hpp"
#include <cstdint>

namespace jazelle
{
    class DataBuffer;   // Forward-declaration
    class JazelleEvent; // Forward-declaration

    /**
     * @struct PHVXOV
     * @brief The vertex-detector (VXD3) hits assigned to one track candidate.
     *
     * Each bank is a 16-byte header [id, n_hits, link, n_hits] followed by
     * n_hits hits of 80 bytes, which the reader stores in the PHVXOVHIT
     * family. There is one bank per PHCHRG track with VXD hits, plus banks
     * for VXD-only candidates that are not attached to a stored track
     * (phchrg_id 0). A VXD-only candidate can share hits with another bank.
     * The second copy of n_hits at +12 is not read.
     */
    struct PHVXOV : public Bank
    {
        int32_t n_hits    = 0; ///< +4: number of hits; equals PHCHRG nhitv of the linked track
        int32_t phchrg_id = 0; ///< +8: PHCHRG id of the track, 0 for a VXD-only candidate

        /**
         * @brief Constructor.
         * @param id The bank's unique ID (its position in the record, 1..n).
         */
        explicit PHVXOV(int32_t id) : Bank(id) {}

        /**
         * @brief Reads the bank header from the DataBuffer.
         * @return The number of bytes read (16); the hits follow.
         */
        int32_t read(const DataBuffer& buffer, int32_t offset, JazelleEvent& event) override;
    };

    /**
     * @struct PHVXOVHIT
     * @brief One VXD3 CCD hit of a PHVXOV bank, 80 bytes.
     *
     * Hits of a bank are ordered from the inner layer out. Each ladder holds
     * two CCDs, ccd 2k - 1 on the -z half and ccd 2k on the +z half, which
     * meet within a few millimetres of z = 0. Global coordinates are in the
     * SLD frame. The local coordinates u, v, w are measured on the CCD: u
     * across it, increasing with azimuth (0 to 1.6 cm), v along it from the
     * end near z = 0 (0 to 8.0 cm), and w normal to it. The global
     * covariance is diagonal: var_xx and var_yy split the r-phi error
     * (2 sigma_u)^2 by azimuth, and var_zz is (2 sigma_v)^2. The true local
     * coordinates are filled only in MC, for hits made by a generated
     * particle. The always-zero words at +36, +40, +48 and +64 are not read.
     */
    struct PHVXOVHIT : public Bank
    {
        int32_t phvxov_id    = 0;    ///< id of the PHVXOV bank the hit belongs to
        int16_t ccd          = 0;    ///< +0:  CCD number: 1-24 layer 1, 25-56 layer 2, 57-96 layer 3; odd -z half, even +z half
        int32_t mcpart_id    = 0;    ///< +2:  MC: MCPART id of the particle that made the hit; -9999 for none and in data
        int16_t n_pixels     = 0;    ///< +4:  cluster size (pixels)
        int16_t pulse_height = 0;    ///< +6:  cluster pulse height (summed ADC counts)
        float   x            = 0.0f; ///< +8:  global x (cm)
        float   y            = 0.0f; ///< +12: global y (cm)
        float   z            = 0.0f; ///< +16: global z (cm)
        float   u            = 0.0f; ///< +20: local u across the CCD (cm)
        float   v            = 0.0f; ///< +24: local v along the CCD (cm)
        float   w            = 0.0f; ///< +28: local w normal to the CCD (cm)
        float   var_xx       = 0.0f; ///< +32: global covariance xx (cm^2)
        float   var_yy       = 0.0f; ///< +44: global covariance yy (cm^2)
        float   var_zz       = 0.0f; ///< +52: global covariance zz (cm^2)
        float   sigma_u      = 0.0f; ///< +56: cluster position error across the CCD (cm)
        float   sigma_v      = 0.0f; ///< +60: cluster position error along the CCD (cm)
        float   u_true       = 0.0f; ///< +68: MC: true local u (cm); 0 without a particle and in data
        float   v_true       = 0.0f; ///< +72: MC: true local v (cm); 0 without a particle and in data
        float   w_true       = 0.0f; ///< +76: MC: true local w (cm); 0 without a particle and in data

        /**
         * @brief Constructor.
         * @param id The hit's position in the record, 1..n over all PHVXOV banks.
         */
        explicit PHVXOVHIT(int32_t id) : Bank(id) {}

        /**
         * @brief Reads the hit from the DataBuffer.
         * @return The number of bytes read (80).
         */
        int32_t read(const DataBuffer& buffer, int32_t offset, JazelleEvent& event) override;
    };

} // namespace jazelle
