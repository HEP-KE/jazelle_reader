/**
 * @file ByteDump.hpp
 * @brief Typed views over raw byte buffers and a per-word formatted dump.
 *
 * The asXxx helpers decode a contiguous run of bytes into a typed
 * vector. Ints are loaded little-endian via the BinaryIO primitives;
 * floats are batch-decoded from VAX F_FLOAT to IEEE single-precision
 * via the branchless kernel in BinaryIO.hpp. formatBytes() ties them
 * together to produce the hex/int/upper16/lower16/float dump used by
 * JazelleFile::dumpBinaryText and dumpTocBytesText.
 */

#pragma once

#include <cstdint>
#include <cstddef>
#include <string>
#include <vector>

namespace jazelle
{
namespace utils
{
    /**
     * @brief Decode @p n little-endian int16 words starting at @p data.
     *
     * @param data Pointer to at least @p n * 2 bytes.
     * @param n    Number of int16 words to decode.
     * @return Vector of @p n decoded int16 values.
     */
    std::vector<int16_t> asInt16(const uint8_t* data, std::size_t n);

    /**
     * @brief Decode @p n little-endian int32 words starting at @p data.
     *
     * @param data Pointer to at least @p n * 4 bytes.
     * @param n    Number of int32 words to decode.
     * @return Vector of @p n decoded int32 values.
     */
    std::vector<int32_t> asInt32(const uint8_t* data, std::size_t n);

    /**
     * @brief Decode @p n VAX F_FLOAT words starting at @p data into
     * IEEE single-precision floats.
     *
     * Internally calls the batch vaxToIeeeFloat kernel in
     * BinaryIO.hpp, which is written branchlessly so the compiler
     * can auto-vectorize the conversion loop. Edge cases (true VAX
     * zero, vax_exp_field < 2 underflow / dirty zero) flush to 0.0f,
     * matching the scalar vaxToIeeeFloat behavior.
     *
     * @param data Pointer to at least @p n * 4 bytes.
     * @param n    Number of float words to decode.
     * @return Vector of @p n decoded IEEE floats.
     */
    std::vector<float> asFloat(const uint8_t* data, std::size_t n);

    /**
     * @brief Format a region of a raw byte buffer as a per-word
     * hex / int32 / upper16 / lower16 / float dump.
     *
     * Output layout matches the original JazelleFile::dumpBinaryText
     * formatting so existing tooling that parses the text is
     * unaffected. The float column shows the VAX→IEEE-decoded value.
     *
     * @param data         Pointer to the start of the buffer.
     * @param total_size   Total size of the buffer (used for the
     *                     "Buffer Total Size" header line and for
     *                     clamping @p start_offset / @p end_offset).
     * @param start_offset Byte offset within the buffer to start
     *                     dumping at (default 0). Clamped to
     *                     [0, total_size].
     * @param end_offset   Byte offset to stop at; -1 means
     *                     @p total_size. Clamped to
     *                     [start_offset, total_size].
     * @return Formatted dump string.
     */
    std::string formatBytes(const uint8_t* data,
                            int32_t total_size,
                            int32_t start_offset = 0,
                            int32_t end_offset   = -1);
}
} // namespace jazelle