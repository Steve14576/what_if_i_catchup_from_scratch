// 第17讲：有意错误写法，只编译取诊断，不运行非法对象。
#include <stdlib.h>
#ifndef TEST_CASE
#error "Choose TEST_CASE"
#endif

#if TEST_CASE == 1
int *dangling(void) { int local = 3; return &local; }
#elif TEST_CASE == 2
int missing_return(void) { }
#elif TEST_CASE == 3
void bad(void) { int x = malloc(4); (void)x; }
#elif TEST_CASE == 4
void bad(void) { int *p = malloc(4); }
#elif TEST_CASE == 5
void bad(void) { const int limit = 5; int *p = &limit; (void)p; }
#else
#error "Unknown TEST_CASE"
#endif
