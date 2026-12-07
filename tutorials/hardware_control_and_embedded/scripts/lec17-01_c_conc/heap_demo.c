// 第17讲：动态分配的完整生命周期：分配、判空、使用、释放、置空。
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

// BEGIN:heap_cycle
static int sum_block(size_t count)
{
    int32_t *block = malloc(count * sizeof *block);   /* 第1步：申请 */
    if (block == NULL) {                              /* 第2步：判空 */
        return -1;
    }
    int32_t total = 0;
    for (size_t i = 0; i < count; i += 1) {
        block[i] = (int32_t)i;                        /* 第3步：使用 */
        total += block[i];
    }
    free(block);                                      /* 第4步：释放 */
    block = NULL;                                     /* 第5步：置空 */
    return (int)total;
}
// END:heap_cycle

int main(void)
{
    int normal = sum_block(100);
    int zero = sum_block(0);
    printf("sum100=%d sum0=%d\n", normal, zero);
    return (normal == 4950 && zero == 0) ? 0 : 1;
}
