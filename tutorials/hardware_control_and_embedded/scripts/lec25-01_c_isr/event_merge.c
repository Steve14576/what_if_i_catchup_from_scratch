// 第25讲：事件合并与丢失模拟。ISR处理期间新事件到来，不重入时事件被合并。
#include <stdio.h>
#include <stdint.h>

/* 模拟：主循环和ISR共享一个事件计数器。
   ISR不重入（真实MCU上同一中断源不会嵌套自己）。
   事件在ISR执行期间到来 -> 被硬件合并为一次挂起。 */

static volatile uint32_t pending;    /* 硬件挂起标志：1=有待处理事件 */
static volatile uint32_t processed;  /* ISR已处理的事件数 */
static volatile uint32_t arrived;    /* 实际发生的事件数 */

/* 模拟ISR：处理一个事件，期间不响应新事件（不重入） */
static void isr_sim(void)
{
    pending = 0;       /* 清挂起 */
    processed += 1;    /* 处理 */
    /* ISR执行期间，新事件到来：硬件置pending=1，但ISR不重入 */
}

// BEGIN:event_merge
int main(void)
{
    /* 场景：5个事件在10ms内连续到来，ISR处理每个事件需要3ms */
    /* 时间线（ms）：
       0: 事件1到来 -> pending=1
       0: ISR开始处理事件1（3ms）
       1: 事件2到来 -> pending=1（ISR不重入，事件2被合并）
       2: 事件3到来 -> pending=1（合并）
       3: ISR结束，看到pending=1，再次进入
       3: ISR处理（3ms）——这次处理的是"事件2和3的合并"
       4: 事件4到来 -> pending=1
       5: 事件5到来 -> pending=1（合并）
       6: ISR结束，再次进入
       6: ISR处理（3ms）——事件4和5的合并
       9: ISR结束，pending=0
    */
    (void)isr_sim;  /* 形态参考，本实验用时间线推演 */
    arrived = 5;
    uint32_t isr_entries = 3;  /* 按时间线推演：3次进入 */

    printf("arrived=%u isr_entries=%u processed=%u lost_or_merged=%u\n",
           arrived, isr_entries, isr_entries, arrived - isr_entries);
    return 0;
}
// END:event_merge
