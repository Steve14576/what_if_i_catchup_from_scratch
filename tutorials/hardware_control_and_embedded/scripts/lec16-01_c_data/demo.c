// 第16讲第12节：完整调用方，读取/报文都为可复现教学实例。
#include <stdio.h>
#include "data.h"

int main(void)
{
    Sample samples[4];
    size_t count = 0;
    int status = capture(samples, 4, &count, 2u);
    printf("capture status=%d count=%zu\n", status, count);
    if (status == BAD_ARGUMENT || status == NO_SPACE) {
        return 1;
    }
    for (size_t i = 0; i < count; i += 1) {
        printf("CH%u raw=%d V=%.3f\n", (unsigned)samples[i].channel,
               (int)samples[i].raw, (double)samples[i].raw * 6.144 / 32768.0);
    }

    Sample source = {.channel = 2, .raw = -100, .tick_ms = 0x01020304u};
    uint8_t packet[8];
    size_t bytes = 0;
    if (encode(&source, packet, sizeof packet, &bytes) != DATA_OK) {
        return 1;
    }
    for (size_t i = 0; i < bytes; i += 1) {
        printf("%s%02X", i ? " " : "", (unsigned)packet[i]);
    }
    puts("");
    Sample received = {0};
    if (decode(packet, bytes, &received) != DATA_OK) {
        return 1;
    }
    printf("decoded CH%u raw=%d tick=%lu\n", (unsigned)received.channel,
           (int)received.raw, (unsigned long)received.tick_ms);
    return 0;
}
