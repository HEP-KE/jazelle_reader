/**
 * @file JazelleFile.cpp
 * @brief Implementation of the JazelleFile class.
 */

#include "jazelle/JazelleFile.hpp"
#include "utils/LockFreeQueue.hpp"
#include "utils/ObjectPool.hpp"
#include "utils/ByteDump.hpp"
#include "JazelleStream.hpp"
#include "DataBuffer.hpp"
#include <stdexcept>
#include <algorithm>
#include <vector>
#include <string>
#include <thread>
#include <unordered_map>
#include <set>

namespace jazelle
{
    namespace {
        /// The error of strict reading for a record that is not read completely.
        std::string incompleteRecordMessage(const JazelleEvent& event)
        {
            const RecordStatus& status = event.status;
            std::string message = "record of run " + std::to_string(event.ieventh.run) +
                ", event " + std::to_string(event.ieventh.event) + " is not read completely: " +
                std::to_string(status.unread_bytes) + " bytes unread, " +
                std::to_string(status.nonzero_skipped_bytes) + " skipped bytes not 0";
            if (status.first_nonzero_offset >= 0) {
                message += " (first at byte " + std::to_string(status.first_nonzero_offset) + ")";
            }
            return message;
        }
    }

    /**
     * @struct JazelleFile::Impl
     * @brief Private implementation (PIMPL) struct for JazelleFile.
     */
    struct JazelleFile::Impl
    {
        std::unique_ptr<JazelleStream> stream;
        DataBuffer dataBufferView; // The non-owning buffer view
        std::vector<uint8_t> rawDataBuffer; // The owning data buffer

        std::vector<int64_t> m_event_offsets;
        bool m_index_built = false;
        bool strict = false; ///< See JazelleFile::setStrict().

        /**
         * @brief What reading a record yields besides the event.
         */
        struct RecordMetadata
        {
            RecordHeader header;
            PHMTOC toc;                    ///< Set if `header.format` is "MINIDST".
            std::vector<uint8_t> tocBytes; ///< The bytes `toc` was decoded from.
        };

        RecordMetadata last;          ///< Metadata of the last record read.
        bool lastHeaderValid = false; ///< A record has been read.
        bool lastTocValid    = false; ///< The last record is a MINIDST record.

        explicit Impl(const std::string& filepath)
        {
            stream = std::make_unique<JazelleStream>(filepath);
            // Pre-allocate a reasonable default size
            rawDataBuffer.reserve(512 * 1024); // 512kb
        }

        /**
         * @brief Create a parse context from this implementation
         */
        ParseContext getParseContext() {
            return ParseContext(stream.get(), &dataBufferView, &rawDataBuffer, strict);
        }

        /**
         * @brief Reads event at current stream position
         */
        bool readCurrentRecord(JazelleEvent& event)
        {
            return readCurrent(event, /*parse_minidst=*/true);
        }

        /**
         * @brief Reads event buffer without parsing MINIDST
         */
        bool readCurrentBufferOnly()
        {
            JazelleEvent scratch;
            return readCurrent(scratch, /*parse_minidst=*/false);
        }

        /**
         * @brief Reads the record at the current stream position and caches
         *        its header, TOC and TOC bytes on success.
         */
        bool readCurrent(JazelleEvent& event, bool parse_minidst)
        {
            auto ctx = getParseContext();
            RecordMetadata meta{};
            const bool success =
                parseEventWithMetadata(ctx, event, &meta, parse_minidst);

            if (success) {
                last            = std::move(meta);
                lastHeaderValid = true;
                lastTocValid    = (last.header.format == "MINIDST");
            }
            return success;
        }

        /**
         * @brief Helper that captures metadata during parsing
         * DECLARATION - must be static to be called from JazelleFile::parseEvent
         */
        static bool parseEventWithMetadata(
            JazelleFile::ParseContext& ctx,
            JazelleEvent& event,
            RecordMetadata* out_meta = nullptr,
            bool parse_minidst = true);
    };

    // Static method: Core parsing logic
    /**
     * @brief Helper that captures metadata during parsing
     */
    bool JazelleFile::Impl::parseEventWithMetadata(
        JazelleFile::ParseContext& ctx,
        JazelleEvent& event,
        RecordMetadata* out_meta,
        bool parse_minidst)
    {
        try
        {
            event.clear();

            // Read logical record header
            RecordHeader h;
            h.recno  = ctx.stream->readInt();
            h.t1     = ctx.stream->readInt();
            h.t2     = ctx.stream->readInt();
            h.target = ctx.stream->readInt();

            h.recordType = ctx.stream->readString(8);
            if (h.recordType == "EOF") {
                return false;
            }

            h.p1 = ctx.stream->readInt();
            h.p2 = ctx.stream->readInt();

            h.format  = ctx.stream->readString(8);
            h.context = ctx.stream->readString(8);

            h.tocrec = ctx.stream->readInt();
            h.datrec = ctx.stream->readInt();
            h.tocsiz = ctx.stream->readInt();
            h.datsiz = ctx.stream->readInt();

            h.tocoff1 = ctx.stream->readInt();
            h.tocoff2 = ctx.stream->readInt();
            h.tocoff3 = ctx.stream->readInt();
            h.datoff  = ctx.stream->readInt();

            h.segname = ctx.stream->readString(8);
            h.usrnam  = ctx.stream->readString(8);
            h.usroff  = ctx.stream->readInt();

            h.lrecflgs = ctx.stream->readInt();
            [[maybe_unused]] int32_t spare1 = ctx.stream->readInt();
            [[maybe_unused]] int32_t spare2 = ctx.stream->readInt();

            // Read the event header
            if (h.usrnam == "IJEVHD")
            {
                // When the record header fills its physical record, the
                // event header starts in the next one, and usroff counts
                // from the start of that record.
                if (ctx.stream->atPhysicalRecordEnd()) {
                    ctx.stream->nextPhysicalRecord();
                }
                if (ctx.stream->getNBytes() != h.usroff) {
                    throw std::runtime_error(
                        "Consistency Check Failed: 'usrOff' mismatch. Expected: " +
                        std::to_string(h.usroff) + ", Actual: " + std::to_string(ctx.stream->getNBytes())
                    );
                }
                event.ieventh.read(*ctx.stream);
            }

            if (h.format == "MINIDST")
            {
                if (ctx.stream->getNBytes() != h.tocoff1) {
                    throw std::runtime_error(
                        "Consistency Check Failed: 'tocOff' mismatch. Expected: " +
                        std::to_string(h.tocoff1) + ", Actual: " +
                        std::to_string(ctx.stream->getNBytes())
                    );
                }

                // Read the TOC as raw bytes so dumpTocBytes() can return
                // exactly what was decoded without seeking the stream. Its
                // version gives its size.
                std::vector<uint8_t> tocBytes(PHMTOC::kVersionBytes);
                ctx.stream->readFully(tocBytes.data(), PHMTOC::kVersionBytes);
                const int32_t tocSize = PHMTOC::sizeFromVersion(tocBytes.data());
                tocBytes.resize(tocSize);
                ctx.stream->readFully(tocBytes.data() + PHMTOC::kVersionBytes,
                                      tocSize - PHMTOC::kVersionBytes);
                const PHMTOC toc = PHMTOC::fromBytes(tocBytes.data());

                if (h.datrec > 0) {
                    ctx.stream->nextPhysicalRecord();
                }

                if (ctx.stream->getNBytes() != h.datoff) {
                    throw std::runtime_error(
                        "Consistency Check Failed: 'datOff' mismatch. Expected: " +
                        std::to_string(h.datoff) + ", Actual: " +
                        std::to_string(ctx.stream->getNBytes())
                    );
                }

                // Always load the buffer
                ctx.stream->readToVector(*ctx.rawDataBuffer, h.datsiz);
                ctx.dataBufferView->setData(
                    {ctx.rawDataBuffer->data(), static_cast<size_t>(h.datsiz)}
                );

                if (out_meta) {
                    out_meta->toc      = toc;
                    out_meta->tocBytes = std::move(tocBytes);
                }

                // Optionally skip MINIDST decoding
                if (parse_minidst) {
                    JazelleFile::parseMiniDst(toc, event, *ctx.dataBufferView);
                    if (ctx.strict && !event.status.complete()) {
                        throw std::runtime_error(incompleteRecordMessage(event));
                    }
                }
            }

            if (out_meta) out_meta->header = std::move(h);
            return true;
        }
        catch (const JazelleEOF& e)
        {
            return false;
        }
        catch (const std::exception& e)
        {
            throw std::runtime_error(
                std::string("Error during parseEvent(): ") + e.what()
            );
        }
    }

    bool JazelleFile::parseEvent(ParseContext& ctx, JazelleEvent& event)
    {
        return Impl::parseEventWithMetadata(ctx, event);
    }

    // Static method: MINIDST parsing logic
    void JazelleFile::parseMiniDst(const PHMTOC& toc, JazelleEvent& event,
                                   const DataBuffer& buffer,
                                   std::vector<FamilyExtent>* extents)
    {
        int32_t offset = 0;

        auto& mcHeadFam  = event.get<MCHEAD>();
        auto& mcPartFam  = event.get<MCPART>();
        auto& mcPntFam  = event.get<MCPNT>();
        auto& phSumFam   = event.get<PHPSUM>();
        auto& phChrgFam  = event.get<PHCHRG>();
        auto& phKlusFam  = event.get<PHKLUS>();
        auto& phWicFam   = event.get<PHWIC>();
        auto& phCridFam  = event.get<PHCRID>();
        auto& phKtrkFam  = event.get<PHKTRK>();
        auto& phKelidFam = event.get<PHKELID>();
        auto& phPointFam = event.get<PHPOINT>();
        auto& phKChrgFam = event.get<PHKCHRG>();
        auto& phKmc1Fam  = event.get<PHKMC1>();
        auto& phBmFam    = event.get<PHBM>();
        auto& phEvclFam  = event.get<PHEVCL>();
        auto& mcBeamFam  = event.get<MCBEAM>();
        auto& phVxovFam  = event.get<PHVXOV>();
        auto& phVxHitFam = event.get<PHVXOVHIT>();
        auto& phWMCFam   = event.get<PHWMC>();
        auto& phWMCPairFam = event.get<PHWMCPAIR>();

        mcHeadFam.reserve(1);
        mcPartFam.reserve(toc.m_nMcPart);
        mcPntFam.reserve(toc.m_nMcPnt);
        phSumFam.reserve(toc.m_nPhPSum);
        phChrgFam.reserve(toc.m_nPhChrg);
        phKlusFam.reserve(toc.m_nPhKlus);
        phWicFam.reserve(toc.m_nPhWic);
        phCridFam.reserve(toc.m_nPhCrid);
        phKtrkFam.reserve(toc.m_nPhKTrk);
        phKelidFam.reserve(toc.m_nPhKElId);
        phPointFam.reserve(toc.m_nPhPoint);
        phKChrgFam.reserve(toc.m_nPhKChrg);
        phKmc1Fam.reserve(toc.m_nPhKMC1);
        phBmFam.reserve(toc.m_nPhBm);
        phEvclFam.reserve(toc.m_nPhEvCl);
        mcBeamFam.reserve(toc.m_nMcBeam);
        phVxovFam.reserve(toc.m_nPhVxOv);
        phWMCFam.reserve(toc.m_nPhWMC);

        // Helper to record each family's start (and close the previous
        // family's extent) in stream order.
        #define RECORD_FAMILY_OFFSET(name, n_banks) \
            do { \
                if (extents) { \
                    if (!extents->empty()) extents->back().end = offset; \
                    extents->push_back(FamilyExtent{name, offset, -1, (n_banks)}); \
                } \
            } while (0)

        // Read MCHEAD
        RECORD_FAMILY_OFFSET("MCHEAD", 1);
        MCHEAD* mchead = mcHeadFam.add(1);
        offset += mchead->read(buffer, offset, event);

        // Read MCPART (variable-size, compressed-format rows — see MCPART.cpp).
        RECORD_FAMILY_OFFSET("MCPART", toc.m_nMcPart);
        for (int32_t i = 0; i < toc.m_nMcPart; i++)
        {
            // The bank ID is packed inside the per-row ID-word at row+12 (after
            // the 12-byte P(3) vector). We peek it here so the family can be
            // keyed correctly before read() runs.
            const uint32_t idw =
                static_cast<uint32_t>(buffer.readInt(offset + 12));
            const int32_t bank_id = static_cast<int32_t>(idw & 0x1fffu);
            MCPART* mcpart = mcPartFam.add(bank_id);
            offset += mcpart->read(buffer, offset, event);   // advances 36 or 40
        }

        for (size_t i = 0; i < mcPartFam.size(); ++i) {
            MCPART* part = mcPartFam.at(i);
            part->parent = (part->parent_id > 0) 
                           ? mcPartFam.find(part->parent_id) 
                           : nullptr;
        }
        
        // Read PHPSUM
        RECORD_FAMILY_OFFSET("PHPSUM", toc.m_nPhPSum);
        for (int32_t i = 0; i < toc.m_nPhPSum; i++)
        {
            int32_t id = buffer.readInt(offset);
            offset += 4;
            PHPSUM* phpsum = phSumFam.add(id);
            offset += phpsum->read(buffer, offset, event);
        }
        
        // Read PHCHRG
        RECORD_FAMILY_OFFSET("PHCHRG", toc.m_nPhChrg);
        for (int32_t i = 0; i < toc.m_nPhChrg; i++)
        {
            int32_t id = buffer.readInt(offset);
            offset += 4;
            PHCHRG* phchrg = phChrgFam.add(id);
            offset += phchrg->read(buffer, offset, event);
        }

        // Read PHKLUS
        RECORD_FAMILY_OFFSET("PHKLUS", toc.m_nPhKlus);
        for (int32_t i = 0; i < toc.m_nPhKlus; i++)
        {
            int32_t id = buffer.readInt(offset);
            offset += 4;
            PHKLUS* phklus = phKlusFam.add(id);
            offset += phklus->read(buffer, offset, event);
        }

        // Read PHWIC
        RECORD_FAMILY_OFFSET("PHWIC", toc.m_nPhWic);
        for (int32_t i = 0; i < toc.m_nPhWic; i++)
        {
            int32_t id = buffer.readInt(offset);
            offset += 4;
            PHWIC* phwic = phWicFam.add(id);
            offset += phwic->read(buffer, offset, event);
        }

        // Read PHCRID
        RECORD_FAMILY_OFFSET("PHCRID", toc.m_nPhCrid);
        for (int32_t i = 0; i < toc.m_nPhCrid; i++)
        {
            int32_t id = buffer.readInt(offset) & 0xffff;
            PHCRID* phcrid = phCridFam.add(id);
            offset += phcrid->read(buffer, offset, event);
        }

        // Read PHKTRK
        RECORD_FAMILY_OFFSET("PHKTRK", toc.m_nPhKTrk);
        for (int32_t i = 0; i < toc.m_nPhKTrk; i++)
        {
            int32_t id = buffer.readInt(offset) & 0xffff;
            PHKTRK* phktrk = phKtrkFam.add(id);
            offset += phktrk->read(buffer, offset, event);
        }

        // Read PHKELID
        RECORD_FAMILY_OFFSET("PHKELID", toc.m_nPhKElId);
        for (int32_t i = 0; i < toc.m_nPhKElId; i++)
        {
            int32_t id = buffer.readInt(offset) & 0xffff;
            PHKELID* phkelid = phKelidFam.add(id);
            offset += phkelid->read(buffer, offset, event);
        }

        // Read PHPOINT
        RECORD_FAMILY_OFFSET("PHPOINT", toc.m_nPhPoint);
        for (int32_t i = 0; i < toc.m_nPhPoint; i++)
        {
            int32_t id = buffer.readInt(offset) & 0xffff;
            PHPOINT* phpoint = phPointFam.add(id);
            offset += phpoint->read(buffer, offset, event);
        }

        // Read PHWMC: each bank is a 20-byte header followed by word1 pair slots
        // of 8 bytes, of which the first n_pairs hold pairs and the rest are 0.
        // The pairs go to PHWMCPAIR, numbered 1..n over the record.
        RECORD_FAMILY_OFFSET("PHWMC", toc.m_nPhWMC);
        int32_t pairId = 0;
        for (int32_t i = 0; i < toc.m_nPhWMC; ++i)
        {
            PHWMC* phwmc = phWMCFam.add(buffer.readInt(offset));
            offset += phwmc->read(buffer, offset, event);
            if (phwmc->n_pairs < 0 || phwmc->word1 < phwmc->n_pairs) {
                throw std::runtime_error(
                    "PHWMC(" + std::to_string(phwmc->getId()) + ") holds " +
                    std::to_string(phwmc->n_pairs) + " pairs in " +
                    std::to_string(phwmc->word1) + " pair slots."
                );
            }
            for (int32_t j = 0; j < phwmc->n_pairs; ++j)
            {
                PHWMCPAIR* pair = phWMCPairFam.add(++pairId);
                pair->phwmc_id = phwmc->getId();
                offset += pair->read(buffer, offset, event);
            }
            const int32_t emptySlotBytes = (phwmc->word1 - phwmc->n_pairs) * PHWMCPAIR::kBytes;
            buffer.skipZeros(offset, emptySlotBytes, event.status);
            offset += emptySlotBytes;
        }

        // Read MCPNT (two-pass: Pass 1 in MCPART-key order, Pass 2 in PHPOINT-key order)
        RECORD_FAMILY_OFFSET("MCPNT", toc.m_nMcPnt);
        // Pass 1 — 16 bytes per entry, MCPART-key traversal order
        for (int32_t i = 0; i < toc.m_nMcPnt; i++)
        {
            // Peek MCPNT_id from the high 16 bits of the header word.
            const uint32_t hdr =
                static_cast<uint32_t>(buffer.readInt(offset));
            const int32_t mcpnt_id = static_cast<int32_t>((hdr >> 16) & 0xffffu);
        
            MCPNT* mcpnt = mcPntFam.add(mcpnt_id);
            offset += mcpnt->read(buffer, offset, event);   // returns 16
        }
        // Pass 2 — 4 bytes per entry, PHPOINT-key traversal order
        for (int32_t i = 0; i < toc.m_nMcPnt; i++)
        {
            const uint32_t pair =
                static_cast<uint32_t>(buffer.readInt(offset));
            offset += 4;
            const int32_t mcpnt_id   = static_cast<int32_t>((pair >> 16) & 0xffffu);
            const int32_t phpoint_id = static_cast<int32_t>( pair        & 0xffffu);
        
            if (MCPNT* mcpnt = mcPntFam.find(mcpnt_id)) {
                mcpnt->phpoint_id = phpoint_id;
            }
        }

        
        // Read PHKCHRG (Two-Pass Relational Table)
        RECORD_FAMILY_OFFSET("PHKCHRG", toc.m_nPhKChrg);
        // Pass 1: Main Data & Track Key
        for (int32_t i = 0; i < toc.m_nPhKChrg; i++)
        {
            int32_t word = buffer.readInt(offset);
            int32_t id = (word >> 16) & 0xffff;
            PHKCHRG* phkchrg = phKChrgFam.add(id);
            offset += phkchrg->read(buffer, offset, event);
        }

        // Pass 2: Cluster Key
        for (int32_t i = 0; i < toc.m_nPhKChrg; i++)
        {
            int32_t word = buffer.readInt(offset);
            int32_t id = (word >> 16) & 0xffff;
            int32_t phklus_id = word & 0xffff;
            offset += 4;

            PHKCHRG* phkchrg = phKChrgFam.find(id);
            if (phkchrg) {
                phkchrg->phklus_id = phklus_id;
            }
        }

        // Read PHKMC1 (two-pass relation table, MC only). It sits between
        // PHKCHRG and PHBM, so PHBM must start after it.
        RECORD_FAMILY_OFFSET("PHKMC1", toc.m_nPhKMC1);
        // Pass 1: [bank id << 16 | MCPART id] and the energy and entry point
        for (int32_t i = 0; i < toc.m_nPhKMC1; i++)
        {
            const uint32_t word = static_cast<uint32_t>(buffer.readInt(offset));
            const int32_t id = static_cast<int32_t>((word >> 16) & 0xffffu);
            PHKMC1* phkmc1 = phKmc1Fam.add(id);
            offset += phkmc1->read(buffer, offset, event);   // returns 20
        }
        // Pass 2: [bank id << 16 | PHKLUS id]
        for (int32_t i = 0; i < toc.m_nPhKMC1; i++)
        {
            const uint32_t word = static_cast<uint32_t>(buffer.readInt(offset));
            offset += 4;
            const int32_t id = static_cast<int32_t>((word >> 16) & 0xffffu);
            if (PHKMC1* phkmc1 = phKmc1Fam.find(id)) {
                phkmc1->phklus_id = static_cast<int32_t>(word & 0xffffu);
            }
        }

        // Read PHBM
        RECORD_FAMILY_OFFSET("PHBM", toc.m_nPhBm);
        for (int32_t i = 0; i < toc.m_nPhBm; i++)
        {
            PHBM* phbm = phBmFam.add(1);
            offset += phbm->read(buffer, offset, event);
        }

        // Read PHEVCL (one per record)
        RECORD_FAMILY_OFFSET("PHEVCL", toc.m_nPhEvCl);
        for (int32_t i = 0; i < toc.m_nPhEvCl; i++)
        {
            PHEVCL* phevcl = phEvclFam.add(1);
            offset += phevcl->read(buffer, offset, event);
        }

        // Read MCBEAM (MC only, one per record)
        RECORD_FAMILY_OFFSET("MCBEAM", toc.m_nMcBeam);
        for (int32_t i = 0; i < toc.m_nMcBeam; i++)
        {
            MCBEAM* mcbeam = mcBeamFam.add(1);
            offset += mcbeam->read(buffer, offset, event);
        }

        // The gap word, always 0, closes the fixed-size families.
        RECORD_FAMILY_OFFSET("GAP_WORD", 1);
        buffer.skipZeros(offset, 4, event.status);
        offset += 4;

        // Read PHVXOV: each bank is a 16-byte header followed by n_hits hits of
        // 80 bytes. The hits go to PHVXOVHIT, numbered 1..n over the record.
        RECORD_FAMILY_OFFSET("PHVXOV", toc.m_nPhVxOv);
        int32_t hitId = 0;
        for (int32_t i = 0; i < toc.m_nPhVxOv; i++)
        {
            PHVXOV* phvxov = phVxovFam.add(buffer.readInt(offset));
            offset += phvxov->read(buffer, offset, event);
            for (int32_t j = 0; j < phvxov->n_hits; j++)
            {
                PHVXOVHIT* hit = phVxHitFam.add(++hitId);
                hit->phvxov_id = phvxov->getId();
                offset += hit->read(buffer, offset, event);
            }
        }

        if (extents && !extents->empty()) extents->back().end = offset;
        event.status.unread_bytes = static_cast<int32_t>(buffer.size()) - offset;

        #undef RECORD_FAMILY_OFFSET
    }

    std::vector<uint8_t> JazelleFile::dumpBinary(int32_t start_offset,
                                                 int32_t end_offset) const
    {
        const int32_t buffer_size =
            static_cast<int32_t>(m_impl->dataBufferView.size());

        // Sentinel -1 (or any negative) => to end of buffer
        if (end_offset < 0) {
            end_offset = buffer_size;
        }

        // Clamp to valid range
        if (start_offset < 0)          start_offset = 0;
        if (start_offset > buffer_size) start_offset = buffer_size;
        if (end_offset   > buffer_size) end_offset   = buffer_size;
        if (end_offset <= start_offset) {
            return {};
        }

        // rawDataBuffer is the owning storage; dataBufferView is the view over
        // its first dataBufferView.size() bytes for the current event.
        const uint8_t* data = m_impl->rawDataBuffer.data();
        return std::vector<uint8_t>(data + start_offset, data + end_offset);
    }

    std::string JazelleFile::formatBinary(int32_t start_offset,
                                          int32_t end_offset) const
    {
        return utils::formatBytes(
            m_impl->rawDataBuffer.data(),
            static_cast<int32_t>(m_impl->dataBufferView.size()),
            start_offset, end_offset);
    }

    // --- Public JazelleFile Methods ---

    JazelleFile::JazelleFile(const std::string& filepath)
    try : m_impl(std::make_unique<Impl>(filepath))
    {
    }
    catch (const std::exception& e)
    {
        throw std::runtime_error("Failed to open JazelleFile '" + filepath + "': " + e.what());
    }

    JazelleFile::~JazelleFile()
    {
    }

    bool JazelleFile::nextRecord(JazelleEvent& event)
    {
        if (!m_impl->stream->nextLogicalRecord())
        {
            return false; // Clean EOF
        }
        return m_impl->readCurrentRecord(event);
    }

    // --- New Indexing Methods ---

    void JazelleFile::buildIndex()
    {
        if (m_impl->m_index_built) return;

        // rewind() positions the stream on the first record after the file
        // header, and nextLogicalRecord() advances before the offset is taken,
        // so that record is never indexed (nextRecord() skips it the same way).
        // It is the file's IDAIO control record, which holds no event.
        m_impl->stream->rewind();
        m_impl->m_event_offsets.clear();

        while (true)
        {
            if (!m_impl->stream->nextLogicalRecord())
            {
                break;
            }
            
            m_impl->m_event_offsets.push_back(m_impl->stream->getCurrentRecordOffset());
        }

        m_impl->m_index_built = true;
        m_impl->stream->rewind(); // Rewind to the start after building the index
    }

    int32_t JazelleFile::getTotalEvents()
    {
        if (!m_impl->m_index_built)
        {
            buildIndex();
        }
        return m_impl->m_event_offsets.size();
    }

    bool JazelleFile::readEvent(int32_t index, JazelleEvent& event)
    {
        if (!m_impl->m_index_built)
        {
            buildIndex();
        }

        if (index < 0 || index >= m_impl->m_event_offsets.size())
        {
            return false;
        }

        int64_t offset = m_impl->m_event_offsets[index];
        m_impl->stream->seekTo(offset);

        return m_impl->readCurrentRecord(event);
    }

    bool JazelleFile::loadEventBuffer()
    {
        if (!m_impl->stream->nextLogicalRecord())
        {
            return false; // Clean EOF
        }
        return m_impl->readCurrentBufferOnly();
    }

    bool JazelleFile::loadEventBuffer(int32_t index)
    {
        if (!m_impl->m_index_built)
        {
            buildIndex();
        }

        if (index < 0 ||
            static_cast<size_t>(index) >= m_impl->m_event_offsets.size())
        {
            return false;
        }

        int64_t offset = m_impl->m_event_offsets[index];
        m_impl->stream->seekTo(offset);

        return m_impl->readCurrentBufferOnly();
    }

    // --- Bank family offsets ---

    std::unordered_map<std::string, int32_t>
    JazelleFile::getBankFamilyOffsets() const
    {
        std::unordered_map<std::string, int32_t> offsets;
        for (const FamilyExtent& extent : getWalkReport().families) {
            offsets[extent.name] = extent.start;
        }
        return offsets;
    }

    int32_t
    JazelleFile::getBankFamilyOffset(const std::string& familyName) const
    {
        // Known set of families that parseMiniDst walks.
        static const std::set<std::string> kKnownFamilies = {
            "MCHEAD", "MCPART", "MCPNT", "PHPSUM", "PHCHRG", "PHKLUS", "PHWIC",
            "PHCRID", "PHKTRK", "PHKELID", "PHPOINT", "PHKCHRG", "PHKMC1", "PHBM", "PHEVCL", "MCBEAM", "PHVXOV", "PHWMC"
        };

        if (!kKnownFamilies.count(familyName)) {
            throw std::runtime_error(
                "Unknown bank family: '" + familyName + "'."
            );
        }

        const auto offsets = getBankFamilyOffsets();
        auto it = offsets.find(familyName);
        if (it == offsets.end()) {
            throw std::runtime_error(
                "Bank family '" + familyName + "' could not be located in "
                "the current buffer (the walker stopped before reaching it, "
                "likely due to a malformed earlier family)."
            );
        }
        return it->second;
    }

    WalkReport JazelleFile::getWalkReport() const
    {
        if (!m_impl->lastTocValid)
        {
            throw std::runtime_error(
                "No MINIDST buffer is currently loaded. Call nextRecord(), "
                "readEvent(), or loadEventBuffer() first."
            );
        }

        WalkReport report;
        report.buffer_size = static_cast<int32_t>(m_impl->dataBufferView.size());
        JazelleEvent scratch; // Discarded; only needed for read() signatures.

        try {
            JazelleFile::parseMiniDst(m_impl->last.toc, scratch,
                                      m_impl->dataBufferView,
                                      &report.families);
        }
        catch (const std::exception& e) {
            report.error = e.what();
        }

        if (!report.families.empty()) {
            const FamilyExtent& last = report.families.back();
            report.end_offset = (last.end >= 0) ? last.end : last.start;
        }
        return report;
    }

    RecordHeader JazelleFile::getRecordHeader() const
    {
        if (!m_impl->lastHeaderValid) {
            throw std::runtime_error(
                "No record has been loaded yet. Call nextRecord(), "
                "readEvent(), or loadEventBuffer() first."
            );
        }
        return m_impl->last.header;
    }

    bool JazelleFile::hasToc() const
    {
        return m_impl->lastTocValid;
    }

    void JazelleFile::setStrict(bool strict)
    {
        m_impl->strict = strict;
    }

    bool JazelleFile::isStrict() const
    {
        return m_impl->strict;
    }

    PHMTOC JazelleFile::getToc() const
    {
        if (!m_impl->lastTocValid) {
            throw std::runtime_error(
                "No MINIDST TOC is currently available. Call nextRecord(), "
                "readEvent(), or loadEventBuffer() first."
            );
        }
        return m_impl->last.toc;
    }

    std::vector<uint8_t> JazelleFile::dumpTocBytes() const
    {
        if (!m_impl->lastTocValid) {
            return {};
        }
        return m_impl->last.tocBytes;
    }

    std::string JazelleFile::formatTocBytes() const
    {
        const auto buf = dumpTocBytes();
        return utils::formatBytes(
            buf.data(), static_cast<int32_t>(buf.size()));
    }

    int32_t JazelleFile::getDeclaredTocSize() const
    {
        return m_impl->lastTocValid ? m_impl->last.header.tocsiz : 0;
    }

    // --- Accessors ---

    std::string JazelleFile::getFileName() const
    {
        return m_impl->stream->getFileName();
    }

    std::chrono::system_clock::time_point JazelleFile::getCreationDate() const
    {
        return m_impl->stream->getCreationDate();
    }

    std::chrono::system_clock::time_point JazelleFile::getModifiedDate() const
    {
        return m_impl->stream->getModifiedDate();
    }

    std::string JazelleFile::getLastRecordType() const
    {
        return m_impl->last.header.recordType;
    }

    std::string JazelleFile::getLastFormat() const
    {
        return m_impl->last.header.format;
    }

    void JazelleFile::rewind()
    {
        m_impl->stream->rewind();
    }

    /**
     * @brief Thread-local context for parallel reading
     * Each thread gets its own file handle and buffers
     */
    struct ThreadContext {
        std::unique_ptr<JazelleStream> stream;
        DataBuffer dataBufferView;
        std::vector<uint8_t> rawDataBuffer;
        bool strict;
        
        ThreadContext(const std::string& filepath, bool strict_mode) : strict(strict_mode)
        {
            stream = std::make_unique<JazelleStream>(filepath);
            rawDataBuffer.reserve(512 * 1024);
        }
        
        JazelleFile::ParseContext getParseContext() {
            return JazelleFile::ParseContext(
                stream.get(), 
                &dataBufferView, 
                &rawDataBuffer,
                strict
            );
        }
        
        bool readEventAt(int64_t offset, JazelleEvent& event) {
            stream->seekTo(offset);
            auto ctx = getParseContext();
            return JazelleFile::parseEvent(ctx, event);
        }
    };
    
    namespace {
        // A reader thread claims this many consecutive events at a time, so it
        // reads neighbouring events and seeks mostly to where its stream
        // already is. Claims of 8 to 64 events read a file equally fast.
        constexpr int64_t events_per_claim = 16;

        void checkStridedRange(const char* caller, int32_t start_idx, int32_t count, int32_t step)
        {
            if (start_idx < 0 || count < 0) {
                throw std::out_of_range(std::string(caller) + ": start and count must not be negative");
            }
            if (step == 0) {
                throw std::invalid_argument(std::string(caller) + ": step must not be zero");
            }
        }

        /**
         * @brief Number of the events start_idx, start_idx + step, ... that
         *        exist in a file of total_events, at most count of them.
         *
         * Computed in 64 bits, so a large count or step cannot overflow.
         */
        int32_t countStridedEvents(int32_t total_events, int32_t start_idx, int32_t count, int32_t step)
        {
            if (start_idx >= total_events) return 0;
            const int64_t last_idx = step > 0 ? total_events - 1 : 0;
            const int64_t available = (last_idx - start_idx) / step + 1;
            return static_cast<int32_t>(std::min<int64_t>(count, available));
        }
    }

    void JazelleFile::readEventsParallel(
        int32_t start_idx,
        int32_t count,
        std::function<void(int32_t idx, JazelleEvent&)> callback,
        size_t num_threads,
        int32_t step
    )
    {
        checkStridedRange("readEventsParallel", start_idx, count, step);

        if (!m_impl->m_index_built) {
            buildIndex();
        }
        
        if (num_threads == 0) {
            num_threads = std::thread::hardware_concurrency();
            if (num_threads == 0) num_threads = 4;
        }
        
        const int32_t n_events = countStridedEvents(getTotalEvents(), start_idx, count, step);
        if (n_events == 0) return;
        
        // At most 32 threads, and no more threads than events
        num_threads = std::min<size_t>({num_threads, 32, static_cast<size_t>(n_events)});
        
        // Get filepath once
        const std::string filepath = m_impl->stream->getFilePath();
        
        // Validate filepath is accessible
        std::ifstream test_stream(filepath, std::ios::binary);
        if (!test_stream.is_open()) {
            throw std::runtime_error("Cannot open file for parallel reading: " + filepath);
        }
        test_stream.close();
        
        // Result queue
        using EventResult = std::pair<int32_t, std::unique_ptr<JazelleEvent>>;
        utils::MPSCQueue<EventResult> result_queue(num_threads, 16);
        
        // Object pool
        utils::ObjectPool<JazelleEvent> event_pool(num_threads * 2);
        
        // Work distribution: the k-th event read is start_idx + k * step, and
        // each thread claims consecutive positions. A claim is smaller for a
        // batch too short to give every thread a full one.
        const int64_t claim_size = std::clamp<int64_t>(n_events / num_threads, 1, events_per_claim);
        std::atomic<int64_t> next_position{0};
        std::atomic<bool> reading_done{false};
        std::atomic<bool> error_occurred{false};
        std::exception_ptr last_exception;
        std::mutex exception_mutex;
        
        // Consumer thread
        std::thread consumer([&]() {
            try {
                while (!reading_done.load(std::memory_order_acquire) || 
                       !result_queue.allEmpty()) 
                {
                    auto result_opt = result_queue.tryPop();
                    if (result_opt.has_value()) {
                        auto& [idx, event_ptr] = result_opt.value();
                        
                        // Validate event before callback
                        if (event_ptr) {
                            callback(idx, *event_ptr);
                            event_pool.release(std::move(event_ptr));
                        }
                    } else {
                        std::this_thread::yield();
                    }
                }
            } catch (...) {
                std::lock_guard<std::mutex> lock(exception_mutex);
                last_exception = std::current_exception();
                error_occurred.store(true);
            }
        });
        
        // Producer threads
        std::vector<std::thread> producers;
        producers.reserve(num_threads);
        
        for (size_t thread_id = 0; thread_id < num_threads; ++thread_id) {
            producers.emplace_back([&, thread_id, filepath]() {
                try {
                    // Thread-local context
                    ThreadContext ctx(filepath, m_impl->strict);
                    
                    int64_t position = 0;
                    int64_t claim_end = 0;
                    while (!error_occurred.load() && true) {
                        if (position == claim_end) {
                            position = next_position.fetch_add(claim_size, std::memory_order_relaxed);
                            claim_end = std::min<int64_t>(position + claim_size, n_events);
                        }
                        if (position >= n_events) break;
                        const int32_t idx = static_cast<int32_t>(start_idx + position++ * step);
                        
                        auto event_ptr = event_pool.acquire();
                        
                        int64_t offset = m_impl->m_event_offsets[idx];
                        if (ctx.readEventAt(offset, *event_ptr)) {
                            // tryPush moves the result only when it succeeds, so the
                            // same result is offered again while the queue is full.
                            EventResult result{idx, std::move(event_ptr)};
                            while (!result_queue.tryPush(std::move(result), thread_id))
                            {
                                if (error_occurred.load()) break;
                                std::this_thread::yield();
                            }
                        }
                    }
                } catch (...) {
                    std::lock_guard<std::mutex> lock(exception_mutex);
                    if (!last_exception) {
                        last_exception = std::current_exception();
                    }
                    error_occurred.store(true);
                }
            });
        }
        
        for (auto& producer : producers) {
            producer.join();
        }
        
        reading_done.store(true, std::memory_order_release);
        consumer.join();
        
        // Rethrow any exception
        if (last_exception) {
            std::rethrow_exception(last_exception);
        }
    }
    
    std::vector<JazelleEvent> JazelleFile::readEventsBatch(
        int32_t start_idx,
        int32_t count,
        size_t num_threads,
        int32_t step
    )
    {
        checkStridedRange("readEventsBatch", start_idx, count, step);

        // Only events that exist are read, so a count past either end of the
        // file gives a shorter batch rather than empty events.
        const int32_t n_events = countStridedEvents(getTotalEvents(), start_idx, count, step);
        std::vector<JazelleEvent> events(n_events);

        // The callback runs on the single consumer thread, which
        // readEventsParallel joins before it returns.
        int32_t events_written = 0;
        readEventsParallel(start_idx, n_events,
            [&](int32_t idx, JazelleEvent& event) {
                events[(idx - start_idx) / step] = std::move(event);
                ++events_written;
            },
            num_threads,
            step
        );

        if (events_written != n_events) {
            throw std::runtime_error(
                "readEventsBatch: read " + std::to_string(events_written) + " of "
                + std::to_string(n_events) + " events from index "
                + std::to_string(start_idx) + " with step " + std::to_string(step));
        }
        return events;
    }

} // namespace jazelle