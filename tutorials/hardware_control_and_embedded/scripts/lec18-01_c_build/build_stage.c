// 第18讲：单文件构建实验。包含text/data/bss/rodata各归其位的对象与函数。
// BEGIN:stage_all
#include <stdio.h>

int initialized = 100;          /* 已初始化全局：.data */
int uninitialized;              /* 未初始化全局：.bss */
const int limit = 32;           /* 常量：.rodata */
static const char tag[] = "L18"; /* 字符串内容也在.rodata */

int square(int x)
{
    return x * x;
}

int main(void)
{
    uninitialized += 1;
    printf("%s init=%d zero=%d limit=%d square=%d\n",
           tag, initialized, uninitialized, limit, square(7));
    return 0;
}
// END:stage_all
