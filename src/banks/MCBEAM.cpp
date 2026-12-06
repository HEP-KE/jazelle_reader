/**
 * @file MCBEAM.cpp
 * @brief Implementation of the MCBEAM bank read method.
 */

#include "jazelle/banks/MCBEAM.hpp"
#include "jazelle/JazelleEvent.hpp"
#include "DataBuffer.hpp"

namespace jazelle
{
    int32_t MCBEAM::read(const DataBuffer& buffer, int32_t offset, JazelleEvent& event)
    {
        // +0 to +7 hold the label 'XBEAM   '.
        ip_x     = buffer.readFloat(offset + 8);
        ip_y     = buffer.readFloat(offset + 12);
        ip_z     = buffer.readFloat(offset + 16);
        // +20 and +24, the transverse momentum of the e+e- system, are always 0.
        buffer.skipZeros(offset + 20, 8, event.status);
        pz_total = buffer.readFloat(offset + 28);
        e_total  = buffer.readFloat(offset + 32);
        ecm      = buffer.readFloat(offset + 36);
        // +40 and +44, the transverse momentum of beam 1, are always 0.
        buffer.skipZeros(offset + 40, 8, event.status);
        beam1_pz = buffer.readFloat(offset + 48);
        beam1_e  = buffer.readFloat(offset + 52);
        // +56 and +60, the transverse momentum of beam 2, are always 0.
        buffer.skipZeros(offset + 56, 8, event.status);
        beam2_pz = buffer.readFloat(offset + 64);
        beam2_e  = buffer.readFloat(offset + 68);
        helicity = buffer.readFloat(offset + 72);

        return 76;
    }

} // namespace jazelle
