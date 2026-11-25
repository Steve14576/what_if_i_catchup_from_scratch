// 第16讲：读取函数为软件模拟；报文是教学选取格式，不是ADS1115协议。
#include "data.h"

// BEGIN:read_raw
int read_raw(unsigned channel, int16_t *out)
{
    if (out == NULL || channel >= CHANNEL_COUNT) {
        return BAD_ARGUMENT;
    }
    if (channel == 1u) {
        return READ_FAILED;
    }
    switch (channel) {
    case 0: *out = 4000; break;
    case 2: *out = 16000; break;
    case 3: *out = 24000; break;
    default: return BAD_ARGUMENT;
    }
    return DATA_OK;
}
// END:read_raw

// BEGIN:capture
int capture(Sample *dst, size_t capacity, size_t *used, unsigned failed_mask)
{
    if (dst == NULL || used == NULL) {
        return BAD_ARGUMENT;
    }
    *used = 0;
    if (capacity < CHANNEL_COUNT) {
        return NO_SPACE;
    }
    const int16_t codes[4] = {4000, 8000, 16000, 24000};
    int status = DATA_OK;
    for (unsigned channel = 0; channel < CHANNEL_COUNT; channel += 1) {
        if ((failed_mask & (1u << channel)) != 0u) {
            status = READ_FAILED;
            continue;
        }
        Sample value = {
            .channel = (uint8_t)channel,
            .raw = codes[channel],
            .tick_ms = 1000u + channel
        };
        dst[*used] = value;
        *used += 1;
    }
    return status;
}
// END:capture

// BEGIN:encode
int encode(const Sample *src, uint8_t *dst, size_t capacity, size_t *used)
{
    if (src == NULL || dst == NULL || used == NULL) {
        return BAD_ARGUMENT;
    }
    *used = 0;
    if (src->channel >= CHANNEL_COUNT) {
        return BAD_PACKET;
    }
    if (capacity < PACKET_SIZE) {
        return NO_SPACE;
    }
    uint16_t bits = (uint16_t)src->raw;
    dst[0] = 1;
    dst[1] = src->channel;
    dst[2] = (uint8_t)(bits >> 8);
    dst[3] = (uint8_t)bits;
    dst[4] = (uint8_t)(src->tick_ms >> 24);
    dst[5] = (uint8_t)(src->tick_ms >> 16);
    dst[6] = (uint8_t)(src->tick_ms >> 8);
    dst[7] = (uint8_t)src->tick_ms;
    *used = PACKET_SIZE;
    return DATA_OK;
}
// END:encode

// BEGIN:decode
int decode(const uint8_t *src, size_t length, Sample *out)
{
    if (src == NULL || out == NULL) {
        return BAD_ARGUMENT;
    }
    if (length != PACKET_SIZE || src[0] != 1u || src[1] >= CHANNEL_COUNT) {
        return BAD_PACKET;
    }
    uint32_t bits = ((uint32_t)src[2] << 8) | src[3];
    int32_t signed_value = (bits < 32768u) ? (int32_t)bits : (int32_t)bits - 65536;
    Sample value = {
        .channel = src[1],
        .raw = (int16_t)signed_value,
        .tick_ms = ((uint32_t)src[4] << 24) | ((uint32_t)src[5] << 16)
                 | ((uint32_t)src[6] << 8) | src[7]
    };
    *out = value;
    return DATA_OK;
}
// END:decode
