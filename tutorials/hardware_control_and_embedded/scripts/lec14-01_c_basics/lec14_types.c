/* Lecture 14: object sizes, ranges, bases, division, floating point.
 * Build: gcc -std=c11 -Wall -Wextra -pedantic -O0
 * Target of this run: x86_64-w64-mingw32 (not AVR, not STM32).
 */
#include <stdio.h>
#include <stdint.h>
#include <limits.h>

int main(void) {
    printf("=== 1. object sizes on this target ===\n");
    printf("sizeof(char)=%zu\n", sizeof(char));
    printf("sizeof(short)=%zu\n", sizeof(short));
    printf("sizeof(int)=%zu\n", sizeof(int));
    printf("sizeof(long)=%zu\n", sizeof(long));
    printf("sizeof(long long)=%zu\n", sizeof(long long));
    printf("sizeof(float)=%zu\n", sizeof(float));
    printf("sizeof(double)=%zu\n", sizeof(double));
    printf("sizeof(void*)=%zu\n", sizeof(void *));

    printf("=== 2. ranges from limits.h ===\n");
    printf("CHAR_BIT=%d\n", CHAR_BIT);
    printf("INT_MAX=%d INT_MIN=%d\n", INT_MAX, INT_MIN);
    printf("UINT_MAX=%u\n", UINT_MAX);
    printf("SHRT_MAX=%d SHRT_MIN=%d\n", SHRT_MAX, SHRT_MIN);
    printf("LONG_MAX=%ld\n", LONG_MAX);

    printf("=== 3. fixed width from stdint.h ===\n");
    printf("INT8_MAX=%d INT16_MAX=%d INT32_MAX=%d\n",
           INT8_MAX, INT16_MAX, INT32_MAX);
    printf("UINT16_MAX=%u\n", (unsigned)UINT16_MAX);
    printf("sizeof(int16_t)=%zu sizeof(int32_t)=%zu\n",
           sizeof(int16_t), sizeof(int32_t));

    printf("=== 4. same value, different bases ===\n");
    unsigned v = 0x8583u;
    printf("decimal=%u hex=0x%04X octal=0%o\n", v, v, v);

    printf("=== 5. integer division truncates toward zero ===\n");
    printf("7/2=%d 7%%2=%d\n", 7 / 2, 7 % 2);
    printf("-7/2=%d -7%%2=%d\n", -7 / 2, -7 % 2);
    printf("1/2=%d 1.0/2=%.1f\n", 1 / 2, 1.0 / 2);

    printf("=== 6. double is not decimal ===\n");
    printf("0.1 as double = %.20f\n", 0.1);
    printf("0.1+0.2 == 0.3 ? %d\n", 0.1 + 0.2 == 0.3);
    printf("sizeof(1)=%zu sizeof(1L)=%zu sizeof(1.0f)=%zu sizeof(1.0)=%zu\n",
           sizeof(1), sizeof(1L), sizeof(1.0f), sizeof(1.0));
    return 0;
}
