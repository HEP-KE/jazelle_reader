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
     * fromBytes() decodes it from the kBytes that precede the record's
     * data block.
     */
    struct PHMTOC
    {
        /**
         * @brief Default constructor.
         */
        PHMTOC() = default;

        /// On-disk size of the TOC: a VAX float version followed by 17 int32 counts.
        static constexpr int32_t kBytes = 72;

        /**
         * @brief Decode a TOC from its kBytes on-disk bytes.
         * @param data Pointer to at least kBytes bytes, in file byte order.
         * @return The decoded TOC.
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