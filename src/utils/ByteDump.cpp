/**
 * @file ByteDump.cpp
 * @brief Implementation of byte-buffer typed views and formatted dumps.
 */

#include "ByteDump.hpp"
#include "BinaryIO.hpp"

#include <iomanip>
#include <sstream>

namespace jazelle
{
namespace utils
{
    std::vector<int16_t> asInt16(const uint8_t* data, std::size_t n)
    {
        std::vector<int16_t> out(n);
        for (std::size_t i = 0; i < n; ++i) {
            out[i] = readLeShort(data + i * 2);
        }
        return out;
    }

    std::vector<int32_t> asInt32(const uint8_t* data, std::size_t n)
    {
        std::vector<int32_t> out(n);
        for (std::size_t i = 0; i < n; ++i) {
            out[i] = readLeInt(data + i * 4);
        }
        return out;
    }

    std::vector<float> asFloat(const uint8_t* data, std::size_t n)
    {
        std::vector<float> out(n);
        vaxToIeeeFloat(data, out.data(), n);
        return out;
    }

    std::string formatBytes(const uint8_t* data,
                            int32_t total_size,
                            int32_t start_offset,
                            int32_t end_offset)
    {
        if (end_offset < 0)            end_offset   = total_size;
        if (start_offset < 0)          start_offset = 0;
        if (start_offset > total_size) start_offset = total_size;
        if (end_offset   > total_size) end_offset   = total_size;

        std::ostringstream oss;
        oss << "\n========== BINARY DUMP ==========\n"
            << "Buffer Total Size: " << total_size  << " bytes\n"
            << "Start Offset:      " << start_offset << " bytes\n"
            << "End Offset:        " << end_offset   << " bytes\n";

        const int32_t remaining = end_offset - start_offset;
        if (remaining <= 0) {
            oss << "No bytes to dump (end_offset <= start_offset).\n"
                << "=================================\n\n";
            return oss.str();
        }

        const std::size_t n_words = static_cast<std::size_t>(remaining / 4);
        oss << "Dumping " << remaining << " bytes ("
            << n_words << " words)...\n";

        oss << std::left
            << std::setw(10) << "Offset"
            << std::setw(15) << "Hex (32-bit)"
            << std::setw(15) << "Int (32-bit)"
            << std::setw(12) << "Upper 16"
            << std::setw(12) << "Lower 16"
            << "Float" << '\n';
        oss << "------------------------------------------------------------------------\n";

        // Three typed decodings of the same region. The int helpers
        // are straight LE loops; asFloat runs the branchless batch
        // VAX->IEEE kernel. Doing all three upfront keeps the
        // formatting loop below pure presentation.
        const uint8_t* const base = data + start_offset;
        const auto ints   = asInt32(base, n_words);
        const auto shorts = asInt16(base, n_words * 2);
        const auto floats = asFloat(base, n_words);

        for (std::size_t i = 0; i < n_words; ++i)
        {
            const int32_t current_offset = start_offset + static_cast<int32_t>(i * 4);
            const int32_t raw_int   = ints[i];
            const int16_t lower_16  = shorts[2 * i];
            const int16_t upper_16  = shorts[2 * i + 1];
            const float   raw_float = floats[i];

            oss << "+" << std::left << std::setfill(' ') << std::setw(8)
                << current_offset;

            oss << "0x" << std::right << std::setfill('0') << std::setw(8)
                << std::hex << static_cast<uint32_t>(raw_int) << "        ";

            oss << std::left << std::setfill(' ') << std::dec
                << std::setw(15) << raw_int
                << std::setw(12) << upper_16
                << std::setw(12) << lower_16
                << raw_float << '\n';
        }
        oss << "=================================\n\n";
        return oss.str();
    }
}
} // namespace jazelle