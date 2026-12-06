/**
 * @file JazelleFile.hpp
 * @brief The main user-facing API for reading a Jazelle file.
 *
 * This class corresponds to JazelleFile.java. It handles file opening,
 * record-by-record reading, and parsing.
 *
 * This modified version adds support for building an event index
 * for efficient random access.
 *
 * @see hep.sld.jazelle.JazelleFile
 */

#pragma once

#include "JazelleEvent.hpp" // Includes all bank headers
#include "PHMTOC.hpp"
#include <string>
#include <memory>
#include <chrono>
#include <functional>
#include <unordered_map>
#include <vector>

namespace jazelle
{
    /**
     * @struct FamilyExtent
     * @brief Byte extent of one bank family in a MINIDST data buffer.
     */
    struct FamilyExtent
    {
        std::string name;   ///< Family name, e.g. "PHCHRG".
        int32_t start = 0;  ///< Offset of the family's first byte.
        int32_t end   = -1; ///< Offset one past its last byte; -1 if the walk failed inside it.
        int32_t count = 0;  ///< Number of banks the TOC declares for the family.
    };

    /**
     * @struct WalkReport
     * @brief Result of walking a MINIDST data buffer family by family.
     *
     * Families are listed in stream order. A complete walk that leaves
     * `end_offset < buffer_size` means the buffer holds bytes the reader does
     * not decode yet.
     */
    struct WalkReport
    {
        std::vector<FamilyExtent> families; ///< Families reached, in stream order.
        int32_t end_offset  = 0;            ///< Offset at which the walk stopped.
        int32_t buffer_size = 0;            ///< Size of the data buffer (`datsiz`).
        std::string error;                  ///< Empty if the walk completed.
    };

    /**
     * @struct RecordHeader
     * @brief Logical record header fields of the most recently loaded record.
     *
     * Field names follow the Jazelle logical record header.
     */
    struct RecordHeader
    {
        int32_t recno = 0, t1 = 0, t2 = 0, target = 0;
        std::string recordType;
        int32_t p1 = 0, p2 = 0;
        std::string format;
        std::string context;
        int32_t tocrec = 0, datrec = 0, tocsiz = 0, datsiz = 0;
        int32_t tocoff1 = 0, tocoff2 = 0, tocoff3 = 0, datoff = 0;
        std::string segname;
        std::string usrnam;
        int32_t usroff = 0;
        int32_t lrecflgs = 0;
    };

    /**
     * @class JazelleFile
     * @brief Main class for reading a Jazelle file.
     *
     * This class opens a .jazelle or .jazelle.gz file and provides
     * a nextRecord() method to iterate through the events.
     */
    class JazelleFile
    {
    public:
        /**
         * @brief Opens a Jazelle file for reading.
         *
         * @param filepath Path to the .jazelle file.
         * @throws std::runtime_error if the file cannot be opened or is
         * not a valid Jazelle file.
         * @see hep.sld.jazelle.JazelleFile#JazelleFile(File)
         */
        explicit JazelleFile(const std::string& filepath);

        /**
         * @brief Destructor.
         * Cleans up file handles and internal resources.
         */
        ~JazelleFile();

        // --- Core API ---

        /**
         * @brief Reads the next logical record from the file sequentially.
         *
         * @param event A JazelleEvent object to be populated.
         * @return true if a record was successfully read, false if
         * the end of the file is reached.
         * @throws std::runtime_error on a parsing or I/O error.
         * @see hep.sld.jazelle.JazelleFile#nextRecord()
         */
        bool nextRecord(JazelleEvent& event);

        /**
         * @brief Scans the entire file to build an event offset index.
         * This is called automatically by getTotalEvents() or readEvent()
         * on their first use.
         */
        void buildIndex();

        /**
         * @brief Gets the total number of events in the file.
         * @return The total event count.
         */
        int32_t getTotalEvents();

        /**
         * @brief Reads a specific event by its index.
         *
         * @param index The 0-based event index to read.
         * @param event A JazelleEvent object to be populated.
         * @return true if the event was read, false if index is out of bounds.
         */
        bool readEvent(int32_t index, JazelleEvent& event);

        /**
         * @brief Load the next record's data buffer without parsing the
         *        MINIDST payload.
         *
         * Advances the stream to the next logical record, reads the logical
         * record header, IEVENTH, PHMTOC, and the raw data block, but stops
         * before decoding the data block into typed banks. Useful when
         * MINIDST parsing fails on a particular event and you still want to
         * inspect the raw bytes.
         *
         * After this call, the data buffer accessible via dumpBinary() /
         * formatBinary() corresponds to this record, and getBankFamilyOffset(s)()
         * can be used to locate bank families within it. The PHMTOC byte region
         * is also reachable via dumpTocBytes() / formatTocBytes().
         *
         * The stream is left in the same position it would be in after a
         * successful nextRecord(), so subsequent sequential reads are not
         * affected.
         *
         * @return true on success, false on EOF.
         */
        bool loadEventBuffer();

        /**
         * @brief Same as loadEventBuffer(), but for the event at a specific
         *        index (uses the event index, building it if needed).
         *
         * @param index 0-based event index.
         * @return true on success, false if index is out of range.
         */
        bool loadEventBuffer(int32_t index);

        // --- File Metadata Accessors ---

        /**
         * @brief Gets the file name from the Jazelle header.
         * @return The internal file name string.
         * @see hep.sld.jazelle.JazelleInputStream#getName()
         */
        std::string getFileName() const;

        /**
         * @brief Gets the creation timestamp from the Jazelle header.
         * @return The file creation time.
         * @see hep.sld.jazelle.JazelleInputStream#getCreated()
         */
        std::chrono::system_clock::time_point getCreationDate() const;

        /**
         * @brief Gets the modification timestamp from the Jazelle header.
         * @return The file modification time.
         * @see hep.sld.jazelle.JazelleInputStream#getModified()
         */
        std::chrono::system_clock::time_point getModifiedDate() const;

        /**
         * @brief Gets the record type of the *last read* record.
         * @return The record type string (e.g., "DATA", "EOF").
         * @see hep.sld.jazelle.JazelleFile#getRecType()
         */
        std::string getLastRecordType() const;

        /**
         * @brief Gets the format of the *last read* record.
         * @return The format string (e.g., "MINIDST").
         */
        std::string getLastFormat() const;

        /**
         * @brief Rewinds the file pointer to the first event.
         */
        void rewind();

        /**
         * @brief Parallel event reader with callback
         *
         * Reads the events start_idx, start_idx + step, start_idx + 2 * step,
         * and so on. The reader threads use their own file handles and
         * buffers, so the file's own stream and current event buffer are not
         * changed.
         *
         * @param start_idx Index of the first event
         * @param count Number of events to read, fewer if the file ends first
         * @param callback Function called for each event read, with its index,
         *        on one consumer thread, in no particular order. An event that
         *        cannot be read is skipped without a call.
         * @param num_threads Number of reader threads (0 = auto)
         * @param step Difference between consecutive indices, negative to read
         *        towards the start of the file
         * @throws std::out_of_range If start_idx or count is negative
         * @throws std::invalid_argument If step is zero
         */
        void readEventsParallel(
            int32_t start_idx,
            int32_t count,
            std::function<void(int32_t idx, JazelleEvent&)> callback,
            size_t num_threads = 0,
            int32_t step = 1
        );

        /**
         * @brief Read multiple events into a vector (parallel)
         *
         * Reads the same events as readEventsParallel().
         *
         * @return The events start_idx, start_idx + step, ... in that order,
         *         count of them or fewer if the file ends first
         * @throws std::out_of_range If start_idx or count is negative
         * @throws std::invalid_argument If step is zero
         * @throws std::runtime_error If an event cannot be read
         */
        std::vector<JazelleEvent> readEventsBatch(
            int32_t start_idx,
            int32_t count,
            size_t num_threads = 0,
            int32_t step = 1
        );

        /**
         * @brief Context for event parsing (used internally and by parallel readers)
         */
        struct ParseContext {
            JazelleStream* stream;
            DataBuffer* dataBufferView;
            std::vector<uint8_t>* rawDataBuffer;
            bool strict;  ///< throw if a record is not read completely

            ParseContext(JazelleStream* s, DataBuffer* db, std::vector<uint8_t>* rb,
                         bool strict_mode = false)
                : stream(s), dataBufferView(db), rawDataBuffer(rb), strict(strict_mode) {}
        };

        /**
         * @brief Core parsing logic shared by sequential and parallel reads
         * @param ctx Parsing context with stream and buffers
         * @param event Event object to populate
         * @return true if successfully parsed, false on EOF or error
         */
        static bool parseEvent(ParseContext& ctx, JazelleEvent& event);

        /**
         * @brief Parse MINIDST data buffer into event.
         * @param toc Table of contents (bank counts).
         * @param event Event to populate.
         * @param buffer Data buffer to read from.
         * @param extents If non-null, receives every family's extent in
         *        stream order. If the walk throws, the last entry is the
         *        family it failed in, with `end == -1`.
         */
        static void parseMiniDst(const PHMTOC& toc, JazelleEvent& event,
                                 const DataBuffer& buffer,
                                 std::vector<FamilyExtent>* extents = nullptr);

        // --- Data buffer access ---

        /**
         * @brief Returns the raw binary data of the current event's data buffer.
         *
         * The buffer corresponds to the data portion of the most recently read
         * event (via nextRecord() or readEvent()). If no event has been read
         * yet, the returned vector is empty.
         *
         * @param start_offset Byte offset to start from (default: 0).
         * @param end_offset   Byte offset to stop at. If negative, defaults to
         *                     the end of the buffer.
         * @return Vector of raw bytes in the range [start_offset, end_offset).
         */
        std::vector<uint8_t> dumpBinary(int32_t start_offset = 0,
                                        int32_t end_offset = -1) const;

        /**
         * @brief Returns a formatted text representation of the current event's
         *        data buffer (offset, hex, int32, upper/lower 16-bit halves,
         *        float).
         *
         * Useful for inspecting unparsed binary content while reverse
         * engineering bank layouts or debugging parse failures. Use
         * `std::cout << file.formatBinary(...)` to print to stdout.
         *
         * @param start_offset Byte offset to start from (default: 0).
         * @param end_offset   Byte offset to stop at. If negative, defaults to
         *                     the end of the buffer.
         * @return Formatted dump string.
         */
        std::string formatBinary(int32_t start_offset = 0,
                                 int32_t end_offset = -1) const;

        /**
         * @brief Compute the starting byte offset of every bank family in
         *        the currently loaded data buffer.
         *
         * Requires that a buffer has been loaded via nextRecord(),
         * readEvent(), or loadEventBuffer(). Returns a map of family name
         * (e.g. "MCHEAD", "PHCHRG", "PHBM") to its starting byte offset,
         * the family starts of getWalkReport().
         *
         * If the buffer is malformed and walking fails partway, any
         * families reached before the failure are still returned (missing
         * keys indicate the walk could not reach them).
         *
         * @return Map of family name -> byte offset.
         * @throws std::runtime_error if no MINIDST buffer is currently
         *         loaded.
         */
        std::unordered_map<std::string, int32_t> getBankFamilyOffsets() const;

        /**
         * @brief Get the starting byte offset of a specific bank family.
         *
         * @param familyName Family name, e.g. "PHCHRG", "MCPART".
         * @return Starting byte offset within the data buffer.
         * @throws std::runtime_error if no buffer is loaded, if the family
         *         name is not a known family, or if walking could not reach
         *         it due to a malformed buffer.
         */
        int32_t getBankFamilyOffset(const std::string& familyName) const;

        /**
         * @brief Walk the currently loaded data buffer and report each
         *        family's extent in stream order.
         *
         * Unlike getBankFamilyOffsets(), the result is ordered, carries each
         * family's end offset and TOC count, and keeps the error message if
         * the walk fails. Comparing `end_offset` with `buffer_size` shows how
         * many trailing bytes the reader does not decode.
         *
         * @return The walk report.
         * @throws std::runtime_error if no MINIDST buffer is currently loaded.
         */
        WalkReport getWalkReport() const;

        /**
         * @brief Logical record header of the most recently loaded record.
         *
         * @return The header fields as read from the file.
         * @throws std::runtime_error if no record has been loaded yet.
         */
        RecordHeader getRecordHeader() const;

        /**
         * @brief Sets strict reading.
         *
         * In strict mode reading a record throws std::runtime_error when the
         * record is not read completely (see RecordStatus), in sequential and
         * parallel reads alike. By default the reader only records the status
         * in JazelleEvent::status.
         */
        void setStrict(bool strict);

        /// @brief Whether reading is strict (see setStrict()).
        bool isStrict() const;

        // --- MINIDST TOC accessors ---

        /**
         * @brief Check whether a valid MINIDST TOC is currently cached.
         *
         * Returns true after a successful nextRecord(), readEvent(), or
         * loadEventBuffer() on a MINIDST record. Returns false before any
         * load, or when the most recent record was not MINIDST.
         */
        bool hasToc() const;

        /**
         * @brief Get the PHMTOC (Table of Contents) of the most recently
         *        loaded MINIDST record.
         *
         * @return The cached PHMTOC (by value).
         * @throws std::runtime_error if no MINIDST buffer is currently
         *         loaded (use hasToc() to test first).
         */
        PHMTOC getToc() const;

        /**
         * @brief Return the raw bytes of the PHMTOC region for the most
         *        recently loaded event.
         *
         * Performs a temporary seek to the TOC's absolute file offset
         * (captured during parse) and reads `tocsiz` bytes — i.e. the
         * size the record header itself declares for the TOC. The
         * stream position is restored before returning, so subsequent
         * sequential reads are not affected.
         *
         * Intended for cross-checking that PHMTOC's field-by-field
         * parsing accounts for every byte the file claims the TOC
         * contains. If the returned vector is longer than the bytes
         * PHMTOC's struct consumes, the trailing bytes are unparsed
         * TOC content — i.e. missing fields.
         *
         * @return Vector of `tocsiz` raw bytes; empty if no MINIDST
         *         event has been loaded or if the declared size is zero.
         */
        std::vector<uint8_t> dumpTocBytes() const;

        /**
         * @brief Return a formatted text representation of the PHMTOC
         *        byte region for the most recently loaded event.
         *
         * Uses the same per-word formatting (offset, hex, int32,
         * upper/lower 16-bit halves, float) as formatBinary(). Use
         * `std::cout << file.formatTocBytes()` to print.
         *
         * @return Formatted dump string.
         */
        std::string formatTocBytes() const;

        /**
         * @brief The TOC size declared in the record header (`tocsiz`).
         *
         * This is the on-disk byte count for the TOC region as the file
         * itself declares it. Compare it against the byte count implied
         * by PHMTOC's parsed field layout to detect missing fields.
         *
         * @return TOC size in bytes; 0 if no MINIDST event is loaded.
         */
        int32_t getDeclaredTocSize() const;

    private:
        /**
         * @struct Impl
         * @brief Private implementation (PIMPL) idiom.
         */
        struct Impl;
        std::unique_ptr<Impl> m_impl;

    };

} // namespace jazelle