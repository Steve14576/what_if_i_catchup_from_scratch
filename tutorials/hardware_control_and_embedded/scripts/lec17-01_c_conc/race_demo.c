// 第17讲：数据竞争演示。两线程原子报到、主线程放行，同时各自加1万次，观察丢失更新。
// counter的无同步读改写是演示对象；报到与放行用atomic保证实验前提成立。
#include <stdio.h>
#include <threads.h>
#include <stdatomic.h>

static int counter;
static atomic_int arrived;
static volatile int start;

// BEGIN:race_worker
static int worker(void *arg)
{
    (void)arg;
    atomic_fetch_add(&arrived, 1);   /* 报到：我已就位（原子，保证报到本身不竞争） */
    while (start == 0) {
    }                                /* 等主人放行 */
    for (int i = 0; i < 10000; i += 1) {
        counter += 1;
    }
    return 0;
}
// END:race_worker

// BEGIN:race_main
int main(void)
{
    counter = 0;
    atomic_init(&arrived, 0);
    thrd_t a, b;
    thrd_create(&a, worker, NULL);
    thrd_create(&b, worker, NULL);
    while (atomic_load(&arrived) < 2) {
    }                                /* 等两个人都报到 */
    start = 1;                       /* 同时放行 */
    thrd_join(a, NULL);
    thrd_join(b, NULL);
    printf("counter=%d lost=%d\n", counter, 20000 - counter);
    return 0;
}
// END:race_main
