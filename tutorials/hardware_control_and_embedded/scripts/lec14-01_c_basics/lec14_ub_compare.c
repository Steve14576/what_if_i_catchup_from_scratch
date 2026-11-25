/* Lecture 14: the compiler may assume signed overflow never happens.
 * Build twice with -O0 and -O2 and compare the printed word.
 * This is evidence that undefined behaviour has no single answer.
 */
#include <stdio.h>

int main(void) {
    volatile int x = 2147483647;
    if (x + 1 > x) {
        puts("greater");
    } else {
        puts("not greater");
    }
    return 0;
}
