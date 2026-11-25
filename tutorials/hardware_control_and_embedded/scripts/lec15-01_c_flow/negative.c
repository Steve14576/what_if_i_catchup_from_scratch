// 第15讲第7、9节：有意错误的源码，只编译查诊断，不生成/运行错误程序。
#ifndef TEST_CASE
#error "Choose TEST_CASE=1..5"
#endif

#if TEST_CASE == 1
int main(void) { break; return 0; }
#elif TEST_CASE == 2
int measure(int channel);
double measure(int channel) { return channel; }
int main(void) { return 0; }
#elif TEST_CASE == 3
int main(void) {
    int nested(void) { return 1; }
    return nested();
}
#elif TEST_CASE == 4
int missing_return(int valid) {
    if (valid) { return 7; }
}
int main(void) { return 0; }
#elif TEST_CASE == 5
int scan(void) { return 1; }
int scan(void) { return 2; }
int main(void) { return 0; }
#else
#error "Unsupported TEST_CASE"
#endif
