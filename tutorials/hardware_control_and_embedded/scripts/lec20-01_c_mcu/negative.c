// 第20讲：有意错误写法，只编译取诊断，不运行。
#include <stdint.h>
#ifndef TEST_CASE
#error "Choose TEST_CASE"
#endif

#if TEST_CASE == 1
void bad(void) { volatile uint32_t *p = 0x40000000u; (void)*p; }
#elif TEST_CASE == 2
volatile uint32_t *get_reg(void) { uint32_t local = 5; return (volatile uint32_t *)&local; }
#elif TEST_CASE == 3
void take_plain(uint32_t *p) { *p = 1; }
void bad(void) { volatile uint32_t *rp = 0; take_plain(rp); }
#elif TEST_CASE == 4
struct regs { uint32_t ctrl; char pad; uint32_t data; };
void bad(void) { struct regs r; r.data = 1; }
#else
#error "Unknown TEST_CASE"
#endif
