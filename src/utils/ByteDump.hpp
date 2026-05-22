/**
 * @file ByteDump.cpp
 * @brief Implementation of byte-buffer typed views and formatted dumps.
 */

#pragma once
#include "BinaryIO.hpp"
#include <cstdint>
#include <cstddef>
#include <string>
#include <vector>

namespace jazelle { namespace utils {

    /// Decode @p n little-endian int16s starting at @p data.
    inline std::vector<int16_t> asInt16(const uint8_t* data, std::size_t n)
    {
        std::vector<int16_t> out(n);
        for (std::size_t i = 0; i < n; ++i)
            out[i] = readLeShort(data + i * 2);
        return out;
    }

    /// Decode @p n little-endian int32s starting at @p data.
    inline std::vector<int32_t> asInt32(const uint8_t* data, std::size_t n)
    {
        std::vector<int32_t> out(n);
        for (std::size_t i = 0; i < n; ++i)
            out[i] = readLeInt(data + i * 4);
        return out;
    }

    /// Decode @p n VAX F_FLOATs starting at @p data into IEEE single-precision.
    inline std::vector<float> asFloat(const uint8_t* data, std::size_t n)
    {
        std::vector<float> out(n);
        vaxToIeeeFloat(data, out.data(), n);
        return out;
    }

    std::string formatBytes(const uint8_t* data,
                            int32_t total_size,
                            int32_t start_offset = 0,
                            int32_t end_offset   = -1);

}} // namespace jazelle::utils