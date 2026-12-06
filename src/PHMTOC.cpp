/**
 * @file PHMTOC.cpp
 * @brief Implementation of the PHMTOC struct.
 */

#include "jazelle/PHMTOC.hpp"
#include "utils/BinaryIO.hpp"

namespace jazelle
{
    PHMTOC PHMTOC::fromBytes(const uint8_t* data)
    {
        // Field order of PHMTOC.java: the version, then the 17 counts.
        auto count = [data](int index) { return utils::readLeInt(data + 4 + 4 * index); };
        PHMTOC toc;
        toc.m_version  = utils::vaxToIeeeFloat(utils::readLeInt(data));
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
        toc.m_nPhVxOv  = count(16);
        return toc;
    }

} // namespace jazelle