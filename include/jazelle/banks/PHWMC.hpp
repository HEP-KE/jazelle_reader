/**
 * @file PHWMC.hpp
 * @brief Definition of the PHWMC bank (MC truth of a muon-system cluster) and its pairs.
 */

#pragma once

#include "../Bank.hpp"
#include <cstdint>

namespace jazelle
{
    class DataBuffer;   // Forward-declaration
    class JazelleEvent; // Forward-declaration

    /**
     * @struct PHWMC
     * @brief MC truth of a muon-system (WIC) cluster, MC only.
     *
     * There is one bank per PHWIC bank: a 20-byte header followed by word1
     * pair slots of 8 bytes. The first n_pairs slots hold pairs, which the
     * reader stores in the PHWMCPAIR family, and the others are 0. Each pair
     * attributes some of the cluster's hits to an MC particle.
     */
    struct PHWMC : public Bank
    {
        int32_t word1      = 0; ///< +4:  number of pair slots stored
        int32_t phwic_id   = 0; ///< +8:  id of the PHWIC bank whose hits the pairs attribute; equals the bank id
        int32_t total_hits = 0; ///< +12: total number of hits of the cluster, the sum of the pairs' n_hits
        int32_t n_pairs    = 0; ///< +16: number of pairs, in the first slots

        /**
         * @brief Constructor.
         * @param id The bank's unique ID.
         */
        explicit PHWMC(int32_t id) : Bank(id) {}

        /**
         * @brief Reads the bank header from the DataBuffer.
         * @return The number of bytes read (20); the pairs follow.
         */
        int32_t read(const DataBuffer& buffer, int32_t offset, JazelleEvent& event) override;
    };

    /**
     * @struct PHWMCPAIR
     * @brief One MC contribution to the hits of a PHWMC cluster, 8 bytes.
     */
    struct PHWMCPAIR : public Bank
    {
        /// Size of a pair slot.
        static constexpr int32_t kBytes = 8;

        int32_t  phwmc_id          = 0; ///< id of the PHWMC bank the pair belongs to
        uint16_t contribution_code = 0; ///< +0: 0 = hits the particle made itself, 1 = hits of the products of its interactions, 11 = hits with no MC particle
        uint16_t n_hits            = 0; ///< +2: number of the cluster's hits from this contribution
        int32_t  mcpart_id         = 0; ///< +4: MCPART id of the particle (MCPART may not hold it); 0 for code 11

        /**
         * @brief Constructor.
         * @param id The pair's position in the record, 1..n over all PHWMC banks.
         */
        explicit PHWMCPAIR(int32_t id) : Bank(id) {}

        /**
         * @brief Reads the pair from the DataBuffer.
         * @return The number of bytes read (8).
         */
        int32_t read(const DataBuffer& buffer, int32_t offset, JazelleEvent& event) override;
    };

} // namespace jazelle
