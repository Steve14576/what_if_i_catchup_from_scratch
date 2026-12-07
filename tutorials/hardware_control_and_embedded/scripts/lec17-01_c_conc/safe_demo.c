// 第17讲：C11 atomic与mtx两种同步修复，结果确定。
#include <stdio.h>
#include <stdbool.h>
#include <threads.h>
#include <stdatomic.h>

#define N 10000
static atomic_int atomic_count;
static int plain_a;
static int plain_b;
static mtx_t lock;
static bool locked_once;

// BEGIN:atomic_worker
static int atomic_worker(void *arg)
{
    (void)arg;
    for (int i = 0; i < N; i += 1) {
        atomic_fetch_add(&atomic_count, 1);   /* 读旧值、加、写回：整体一步 */
    }
    return 0;
}
// END:atomic_worker

// BEGIN:mutex_worker
static int mutex_worker(void *arg)
{
    (void)arg;
    for (int i = 0; i < N; i += 1) {
        mtx_lock(&lock);          /* 拿锁：别人拿不到就等在这 */
        plain_a += 1;
        plain_b += 1;
        if (plain_a != plain_b) {
            locked_once = false;
        }
        mtx_unlock(&lock);        /* 放锁：等在 lock 上的下一个线程进入 */
    }
    return 0;
}
// END:mutex_worker

int main(void)
{
    atomic_init(&atomic_count, 0);
    if (mtx_init(&lock, mtx_plain) != thrd_success) {
        return 1;
    }
    locked_once = true;
    thrd_t a, b;
    thrd_create(&a, atomic_worker, NULL);
    thrd_create(&b, atomic_worker, NULL);
    thrd_join(a, NULL);
    thrd_join(b, NULL);
    int total = atomic_load(&atomic_count);
    printf("atomic_total=%d expected=%d match=%d\n", total, 2 * N, total == 2 * N);

    thrd_create(&a, mutex_worker, NULL);
    thrd_create(&b, mutex_worker, NULL);
    thrd_join(a, NULL);
    thrd_join(b, NULL);
    mtx_destroy(&lock);
    printf("mutex a=%d b=%d consistent=%d\n", plain_a, plain_b, plain_a == plain_b);
    return (total == 2 * N && plain_a == 2 * N && locked_once) ? 0 : 1;
}
