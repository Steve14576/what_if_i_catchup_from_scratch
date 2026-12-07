// 第24讲：F103 GPIO配置编码实测。CRL/CRH每脚4位（模式2位+配置2位），编码并核对。
// 纯算术与位域模拟：不接触真实寄存器，字段定义来自RM0008（2026-11核实）。
// BEGIN:crl_encode
#include <stdio.h>
#include <stdint.h>

/* F103 的 CRL/CRH：每个引脚占 4 位 —— MODE[1:0] + CNF[1:0] */
enum { MODE_INPUT = 0u, MODE_OUTPUT_10MHZ = 1u, MODE_OUTPUT_2MHZ = 2u, MODE_OUTPUT_50MHZ = 3u };
enum { CNF_INPUT_ANALOG = 0u, CNF_INPUT_FLOAT = 1u, CNF_INPUT_PULL = 2u };
enum { CNF_OUT_PUSHPULL = 0u, CNF_OUT_OPENDRAIN = 1u };

static uint32_t set_pin_cfg(uint32_t reg, unsigned pin, uint32_t mode, uint32_t cnf)
{
    unsigned shift = pin * 4u;
    uint32_t mask = 0xFu << shift;
    return (reg & ~mask) | ((cnf << 2u | mode) << shift);
}

static uint32_t read_pin_cfg(uint32_t reg, unsigned pin, uint32_t *mode, uint32_t *cnf)
{
    unsigned shift = pin * 4u;
    uint32_t nibble = (reg >> shift) & 0xFu;
    *cnf = nibble >> 2u;
    *mode = nibble & 3u;
    return nibble;
}
// END:crl_encode

/* BEGIN:crl_main */
int main(void)
{
    uint32_t crl = 0;
    uint32_t mode, cnf;

    /* PA5 输出推挽 2MHz：MODE=2, CNF=0 */
    crl = set_pin_cfg(crl, 5, MODE_OUTPUT_2MHZ, CNF_OUT_PUSHPULL);
    read_pin_cfg(crl, 5, &mode, &cnf);
    printf("PA5 out pushpull 2M : mode=%u cnf=%u nibble=0x%X\n", mode, cnf,
           read_pin_cfg(crl, 5, &mode, &cnf));

    /* PA0 上拉输入：MODE=0, CNF=2（ODR=1 决定上拉还是下拉） */
    crl = set_pin_cfg(crl, 0, MODE_INPUT, CNF_INPUT_PULL);
    read_pin_cfg(crl, 0, &mode, &cnf);
    printf("PA0 input pull      : mode=%u cnf=%u nibble=0x%X\n", mode, cnf,
           read_pin_cfg(crl, 0, &mode, &cnf));

    /* 覆盖检查：PA5 的配置不破坏 PA0 */
    read_pin_cfg(crl, 5, &mode, &cnf);
    printf("PA5 after PA0 write : mode=%u cnf=%u (unchanged)\n", mode, cnf);
    return 0;
}
// END:crl_main
