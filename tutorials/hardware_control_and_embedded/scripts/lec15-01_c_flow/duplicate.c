// 第15讲第9节：第二个同名外部定义；与sample.c一起链接应失败。
#include "sample.h"

double sample_volts(int32_t raw)
{
    return (double)raw;
}
