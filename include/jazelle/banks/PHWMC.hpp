#pragma once

#include "../Bank.hpp"
#include <cstdint>
#include <vector>

namespace jazelle
{
    class DataBuffer;
    class JazelleEvent;

    /**
     * @struct PHWMCPair
     * @brief One MC contribution to the hits of a muon-system cluster.
     */
    struct PHWMCPair {
        uint16_t contribution_code; ///< +0: 0 = hits the particle made itself, 1 = hits of the products of its interactions, 11 = hits with no MC particle
        uint16_t n_hits;            ///< +2: number of the cluster's hits from this contribution
        int32_t  mcpart_id;         ///< +4: MCPART id of the particle (MCPART may not hold it); 0 for code 11
    };

    /**
     * @struct PHWMC
     * @brief MC truth of a muon-system (WIC) cluster, MC only.
     *
     * There is one bank per PHWIC bank: a 20-byte header followed by n_pairs
     * pairs of 8 bytes, each attributing some of the cluster's hits to an MC
     * particle. Total bytes = 20 + 8 * n_pairs.
     */
    struct PHWMC : public Bank
    {
        int32_t word1;        ///< +4:  equals n_pairs
        int32_t phwic_id;     ///< +8:  id of the PHWIC bank whose hits the pairs attribute; equals the bank id
        int32_t total_hits;   ///< +12: total number of hits of the cluster, the sum of the pairs' n_hits
        int32_t n_pairs;      ///< +16: number of pairs

        std::vector<PHWMCPair> pairs;

        explicit PHWMC(int32_t id) : Bank(id) {}

        int32_t read(const DataBuffer& buffer, int32_t offset,
                     JazelleEvent& event) override;
    };
} // namespace jazelle