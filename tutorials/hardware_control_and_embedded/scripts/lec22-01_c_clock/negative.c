// 第22讲：有意错误写法，只编译取诊断，不运行。
#include <stdint.h>
#ifndef TEST_CASE
#error "Choose TEST_CASE"
#endif

#if TEST_CASE == 1
/* 32位寄存器里移位超宽：位号写超32 */
uint32_t bad(void) { return 1u << 32; }
#elif TEST_CASE == 2
/* 分频系数为0：除零常量 */
uint32_t bad(void) { return 72000000u / 0u; }
#elif TEST_CASE == 3
/* 位域字段宽度写错：8位字段存进4位掩码的枚举值 */
enum { PLLMUL_MASK = 0xFu };
void bad(void) { volatile uint32_t r = 0; r |= (0x13u & ~PLLMUL_MASK); }
#else
#error "Unknown TEST_CASE"
#endif
