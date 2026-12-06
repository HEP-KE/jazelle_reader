/**
 * @file RecordStatus.hpp
 * @brief How completely the reader read the data block of a record.
 */

#pragma once

#include <cstdint>

namespace jazelle
{
    /**
     * @struct RecordStatus
     * @brief How completely the reader read the data block of a record.
     *
     * unread_bytes counts the bytes between the end of the last block the
     * reader read and the size the record header declares. Some words are 0 in
     * every record of the released files, so the reader skips them;
     * nonzero_skipped_bytes counts the bytes of those words that are not 0 in
     * this record. A record is complete when both are 0.
     */
    struct RecordStatus
    {
        int32_t unread_bytes          = 0;  ///< bytes after the last block read
        int32_t nonzero_skipped_bytes = 0;  ///< skipped always-zero bytes that are not 0
        int32_t first_nonzero_offset  = -1; ///< data-block offset of the first such byte, -1 if none

        /// @brief Whether the reader read every byte and every skipped byte is 0.
        bool complete() const
        {
            return unread_bytes == 0 && nonzero_skipped_bytes == 0;
        }
    };

} // namespace jazelle
