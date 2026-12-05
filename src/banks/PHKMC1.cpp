/**
 * @file PHKMC1.cpp
 * @brief Implementation of the PHKMC1 bank read method.
 */

#include "jazelle/banks/PHKMC1.hpp"
#include "DataBuffer.hpp"

namespace jazelle
{
    int32_t PHKMC1::read(const DataBuffer& buffer, int32_t offset, JazelleEvent&)
    {
        int32_t o = offset;

        // [bank id << 16 | MCPART id]; the caller takes the bank id from it.
        const uint32_t ids = static_cast<uint32_t>(buffer.readInt(o));
        mcpart_id = static_cast<int32_t>(ids & 0xffffu);
        o += 4;

        e = buffer.readFloat(o);  o += 4;
        x = buffer.readFloat(o);  o += 4;
        y = buffer.readFloat(o);  o += 4;
        z = buffer.readFloat(o);  o += 4;

        return 20;
    }

} // namespace jazelle
