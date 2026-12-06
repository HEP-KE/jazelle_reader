/**
 * @file PHEVCL.cpp
 * @brief Implementation of the PHEVCL bank read method.
 */

#include "jazelle/banks/PHEVCL.hpp"
#include "jazelle/JazelleEvent.hpp"
#include "DataBuffer.hpp"

namespace jazelle
{
    int32_t PHEVCL::read(const DataBuffer& buffer, int32_t offset, JazelleEvent& event)
    {
        // +0 to +31 are always 0.
        buffer.skipZeros(offset, 32, event.status);
        word_32  = buffer.readInt(offset + 32);
        word_36  = buffer.readInt(offset + 36);
        evtclass = static_cast<uint32_t>(buffer.readInt(offset + 40));
        // +44 to +55 are always 0.
        buffer.skipZeros(offset + 44, 12, event.status);
        vxdstat  = static_cast<uint16_t>(buffer.readShort(offset + 56));
        cdcstat  = static_cast<uint16_t>(buffer.readShort(offset + 58));
        // +60 is always 0.
        buffer.skipZeros(offset + 60, 2, event.status);
        crdstat  = static_cast<uint16_t>(buffer.readShort(offset + 62));
        // +64 is always 0.
        buffer.skipZeros(offset + 64, 2, event.status);
        word_66  = static_cast<uint16_t>(buffer.readShort(offset + 66));
        word_68  = static_cast<uint16_t>(buffer.readShort(offset + 68));
        word_70  = static_cast<uint16_t>(buffer.readShort(offset + 70));

        return 72;
    }

} // namespace jazelle
