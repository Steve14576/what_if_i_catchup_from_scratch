// 第16讲：接口同时说明类型、空间与输出长度；具体条件见讲义。
#ifndef LEC16_DATA_H
#define LEC16_DATA_H
#include <stdint.h>
#include <stddef.h>

typedef struct Sample {
    uint8_t channel;
    int16_t raw;
    uint32_t tick_ms;
} Sample;

enum { DATA_OK = 0, BAD_ARGUMENT = -1, NO_SPACE = -2, READ_FAILED = -3,
       BAD_PACKET = -4, CHANNEL_COUNT = 4, PACKET_SIZE = 8 };

int read_raw(unsigned channel, int16_t *out);
int capture(Sample *dst, size_t capacity, size_t *used, unsigned failed_mask);
int encode(const Sample *src, uint8_t *dst, size_t capacity, size_t *used);
int decode(const uint8_t *src, size_t length, Sample *out);
#endif
