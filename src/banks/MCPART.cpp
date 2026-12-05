#include "jazelle/banks/MCPART.hpp"
#include "DataBuffer.hpp"

#include <cmath>
#include <cstdlib>
#include <limits>

namespace jazelle
{
    namespace
    {
        // --- Particle codes without a stored energy ---
        // To save space, the mini-DST stores no energy for photons, neutrinos,
        // electrons, muons, pions, kaons, protons and neutrons, and the reader
        // computes it from the momentum and the particle's mass. ptype follows
        // the numbering of JETSET 6.3 (T. Sjostrand and M. Bengtsson, Comput.
        // Phys. Commun. 43 (1987) 367), negative for antiparticles. In the
        // mc74_96r18 MC the energy is missing for exactly these codes.
        constexpr int64_t kPhoton           = 1;
        constexpr int64_t kElectron         = 7;
        constexpr int64_t kElectronNeutrino = 8;
        constexpr int64_t kMuon             = 9;
        constexpr int64_t kMuonNeutrino     = 10;
        constexpr int64_t kTauNeutrino      = 12;
        constexpr int64_t kChargedPion      = 17;
        constexpr int64_t kChargedKaon      = 18;
        constexpr int64_t kNeutralKaon      = 19;
        constexpr int64_t kNeutralPion      = 23;
        constexpr int64_t kShortKaon        = 37;
        constexpr int64_t kLongKaon         = 38;
        constexpr int64_t kProton           = 41;
        constexpr int64_t kNeutron          = 42;

        // --- Masses of the particles without a stored energy (GeV) ---
        // Summary Tables of the Review of Particle Properties, K. Hikasa et al.
        // (Particle Data Group), Phys. Rev. D 45 (1992) S1,
        // doi:10.1103/PhysRevD.45.S1, pages II.3 (e, mu), II.6 (pi), II.10 (K)
        // and II.25 (p, n). The SLD memo on the mini-DST format
        // (sldwww/compress.html) names this edition as their source.
        constexpr float kElectronMass    = 0.51099906e-3f;
        constexpr float kMuonMass        = 0.105658389f;
        constexpr float kChargedPionMass = 0.1395679f;
        constexpr float kNeutralPionMass = 0.1349743f;
        constexpr float kChargedKaonMass = 0.493646f;
        constexpr float kNeutralKaonMass = 0.497671f;
        constexpr float kProtonMass      = 0.93827231f;
        constexpr float kNeutronMass     = 0.93956563f;

        /// Returns +0.0f if x is -0.0f, otherwise x unchanged.
        /// IEEE-754: -0.0f and +0.0f compare equal but have different bit
        /// patterns; `x + 0.0f` is the canonical signed-zero-to-positive trick.
        inline float canonicalize_zero(float x) {
            return x + 0.0f;
        }

        /// Decode the 4-bit MCPART charge code: bits 0-2 index the magnitude,
        /// bit 3 set means negative.
        ///
        /// The magnitude order 0, 1/3, 2/3, 1, 2, 3, 4, 5 follows the
        /// compressed mini-DST memo (sldwww/compress.html, assumption 2).
        /// 1/3, 2/3, 1 and the sign are confirmed on mc74_96r18 MC: primary
        /// u/c quarks decode to +2/3, d/s/b to -1/3, and the truth charge of
        /// MCPART entries matched to PHCHRG tracks (PHCHRG::imc) equals the
        /// track charge in ~98.6% of 20k tracks.
        float chargeFromCode(uint32_t code)
        {
            static constexpr float kMagnitude[8] = {
                0.0f,
                1.0f / 3.0f,
                2.0f / 3.0f,
                1.0f,
                2.0f,
                3.0f,
                4.0f,
                5.0f
            };
            const uint32_t mag_idx  = code & 0x7u;
            const bool     negative = ((code >> 3) & 0x1u) != 0u;
            const float    m        = kMagnitude[mag_idx];
            // Use canonicalize_zero so charge code 0 (and code 8) never yield
            // a stray -0.0f when the sign bit is clear/set on a zero magnitude.
            return canonicalize_zero(negative ? -m : m);
        }

        /// Mass (GeV) of a particle whose energy the mini-DST does not store.
        /// NaN for any other ptype, so that an energy the reader cannot
        /// compute is never silently wrong.
        float missingEnergyMass(int32_t ptype)
        {
            // Widen before taking the absolute value: std::abs of the most
            // negative int32_t overflows, and ptype comes from the file.
            switch (std::abs(static_cast<int64_t>(ptype)))
            {
                case kPhoton:
                case kElectronNeutrino:
                case kMuonNeutrino:
                case kTauNeutrino:  return 0.0f;
                case kElectron:     return kElectronMass;
                case kMuon:         return kMuonMass;
                case kChargedPion:  return kChargedPionMass;
                case kNeutralPion:  return kNeutralPionMass;
                case kChargedKaon:  return kChargedKaonMass;
                case kNeutralKaon:
                case kShortKaon:
                case kLongKaon:     return kNeutralKaonMass;
                case kProton:       return kProtonMass;
                case kNeutron:      return kNeutronMass;
                default:            return std::numeric_limits<float>::quiet_NaN();
            }
        }
    } // anonymous namespace

    int32_t MCPART::read(const DataBuffer& buffer, int32_t offset, JazelleEvent&)
    {
        int32_t o = offset;

        // --- P(3) ---
        px = buffer.readFloat(o);  o += 4;
        py = buffer.readFloat(o);  o += 4;
        pz = buffer.readFloat(o);  o += 4;

        // --- ID-word ---
        const uint32_t idw = static_cast<uint32_t>(buffer.readInt(o));
        o += 4;

        m_id      = static_cast<int32_t>((idw      ) & 0x1fffu);
        parent_id = static_cast<int32_t>((idw >> 13) & 0x1fffu);
        const uint32_t charge_code = (idw >> 26) & 0xfu;
        const bool     e_omitted   = ((idw >> 30) & 0x1u) != 0u;

        charge = chargeFromCode(charge_code);

        // --- PTYPE ---
        ptype = buffer.readInt(o);  o += 4;

        // --- ORIGIN ---
        origin = buffer.readInt(o);  o += 4;

        // --- XT(3) ---
        xt_x = buffer.readFloat(o);  o += 4;
        xt_y = buffer.readFloat(o);  o += 4;
        xt_z = buffer.readFloat(o);  o += 4;

        // --- E: stored, or computed from the momentum and the mass ---
        if (!e_omitted) {
            e = buffer.readFloat(o);
            o += 4;
        } else {
            const float m = missingEnergyMass(ptype);
            e = std::sqrt(px*px + py*py + pz*pz + m * m);
        }

        parent = nullptr;
        return o - offset;
    }

} // namespace jazelle