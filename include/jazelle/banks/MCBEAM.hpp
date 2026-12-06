/**
 * @file MCBEAM.hpp
 * @brief Definition of the MCBEAM bank (generated beams, MC only).
 */

#pragma once

#include "../Bank.hpp"
#include <cstdint>

namespace jazelle
{
    class DataBuffer;   // Forward-declaration
    class JazelleEvent; // Forward-declaration

    /**
     * @struct MCBEAM
     * @brief Generated beams of an MC event, one 76-byte bank per MC record.
     *
     * The bank holds the generated interaction point, the energy, z momentum
     * and invariant mass of the e+e- system, the two beams and the electron
     * helicity. Beam 1 moves along +z in the detector frame and beam 2 along
     * -z. The momenta in MCBEAM have the opposite z sign to the detector
     * frame: beam1_pz = -beam1_e, beam2_pz = +beam2_e, and the generated final
     * state carries a total z momentum of -pz_total.
     *
     * helicity is -1 for a left-handed and +1 for a right-handed electron
     * beam, in the sign convention of PHBM pol, which equals it in MC. In
     * this convention beam 2 is the electron beam.
     *
     * The label 'XBEAM   ' at +0 and the transverse momenta (+20, +24, +40,
     * +44, +56, +60), which are always 0, are not read.
     */
    struct MCBEAM : public Bank
    {
        float ip_x     = 0.0f; ///< +8:  generated interaction point x (cm), equal to MCHEAD ipx
        float ip_y     = 0.0f; ///< +12: generated interaction point y (cm), equal to MCHEAD ipy
        float ip_z     = 0.0f; ///< +16: generated interaction point z (cm), equal to MCHEAD ipz
        float pz_total = 0.0f; ///< +28: z momentum of the e+e- system (GeV), beam1_pz + beam2_pz
        float e_total  = 0.0f; ///< +32: energy of the e+e- system (GeV), beam1_e + beam2_e
        float ecm      = 0.0f; ///< +36: generated centre-of-mass energy sqrt(s) (GeV)
        float beam1_pz = 0.0f; ///< +48: beam 1 z momentum (GeV), -beam1_e
        float beam1_e  = 0.0f; ///< +52: beam 1 energy (GeV)
        float beam2_pz = 0.0f; ///< +64: beam 2 z momentum (GeV), +beam2_e
        float beam2_e  = 0.0f; ///< +68: beam 2 energy (GeV)
        float helicity = 0.0f; ///< +72: electron helicity, -1 (left-handed) or +1 (right-handed)

        /**
         * @brief Constructor.
         * @param id The bank's unique ID.
         */
        explicit MCBEAM(int32_t id) : Bank(id) {}

        /**
         * @brief Reads the bank's data from the DataBuffer.
         * @return The number of bytes read (76).
         */
        int32_t read(const DataBuffer& buffer, int32_t offset, JazelleEvent& event) override;
    };

} // namespace jazelle
