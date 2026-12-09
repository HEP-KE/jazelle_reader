/**
 * @file JazelleStream.cpp
 * @brief Implementation of the JazelleStream class.
 */

#include "JazelleStream.hpp"
#include "utils/BinaryIO.hpp" // Use the central utility
#include <stdexcept>
#include <cstring> // For std::memcpy
#include <algorithm> // For std::find_if_not

namespace jazelle
{

namespace
{
    // --- Reading ---

    // seekTo() reads past a gap of at most this many bytes instead of calling
    // seekg(), which on libc++ discards the read buffer and costs an lseek()
    // and a refill. 16 KiB passes over one event of a mini-DST data file
    // (about 12 KiB). Longer gaps were faster to seek over than to read.
    constexpr int64_t max_forward_skip = 16 * 1024;

    // --- VMS record counts ---

    // A file copied from VMS as variable-length records puts a 2-byte count
    // in front of each record and pads a record of odd length to an even
    // number of bytes (Guide to OpenVMS File Applications, Sec. 2.1.2.2,
    // Variable-Length Record Format). Each such record holds one physical
    // record, so the count equals the physical record length that follows
    // it, and the check word of the file header starts at byte 10, not 8.
    constexpr char check_word[] = "JAZELLE ";
    constexpr std::streamsize check_word_bytes = sizeof(check_word) - 1;
    constexpr std::streamsize vms_check_word_offset = 10;
    constexpr std::streamsize vms_head_bytes = vms_check_word_offset + check_word_bytes;

    // --- Times ---

    // A VMS system time counts 100 ns intervals from 1858-11-17 00:00, which
    // is 40,587 days or 3,506,716,800 s before 1970-01-01 00:00 (OpenVMS
    // Programming Concepts Manual, V7.3, Sec. 27.1). The Java reader
    // (hep.sld.jazelle.JazelleInputStream.readDate) subtracts 3506716800730 ms
    // instead. The README's evttime entry says how the times differ.
    constexpr int64_t vms_epoch_to_1970_ms = 3506716800000;
}

// --- Constructor / Destructor ---

JazelleStream::JazelleStream(const std::string& filepath)
    : m_filepath(filepath)
{
    openFile(filepath);
    m_vmsRecordCounts = hasVmsRecordCounts();
    try
    {
        readLogicalHeader();
        
        std::string check = readString(8);
        if (check != "JAZELLE")
        {
            throw std::runtime_error("Not a JAZELLE format file.");
        }
        
        [[maybe_unused]] int32_t ibmvax = readInt(); // "ibm/vax" flag, unused
        m_created = readDate();
        m_modified = readDate();
        m_nmod = readInt();
        m_name = readString(80);

        if (!nextLogicalRecord())
        {
            // This means the file has a header but NO data.
            throw std::runtime_error("File contains header but no data records.");
        }

        m_first_record_offset = getCurrentRecordOffset();
    }
    catch(const JazelleEOF& e)
    {
        throw std::runtime_error("File is truncated or empty.");
    }
}

JazelleStream::~JazelleStream()
{
    closeFile();
}

// --- Low-Level I/O ---

void JazelleStream::openFile(const std::string& filepath)
{
    m_fileStream.open(filepath, std::ios::binary);
    if (!m_fileStream.is_open())
    {
        throw std::runtime_error("Failed to open file: " + filepath);
    }

    m_string_buffer.resize(80); // Default size
}

void JazelleStream::closeFile()
{
    if (m_fileStream.is_open()) m_fileStream.close();
}

bool JazelleStream::hasVmsRecordCounts()
{
    uint8_t head[vms_head_bytes];
    m_fileStream.read(reinterpret_cast<char*>(head), vms_head_bytes);
    const bool complete = m_fileStream.gcount() == vms_head_bytes;
    m_fileStream.clear();
    m_fileStream.seekg(0);

    return complete
        && std::memcmp(head + vms_check_word_offset, check_word, check_word_bytes) == 0
        && utils::readLeShort(head) == utils::readLeShort(head + 2);
}

// --- Record Navigation ---

int16_t JazelleStream::readFileShort(const char* dtype)
{
    uint8_t b[2];
    m_fileStream.read(reinterpret_cast<char*>(b), 2);
    m_position += m_fileStream.gcount();
    if (m_fileStream.gcount() != 2) {
        throw JazelleEOF(dtype);
    }

    return utils::readLeShort(b);
}

int16_t JazelleStream::readShortHeader()
{
    m_nBytes += 2;
    return readFileShort("short header");
}

void JazelleStream::readPhysicalHeader()
{
    if (m_padPending)
    {
        skip(1);
        m_padPending = false;
    }

    // Store the offset *before* reading the header.
    m_current_record_offset = m_position;
    
    m_nBytes = 0;
    // The VMS count is not part of the physical record, so m_nBytes leaves
    // it out.
    const int16_t vmsCount = m_vmsRecordCounts ? readFileShort("VMS record count") : 0;
    // Like a negative record length, a negative count cannot start a record.
    if (vmsCount < 0)
    {
        throw JazelleEOF();
    }
    m_reclen = readShortHeader();
    if (m_reclen < 0)
    {
        throw JazelleEOF();
    }
    if (m_vmsRecordCounts)
    {
        if (vmsCount != m_reclen)
        {
            throw std::runtime_error(
                "VMS record count " + std::to_string(vmsCount) +
                " differs from the physical record length " + std::to_string(m_reclen) +
                " at byte " + std::to_string(m_current_record_offset) + ".");
        }
        m_padPending = (m_reclen & 1) != 0;
    }
    [[maybe_unused]] int16_t prres = readShortHeader(); // "reserved"
}

void JazelleStream::readLogicalHeader()
{
    readPhysicalHeader();
    [[maybe_unused]] int16_t lrlen = readShortHeader();
    int16_t lrcnt = readShortHeader();

    if ((lrcnt & 0xfffffffc) != 0) throw std::runtime_error("IOSYNCH1");
    bool continued = (lrcnt & 2) != 0;
    
    // On the first call (from constructor), m_toBeContinued is false,
    // and the first record's 'continued' flag should also be false.
    // When seeking, this check is still valid.
    if (continued != m_toBeContinued)
    {
        throw std::runtime_error("IOSYNCH2");
    }
    m_toBeContinued = (lrcnt & 1) != 0;
}

void JazelleStream::nextPhysicalRecord()
{
    // Skip remaining bytes in this record
    skip(static_cast<int64_t>(m_reclen) - m_nBytes);
    readLogicalHeader();
}

void JazelleStream::skip(int64_t n)
{
    if (n <= 0) return;
    
    m_fileStream.ignore(n);
    m_position += m_fileStream.gcount();
    if (m_fileStream.eof())
    {
        m_eof = true;
        throw JazelleEOF("next physical record");
    }
}

bool JazelleStream::nextLogicalRecord()
try
{
    while (m_toBeContinued)
    {
        nextPhysicalRecord();
    }
    nextPhysicalRecord();

    return true;
}
catch (const JazelleEOF& e)
{
    // This is a clean end-of-file
    return false;
}

int64_t JazelleStream::tellg()
{
    return m_position;
}

void JazelleStream::seekTo(int64_t offset)
try
{
    // Clear any fail/eof bits before seeking
    m_fileStream.clear();
    // A short forward seek reads past the gap and keeps the read buffer.
    if (offset >= m_position && offset - m_position <= max_forward_skip)
    {
        m_fileStream.ignore(offset - m_position);
        m_position += m_fileStream.gcount();
        if (m_position != offset)
        {
            throw JazelleEOF("forward seek");
        }
    }
    else
    {
        m_fileStream.seekg(offset);

        if (m_fileStream.fail())
        {
            throw std::runtime_error("Seek failed");
        }
        m_position = offset;
    }

    // Reset stream state and re-sync by reading the headers
    // at the new location.
    m_eof = false;
    m_toBeContinued = false; // We must be at the start of a record
    m_padPending = false; // A record offset lies after any pad byte
    readLogicalHeader(); // Re-sync the stream state
}
catch (const JazelleEOF& e)
{
    throw std::runtime_error("Seek failed due to EOF");
}

void JazelleStream::rewind()
{
    seekTo(m_first_record_offset);
}


// --- Stream Data Readers ---

// note: no eof check
int32_t JazelleStream::read()
{
    if (m_nBytes++ >= m_reclen)
    {
        readLogicalHeader();
        m_nBytes++;
    }
    const int32_t byte = m_fileStream.get();
    if (byte != std::char_traits<char>::eof()) ++m_position;
    return byte;
}

void JazelleStream::readFully(uint8_t* buffer, int32_t length)
try
{
    int32_t totalRead = 0;

    while (totalRead < length)
    {
        // 1. Check for Physical Record Boundary
        // If we have exhausted the current physical record, we must parse the next header.
        if (m_nBytes >= m_reclen)
        {
            readLogicalHeader();
            // readLogicalHeader resets m_nBytes (via readPhysicalHeader) 
            // and increments it by the size of the logical headers read.
        }

        // 2. Calculate Chunk Size
        // We can read whichever is smaller:
        // - The remaining bytes requested by the user (length - totalRead)
        // - The remaining bytes available in the current physical record (m_reclen - m_nBytes)
        int32_t bytesInPhysical = m_reclen - m_nBytes;
        int32_t bytesToRead = length - totalRead;
        
        int32_t chunkSize = std::min(bytesInPhysical, bytesToRead);

        // 3. Block Read
        if (chunkSize > 0)
        {
            m_fileStream.read(reinterpret_cast<char*>(buffer + totalRead), chunkSize);
            m_position += m_fileStream.gcount();

            if (m_fileStream.fail()) {
                throw JazelleEOF("unexpected EOF during block read");
            }

            m_nBytes += chunkSize;
            totalRead += chunkSize;
        }
    }
}
catch(const JazelleEOF& e)
{
    throw std::runtime_error("Unexpected EOF in readFully.");
}

void JazelleStream::readToVector(std::vector<uint8_t>& buffer, int32_t length)
{
    if (buffer.size() < static_cast<size_t>(length))
    {
        buffer.resize(length);
    }
    readFully(buffer.data(), length);
}

int16_t JazelleStream::readShort()
{
    uint8_t b[2];
    readFully(b, 2);
    return utils::readLeShort(b);
}

int32_t JazelleStream::readInt()
{
    uint8_t b[4];
    readFully(b, 4);
    return utils::readLeInt(b);
}

int64_t JazelleStream::readLong()
{
    uint8_t b[8];
    readFully(b, 8);
    return utils::readLeLong(b);
}

float JazelleStream::readFloat()
{
    int32_t fbits = readInt();
    return utils::vaxToIeeeFloat(fbits);
}

std::string JazelleStream::readString(int32_t len)
{
    if (m_string_buffer.size() < static_cast<size_t>(len))
    {
        m_string_buffer.resize(len);
    }
    
    readFully(m_string_buffer.data(), len);
    
    // Find last non-space character
    auto it = std::find_if_not(
        m_string_buffer.rbegin() + (m_string_buffer.size() - len), 
        m_string_buffer.rend(), 
        [](unsigned char c){ return c == ' '; }
    );
    
    int32_t len_without_spaces = 0;
    if (it != m_string_buffer.rend())
    {
        len_without_spaces = &(*it) - m_string_buffer.data() + 1;
    }

    return std::string(m_string_buffer.begin(), m_string_buffer.begin() + len_without_spaces);
}

std::chrono::system_clock::time_point JazelleStream::readDate()
{
    int64_t vax_time = readLong();
    if (vax_time == 0) return std::chrono::system_clock::time_point{};
    
    int64_t vax_millis = vax_time / 10000;
    int64_t millis_since_1970 = vax_millis - vms_epoch_to_1970_ms;
    
    return std::chrono::system_clock::from_time_t(millis_since_1970 / 1000) +
           std::chrono::milliseconds(millis_since_1970 % 1000);
}

} // namespace jazelle