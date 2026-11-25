// 第15讲第9—10节：返回选取的测试读数，不访问真实ADS1115。
#include "sample.h"

#ifndef FAILED_MASK
#define FAILED_MASK 2u
#endif

static const double full_scale = 6.144;

int32_t sample_read(unsigned channel)
{
    if (channel >= SAMPLE_CHANNELS) {
        return SAMPLE_ERROR;
    }
    if ((FAILED_MASK & (1u << channel)) != 0u) {
        return SAMPLE_ERROR;
    }
    switch (channel) {
    case 0: return 4000;
    case 1: return 8000;
    case 2: return 16000;
    case 3: return 24000;
    default: return SAMPLE_ERROR;
    }
}

double sample_volts(int32_t raw)
{
    return (double)raw * full_scale / 32768.0;
}
