/**
 * @file PHVXOV.cpp
 * @brief Implementation of the PHVXOV and PHVXOVHIT read methods.
 */

#include "jazelle/banks/PHVXOV.hpp"
#include "jazelle/JazelleEvent.hpp"
#include "DataBuffer.hpp"

namespace jazelle
{
    int32_t PHVXOV::read(const DataBuffer& buffer, int32_t offset, JazelleEvent&)
    {
        // +0 holds the bank id, which the caller takes.
        n_hits    = buffer.readInt(offset + 4);
        phchrg_id = buffer.readInt(offset + 8);
        // +12 repeats n_hits.
        return 16;
    }

    int32_t PHVXOVHIT::read(const DataBuffer& buffer, int32_t offset, JazelleEvent& event)
    {
        ccd          = buffer.readShort(offset + 0);
        mcpart_id    = buffer.readShort(offset + 2);
        n_pixels     = buffer.readShort(offset + 4);
        pulse_height = buffer.readShort(offset + 6);
        x            = buffer.readFloat(offset + 8);
        y            = buffer.readFloat(offset + 12);
        z            = buffer.readFloat(offset + 16);
        u            = buffer.readFloat(offset + 20);
        v            = buffer.readFloat(offset + 24);
        w            = buffer.readFloat(offset + 28);
        var_xx       = buffer.readFloat(offset + 32);
        // +36 and +40, the xy and xz covariance, are always 0.
        buffer.skipZeros(offset + 36, 8, event.status);
        var_yy       = buffer.readFloat(offset + 44);
        // +48, the yz covariance, is always 0.
        buffer.skipZeros(offset + 48, 4, event.status);
        var_zz       = buffer.readFloat(offset + 52);
        sigma_u      = buffer.readFloat(offset + 56);
        sigma_v      = buffer.readFloat(offset + 60);
        // +64 is always 0.
        buffer.skipZeros(offset + 64, 4, event.status);
        u_true       = buffer.readFloat(offset + 68);
        v_true       = buffer.readFloat(offset + 72);
        w_true       = buffer.readFloat(offset + 76);
        return 80;
    }

} // namespace jazelle
