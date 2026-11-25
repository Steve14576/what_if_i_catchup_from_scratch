// 第15讲第9节：公共声明；保护宏只作用于一次翻译。
#ifndef LEC15_SAMPLE_H
#define LEC15_SAMPLE_H

#include <stdint.h>

enum { SAMPLE_CHANNELS = 4 };
#define SAMPLE_ERROR (-40000L)

int32_t sample_read(unsigned channel);
double sample_volts(int32_t raw);

#endif
