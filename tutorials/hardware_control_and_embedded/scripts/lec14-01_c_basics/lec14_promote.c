/* Lecture 14: integer promotion, conversions, logical vs bitwise.
 * Build: gcc -std=c11 -Wall -Wextra -pedantic -O0
 */
#include <stdio.h>
#include <stdint.h>

int main(void) {
    printf("=== 1. narrow types are promoted before arithmetic ===\n");
    uint8_t a = 200, b = 100;
    int sum_int = a + b;
    uint8_t sum_u8 = (uint8_t)(a + b);
    printf("a+b as int=%d, stored back into uint8_t=%u\n",
           sum_int, (unsigned)sum_u8);

    printf("=== 2. signed vs unsigned comparison ===\n");
    printf("-1 < 1   -> %d\n", -1 < 1);
    printf("-1 < 1u  -> %d\n", -1 < 1u);

    printf("=== 3. logical vs bitwise ===\n");
    unsigned x = 0x0Fu, y = 0xF0u;
    printf("0x0F && 0xF0 = %d\n", x && y);
    printf("0x0F &  0xF0 = 0x%02X\n", x & y);
    printf("!0 = %d, !5 = %d\n", !0, !5);

    printf("=== 4. precedence: == binds tighter than & ===\n");
    unsigned flags = 0x04u, mask = 0x04u;
    printf("flags & mask == mask   -> %u\n", flags & mask == mask);
    printf("(flags & mask) == mask -> %u\n", (flags & mask) == mask);

    printf("=== 5. sizeof of a character constant in C ===\n");
    printf("sizeof('A')=%zu sizeof(char)=%zu\n", sizeof('A'), sizeof(char));
    return 0;
}
