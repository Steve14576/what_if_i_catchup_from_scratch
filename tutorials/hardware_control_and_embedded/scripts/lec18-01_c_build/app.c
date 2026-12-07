// 第18讲多文件实验：应用只引用sensor_lib.h中的声明，定义在另一个翻译单元。
// BEGIN:app_main
#include <stdio.h>
#include "sensor_lib.h"

int main(void)
{
    printf("scaled=%d\n", sensor_scale(6));
    return 0;
}
// END:app_main
