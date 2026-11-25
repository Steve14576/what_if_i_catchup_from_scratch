/* Lecture 14: signed overflow is undefined, not defined wraparound.
 * Build twice: plain (-O0), and with -ftrapv.
 * Do not use this file as a pattern for production code.
 */
#include <stdio.h>

int main(void) {
    int x = 2147483647;
    x = x + 1;
    printf("%d\n", x);
    return 0;
}
