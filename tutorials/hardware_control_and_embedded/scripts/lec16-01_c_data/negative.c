// 第16讲：只查编译警告/错误，不运行这些有意错误的写法。
#include <stddef.h>
#ifndef TEST_CASE
#error "Choose TEST_CASE"
#endif

#if TEST_CASE == 1
void bad(const int *p) { *p = 1; }
#elif TEST_CASE == 2
void bad(void) { int a=0, b=1; int *const p=&a; p=&b; (void)p; }
#elif TEST_CASE == 3
void bad(void) { int a[4]={0}, b[4]={0}; a=b; }
#elif TEST_CASE == 4
int *bad(void) { int a=4; return &a; }
#elif TEST_CASE == 5
void rows(int **p);
void bad(void) { int a[2][4]={{0}}; rows(a); }
#elif TEST_CASE == 6
size_t bad(int a[4]) { return sizeof a; }
#else
#error "Unknown TEST_CASE"
#endif
