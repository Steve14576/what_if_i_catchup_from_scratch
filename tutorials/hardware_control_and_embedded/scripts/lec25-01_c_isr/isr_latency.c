// 第25讲：中断响应延迟实测。SIGALRM打断主循环，记录从触发到handler执行的间隔。
// 宿主信号是中断的教学近似：真实MCU中断由硬件触发，延迟更短且确定。
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <signal.h>
#include <time.h>
#include <stdint.h>

static volatile sig_atomic_t fired;
static struct timespec t_alarm, t_handler;

static void handler(int sig)
{
    (void)sig;
    clock_gettime(CLOCK_MONOTONIC, &t_handler);
    fired = 1;
}

static int64_t diff_us(struct timespec a, struct timespec b)
{
    return (b.tv_sec - a.tv_sec) * 1000000 + (b.tv_nsec - a.tv_nsec) / 1000;
}

// BEGIN:isr_latency
int main(void)
{
    signal(SIGALRM, handler);
    struct itimerspec its = {{0, 0}, {0, 1000000}};  /* 1ms后触发 */
    timer_t tid;
    timer_create(CLOCK_MONOTONIC, NULL, &tid);
    timer_settime(tid, 0, &its, NULL);
    clock_gettime(CLOCK_MONOTONIC, &t_alarm);

    /* 主循环：做一些计算，等待中断 */
    volatile uint64_t work = 0;
    while (!fired) {
        work += 1;
    }
    timer_delete(tid);
    int64_t latency = diff_us(t_alarm, t_handler);
    printf("latency=%lld us (alarm to handler), main loop iterations=%llu\n",
           (long long)latency, (unsigned long long)work);
    return 0;
}
// END:isr_latency
