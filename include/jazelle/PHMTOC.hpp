/**
 * @file PHMTOC.hpp
 * @brief Defines the 'Table of Contents' (TOC) for a MINIDST record.
 *
 * This struct corresponds to PHMTOC.java and holds the counts of all
 * banks present in the main data blob.
 *
 * @see hep.sld.jazelle.mdst.PHMTOC
 */

#pragma once

#include <cstdint>

namespace jazelle
{
    /**
     * @struct PHMTOC
     * @brief Holds the bank counts for a MINIDST data record.
     *
     * fromBytes() decodes it from the bytes that precede the record's data
     * block. Version 4.0 holds 17 counts. The older version 3.0 holds the
     * first 16 and has no count for PHVXOV, which then reads as 0.
     */
    struct PHMTOC
    {
        /**
         * @brief Default constructor.
         */
        PHMTOC() = default;

        /// Size of the VAX float version that opens the TOC.
        static constexpr int32_t kVersionBytes = 4;
        /// On-disk size of a version 4.0 TOC: the version and 17 int32 counts.
        static constexpr int32_t kBytesV4 = 72;
        /// On-disk size of a version 3.0 TOC: the version and 16 int32 counts.
        static constexpr int32_t kBytesV3 = 68;

        /**
         * @brief On-disk size of a TOC, read from its version.
         * @param data Pointer to at least kVersionBytes bytes, in file byte order.
         * @return kBytesV4 for version 4.0, kBytesV3 for version 3.0.
         * @throws std::runtime_error For any other version.
         */
        static int32_t sizeFromVersion(const uint8_t* data);

        /**
         * @brief Decode a TOC from its on-disk bytes.
         * @param data Pointer to the sizeFromVersion() bytes of the TOC, in
         *             file byte order.
         * @return The decoded TOC.
         * @throws std::runtime_error For a version other than 3.0 and 4.0.
         */
        static PHMTOC fromBytes(const uint8_t* data);

        // Member variables are public for easy access, matching the
        // package-private access in the Java original.
        float   m_version;
        int32_t m_nMcPart;
        int32_t m_nPhPSum;
        int32_t m_nPhChrg;
        int32_t m_nPhKlus;
        int32_t m_nPhKTrk;
        int32_t m_nPhWic;
        int32_t m_nPhWMC;
        int32_t m_nPhCrid;
        int32_t m_nPhPoint;
        int32_t m_nMcPnt;
        int32_t m_nPhKMC1;
        int32_t m_nPhKChrg;
        int32_t m_nPhBm;
        int32_t m_nPhEvCl;
        int32_t m_nMcBeam;
        int32_t m_nPhKElId;
        int32_t m_nPhVxOv;
    };

} // namespace jazelle