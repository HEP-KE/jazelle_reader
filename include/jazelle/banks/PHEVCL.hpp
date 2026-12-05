/**
 * @file PHEVCL.hpp
 * @brief Definition of the PHEVCL (event class and detector status) bank.
 */

#pragma once

#include "../Bank.hpp"
#include <cstdint>

namespace jazelle
{
    class DataBuffer;   // Forward-declaration
    class JazelleEvent; // Forward-declaration

    /**
     * @struct PHEVCL
     * @brief Event class and detector status, one 72-byte bank per record.
     *
     * evtclass holds the results of the PASS1 and PASS2 event filters
     * (EvtClass). The QQ, MUMU and TAUTAU bits are never set.
     *
     * Each MC record carries the raw data of a 1996 random-trigger event. In
     * MC, evtclass bit 18 (random trigger) and the status words describe that
     * event, not the simulated decay, except cdcstat bit 15 (VETO), which is
     * set per simulated record. In data, vxdstat and cdcstat are 0.
     *
     * word_32, word_36, word_66, word_68 and word_70 are returned as stored.
     */
    struct PHEVCL : public Bank
    {
        // --- Bitmask Definitions ---

        struct EvtClass {
            static constexpr uint32_t BACK     = (1 << 0);  // Background (unspecified)
            static constexpr uint32_t BEAMGAS  = (1 << 1);  // Beam gas interaction
            static constexpr uint32_t COSMIC   = (1 << 2);  // Cosmic
            static constexpr uint32_t GAMGAM   = (1 << 4);  // n-Gamma candidate
            static constexpr uint32_t NUNUGAM  = (1 << 5);  // Nu-Nu-Gamma candidate
            static constexpr uint32_t ECTAUS   = (1 << 6);  // Endcap tau filter - PASS1
            static constexpr uint32_t EE       = (1 << 8);  // e+e- candidate
            static constexpr uint32_t MUMU     = (1 << 9);  // mu+mu- candidate
            static constexpr uint32_t TAUTAU   = (1 << 10); // Tau+Tau- candidate
            static constexpr uint32_t EEGG     = (1 << 12); // e+e- gamma gamma candidate
            static constexpr uint32_t TAKAL2   = (1 << 14); // Alr tracking filter - PASS2
            static constexpr uint32_t TRKHAD2  = (1 << 15); // Passed tracking hadron filter - PASS2
            static constexpr uint32_t QQ       = (1 << 16); // qqbar (unspecified quarks)
            static constexpr uint32_t LUMBHA   = (1 << 17); // Luminosity bhabha
            static constexpr uint32_t RNDMTRG  = (1 << 18); // Random trigger
            static constexpr uint32_t LASER    = (1 << 19); // CDC laser record
            static constexpr uint32_t QOMPTON  = (1 << 20); // Compton-only data
            static constexpr uint32_t TRK      = (1 << 21); // Track trigger
            static constexpr uint32_t KZ0F     = (1 << 22); // KAL Z filter - PASS1
            static constexpr uint32_t EIT      = (1 << 23); // LAC energy trigger - PASS1
            static constexpr uint32_t MUPAIR   = (1 << 24); // Passed mu-pair filter - PASS1
            static constexpr uint32_t TAUPAIR  = (1 << 25); // Passed tau-pair filter - PASS1
            static constexpr uint32_t KZ0F2    = (1 << 26); // KAL Z filter - PASS2
            static constexpr uint32_t EIT2     = (1 << 27); // LAC energy trigger - PASS2
            static constexpr uint32_t MUPAIR2  = (1 << 28); // Passed mu-pair filter - PASS2
            static constexpr uint32_t TAUPAIR2 = (1 << 29); // Passed tau-pair filter - PASS2
            static constexpr uint32_t TRGVETO  = (1 << 30); // Trigger veto bit
            static constexpr uint32_t NOINFO   = (1 << 31); // No info stored yet
        };

        struct CdcStat {
            static constexpr uint16_t CDCHV0   = (1 << 0);  // High voltage for SL #0 is off
            static constexpr uint16_t CDCHV1   = (1 << 1);  // High voltage for SL #1 is off
            static constexpr uint16_t CDCHV2   = (1 << 2);  // High voltage for SL #2 is off
            static constexpr uint16_t CDCHV3   = (1 << 3);  // High voltage for SL #3 is off
            static constexpr uint16_t CDCHV4   = (1 << 4);  // High voltage for SL #4 is off
            static constexpr uint16_t CDCHV5   = (1 << 5);  // High voltage for SL #5 is off
            static constexpr uint16_t CDCHV6   = (1 << 6);  // High voltage for SL #6 is off
            static constexpr uint16_t CDCHV7   = (1 << 7);  // High voltage for SL #7 is off
            static constexpr uint16_t CDCHV8   = (1 << 8);  // High voltage for SL #8 is off
            static constexpr uint16_t CDCHV9   = (1 << 9);  // High voltage for SL #9 is off
            static constexpr uint16_t VETO     = (1 << 15); // CDC would not have been read out
        };

        struct CrdStat {
            static constexpr uint16_t BRLOFF   = (1 << 0);  // Barrel HV is low
            static constexpr uint16_t NOVCALB  = (1 << 1);  // No barrel velocity calibration
            static constexpr uint16_t XVCALB   = (1 << 2);  // Poor barrel velocity calibration
            static constexpr uint16_t ECSOFF   = (1 << 4);  // South EC HV is low
            static constexpr uint16_t NOVCALES = (1 << 5);  // No EC S velocity calibration
            static constexpr uint16_t XVCALES  = (1 << 6);  // Poor EC S velocity calibration
            static constexpr uint16_t ECNOFF   = (1 << 8);  // North EC HV is low
            static constexpr uint16_t NOVCALEN = (1 << 9);  // No EC N velocity calibration
            static constexpr uint16_t XVCALEN  = (1 << 10); // Poor EC N velocity calibration
            static constexpr uint16_t MANGLED  = (1 << 12); // CRIDWSM data mangled or truncated
            static constexpr uint16_t LOCRvsDC = (1 << 13); // CRID/DC data size suspiciously low
            static constexpr uint16_t NOCINFO  = (1 << 15); // No information available
        };

        // --- Member Variables ---
        int32_t  word_32  = 0; ///< +32: raw word
        int32_t  word_36  = 0; ///< +36: raw word
        uint32_t evtclass = 0; ///< +40: event-class bits (EvtClass)
        uint16_t vxdstat  = 0; ///< +56: vertex-detector status code, not a bit mask; 0 in data
        uint16_t cdcstat  = 0; ///< +58: drift-chamber status bits (CdcStat); 0 in data
        uint16_t crdstat  = 0; ///< +62: CRID status bits (CrdStat)
        uint16_t word_66  = 0; ///< +66: raw word; 0 in MC
        uint16_t word_68  = 0; ///< +68: raw word; 0 in MC
        uint16_t word_70  = 0; ///< +70: raw word

        /**
         * @brief Constructor.
         * @param id The bank's unique ID.
         */
        explicit PHEVCL(int32_t id) : Bank(id) {}

        /**
         * @brief Reads the bank's data from the DataBuffer.
         * @return The number of bytes read (72).
         */
        int32_t read(const DataBuffer& buffer, int32_t offset, JazelleEvent& event) override;
    };

} // namespace jazelle