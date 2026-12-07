// 第18讲多文件实验：库实现，单独编译成目标文件。
// BEGIN:lib_impl
int sensor_base = 10;

int sensor_scale(int raw)
{
    return raw + sensor_base;
}
// END:lib_impl
