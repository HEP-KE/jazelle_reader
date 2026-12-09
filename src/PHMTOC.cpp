/**
 * @file PHMTOC.cpp
 * @brief Implementation of the PHMTOC struct.
 */

#include "jazelle/PHMTOC.hpp"
#include "utils/BinaryIO.hpp"

#include <sstream>
#include <stdexcept>

namespace jazelle
{
    namespace
    {
        // The versions are written as exact VAX floats, so they compare
        // exactly.
        constexpr float version_3 = 3.0f;
        constexpr float version_4 = 4.0f;

        float readVersion(const uint8_t* data)
        {
            return utils::vaxToIeeeFloat(utils::readLeInt(data));
        }
    }

    int32_t PHMTOC::sizeFromVersion(const uint8_t* data)
    {
        const float version = readVersion(data);
        if (version == version_4) return kBytesV4;
        if (version == version_3) return kBytesV3;

        std::ostringstream message;
        message << "Unsupported PHMTOC version " << version
                << "; versions 3.0 and 4.0 are read.";
        throw std::runtime_error(message.str());
    }

    PHMTOC PHMTOC::fromBytes(const uint8_t* data)
    {
        // Field order of PHMTOC.java: the version, then the 17 counts.
        // Version 3.0 stops before the last count, PHVXOV.
        const bool hasPhVxOv = sizeFromVersion(data) == kBytesV4;
        auto count = [data](int index) {
            return utils::readLeInt(data + kVersionBytes + 4 * index);
        };
        PHMTOC toc;
        toc.m_version  = readVersion(data);
        toc.m_nMcPart  = count(0);
        toc.m_nPhPSum  = count(1);
        toc.m_nPhChrg  = count(2);
        toc.m_nPhKlus  = count(3);
        toc.m_nPhKTrk  = count(4);
        toc.m_nPhWic   = count(5);
        toc.m_nPhWMC   = count(6);
        toc.m_nPhCrid  = count(7);
        toc.m_nPhPoint = count(8);
        toc.m_nMcPnt   = count(9);
        toc.m_nPhKMC1  = count(10);
        toc.m_nPhKChrg = count(11);
        toc.m_nPhBm    = count(12);
        toc.m_nPhEvCl  = count(13);
        toc.m_nMcBeam  = count(14);
        toc.m_nPhKElId = count(15);
        toc.m_nPhVxOv  = hasPhVxOv ? count(16) : 0;
        return toc;
    }

} // namespace jazelle