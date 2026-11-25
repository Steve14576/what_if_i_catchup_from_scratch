/* Lecture 14: masks, fields and signed results, using the ADS1115 config.
 * Field layout from SBAS444E section 8.1.3 (ADS1115 config register).
 * Build: gcc -std=c11 -Wall -Wextra -pedantic -O0
 */
#include <stdio.h>
#include <stdint.h>

#define ADS_MUX_MASK   0x7000u
#define ADS_MUX_SHIFT  12
#define ADS_PGA_MASK   0x0E00u
#define ADS_PGA_SHIFT  9
#define ADS_MODE_MASK  0x0100u
#define ADS_MODE_SHIFT 8
#define ADS_DR_MASK    0x00E0u
#define ADS_DR_SHIFT   5

int main(void) {
    uint16_t config = 0x8583u; /* reset value from the datasheet */

    printf("=== 1. read fields out of one register ===\n");
    printf("config=0x%04X (%u)\n", config, (unsigned)config);
    printf("MUX=%u PGA=%u MODE=%u DR=%u\n",
           (config & ADS_MUX_MASK) >> ADS_MUX_SHIFT,
           (config & ADS_PGA_MASK) >> ADS_PGA_SHIFT,
           (config & ADS_MODE_MASK) >> ADS_MODE_SHIFT,
           (config & ADS_DR_MASK) >> ADS_DR_SHIFT);

    printf("=== 2. clear then set each field ===\n");
    uint16_t target = config;
    target = (uint16_t)((target & ~ADS_MUX_MASK) | (4u << ADS_MUX_SHIFT));
    target = (uint16_t)((target & ~ADS_PGA_MASK) | (0u << ADS_PGA_SHIFT));
    target = (uint16_t)((target & ~ADS_DR_MASK) | (4u << ADS_DR_SHIFT));
    printf("target=0x%04X\n", target);
    printf("MUX=%u PGA=%u MODE=%u DR=%u\n",
           (target & ADS_MUX_MASK) >> ADS_MUX_SHIFT,
           (target & ADS_PGA_MASK) >> ADS_PGA_SHIFT,
           (target & ADS_MODE_MASK) >> ADS_MODE_SHIFT,
           (target & ADS_DR_MASK) >> ADS_DR_SHIFT);

    printf("=== 3. OR without clearing keeps the old bits ===\n");
    uint16_t old_mux4 = (uint16_t)((0x8583u & ~ADS_MUX_MASK) | (4u << ADS_MUX_SHIFT));
    uint16_t wrong = (uint16_t)(old_mux4 | (3u << ADS_MUX_SHIFT));
    printf("old MUX=4, OR with 3 -> 0x%04X MUX=%u\n",
           wrong, (wrong & ADS_MUX_MASK) >> ADS_MUX_SHIFT);

    printf("=== 4. signed result and scaling ===\n");
    int16_t raw_neg = (int16_t)0xFFFFu;
    int16_t raw_min = (int16_t)0x8000u;
    int16_t raw_pos = (int16_t)0x7FFFu;
    printf("0xFFFF->%d 0x8000->%d 0x7FFF->%d\n", raw_neg, raw_min, raw_pos);
    printf("raw=32767 at +/-6.144V -> %.6f V\n",
           (double)raw_pos * 6.144 / 32768.0);

    printf("=== 5. sign extension of a narrow signed type ===\n");
    int8_t small = -1;
    printf("int8_t -1 -> unsigned byte 0x%02X, widened int %d\n",
           (unsigned)(uint8_t)small, (int)small);

    printf("=== 6. shift with unsigned, no sign ambiguity ===\n");
    printf("1u<<31=0x%08X\n", 1u << 31);
    printf("(1u<<4)|(1u<<0)=0x%02X\n", (1u << 4) | (1u << 0));
    return 0;
}
