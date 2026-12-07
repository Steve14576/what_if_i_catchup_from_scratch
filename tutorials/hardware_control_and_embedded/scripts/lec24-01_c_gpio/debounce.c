// 第24讲：按键抖动与三种读法实测。输入序列含真实弹跳形态（几ms内多次翻转）。
#include <stdio.h>
#include <stdint.h>
#include <string.h>

/* 模拟输入序列：按下过程。1=未按（上拉高），0=按下（拉低）。
   弹跳期约8ms内多次翻转，之后稳定为0。tick每格1ms。 */
static const uint8_t raw[] = {
    1, 1, 1, 1, 1, 1, 1, 1, 1, 1,          /* 稳定未按 */
    0, 1, 0, 0, 1, 0, 0, 0, 1, 0,          /* 弹跳期 10ms */
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0,          /* 稳定按下 */
    0, 0, 0, 0
};
#define N (sizeof raw)

/* 读法一：直接读。弹跳期每次翻转都算一次"按下事件"。 */
static uint32_t count_raw(void)
{
    uint32_t events = 0;
    uint8_t prev = 1;
    for (size_t i = 0; i < N; i += 1) {
        if (raw[i] != prev) {
            events += 1;
            prev = raw[i];
        }
    }
    return events;
}

/* 读法二：延时消抖。检测到变化后等 10ms 再读，以第二次读为准。 */
static uint32_t count_delay(void)
{
    uint32_t events = 0;
    uint8_t stable = 1;
    size_t i = 0;
    while (i < N) {
        if (raw[i] != stable) {
            size_t j = i + 10;              /* 跳过10ms */
            uint8_t later = (j < N) ? raw[j] : raw[N - 1];
            if (later != stable) {          /* 10ms后仍是新值 -> 真变化 */
                events += 1;
                stable = later;
            }
            i = (j < N) ? j : N;            /* 无论真假都跳过弹跳期 */
        } else {
            i += 1;
        }
    }
    return events;
}

/* 读法三：状态机消抖。连续N次相同采样才翻转状态（每tick采一次，N=10）。 */
static uint32_t count_fsm(void)
{
    uint32_t events = 0;
    uint8_t state = 1;
    uint32_t counter = 0;
    uint8_t last = 1;
    for (size_t i = 0; i < N; i += 1) {
        if (raw[i] != state) {
            if (raw[i] == last) {
                counter += 1;
                if (counter >= 10) {        /* 连续10ms不同才翻转 */
                    state = raw[i];
                    events += 1;
                    counter = 0;
                }
            } else {
                counter = 0;
            }
        } else {
            counter = 0;
        }
        last = raw[i];
    }
    return events;
}

// BEGIN:debounce_main
int main(void)
{
    printf("raw transitions   : %u (bounces counted as events)\n", count_raw());
    printf("delay-debounced   : %u (one per press)\n", count_delay());
    printf("fsm-debounced     : %u (one per press)\n", count_fsm());
    return 0;
}
// END:debounce_main
