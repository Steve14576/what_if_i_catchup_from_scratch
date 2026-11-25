// 第15讲第10节：四路轮询、故障分离与有效样本均值，WSL演示。
#include <stdio.h>
#include "sample.h"
#include "sample.h"  // 特意包含两次，验证保护宏。

#ifndef ALARM_VOLTS
#define ALARM_VOLTS 3.0
#endif

int main(void)
{
    unsigned valid = 0;
    unsigned failures = 0;
    unsigned alarms = 0;
    double sum = 0.0;

    for (unsigned channel = 0; channel < SAMPLE_CHANNELS; channel += 1) {
        int32_t raw = sample_read(channel);
        if (raw == SAMPLE_ERROR) {
            failures += 1;
            printf("CH%u failed\n", channel);
            continue;
        }
        double voltage = sample_volts(raw);
        valid += 1;
        sum += voltage;
        printf("CH%u=%.3fV\n", channel, voltage);
        if (voltage >= ALARM_VOLTS) {
            alarms += 1;
            printf("CH%u alarm\n", channel);
        }
    }

    printf("valid=%u failures=%u alarms=%u\n", valid, failures, alarms);
    if (valid == 0u) {
        puts("mean=none state=FAILED");
        return 1;
    }
    printf("mean=%.3fV\n", sum / valid);
    if (failures != 0u) {
        puts("state=DEGRADED");
    } else {
        puts("state=OK");
    }
    return 0;
}
