/**
 * @file PHWMC.cpp
 * @brief Implementation of the PHWMC and PHWMCPAIR read methods.
 */

#include "jazelle/banks/PHWMC.hpp"
#include "DataBuffer.hpp"

namespace jazelle
{
    int32_t PHWMC::read(const DataBuffer& buffer, int32_t offset, JazelleEvent&)
    {
        // +0 holds the bank id, which the caller takes.
        word1      = buffer.readInt(offset + 4);
        phwic_id   = buffer.readInt(offset + 8);
        total_hits = buffer.readInt(offset + 12);
        n_pairs    = buffer.readInt(offset + 16);
        return 20;
    }

    int32_t PHWMCPAIR::read(const DataBuffer& buffer, int32_t offset, JazelleEvent&)
    {
        contribution_code = static_cast<uint16_t>(buffer.readShort(offset + 0));
        n_hits            = static_cast<uint16_t>(buffer.readShort(offset + 2));
        mcpart_id         = buffer.readInt(offset + 4);
        return kBytes;
    }

} // namespace jazelle
