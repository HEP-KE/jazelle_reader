#include <gtest/gtest.h>
#include "DataBuffer.hpp"
#include <stdexcept>
#include <vector>

using jazelle::DataBuffer;
using jazelle::RecordStatus;

TEST(RecordStatus, CompleteByDefault) {
    RecordStatus status;
    EXPECT_TRUE(status.complete());
    EXPECT_EQ(status.first_nonzero_offset, -1);
}

TEST(RecordStatus, UnreadBytesMakeTheRecordIncomplete) {
    RecordStatus status;
    status.unread_bytes = 16;
    EXPECT_FALSE(status.complete());
}

TEST(RecordStatus, SkipZerosCountsNonzeroBytes) {
    const std::vector<uint8_t> bytes = {0, 0, 0, 0, 0, 7, 0, 9};
    DataBuffer buffer;
    buffer.setData(bytes);
    RecordStatus status;

    buffer.skipZeros(0, 4, status);
    EXPECT_TRUE(status.complete());

    buffer.skipZeros(4, 4, status);
    EXPECT_EQ(status.nonzero_skipped_bytes, 2);
    EXPECT_EQ(status.first_nonzero_offset, 5);
    EXPECT_FALSE(status.complete());
}

TEST(RecordStatus, SkipZerosChecksBounds) {
    const std::vector<uint8_t> bytes(8, 0);
    DataBuffer buffer;
    buffer.setData(bytes);
    RecordStatus status;
    EXPECT_THROW(buffer.skipZeros(6, 4, status), std::out_of_range);
}
