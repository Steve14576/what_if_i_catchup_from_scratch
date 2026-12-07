// 第20讲：非法地址访问实测。解引用未映射地址，观察宿主的段错误。
// 本程序故意制造崩溃，只在宿主上作为观察实验运行。
// BEGIN:segv_demo
#include <stdio.h>

int main(void)
{
    volatile unsigned int *fake = (volatile unsigned int *)0x10u;
    printf("about to read address 0x10\n");
    fflush(stdout);
    printf("value=%u\n", *fake);
    return 0;
}
// END:segv_demo
