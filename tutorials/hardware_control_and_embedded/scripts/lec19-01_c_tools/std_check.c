// 第19讲：同一份代码，语言标准选项不同结果不同——标准也是工具配置。
#include <stdio.h>

_Static_assert(sizeof(int) == 4, "int is 4 bytes here");

int main(void)
{
    printf("standard ok\n");
    return 0;
}
