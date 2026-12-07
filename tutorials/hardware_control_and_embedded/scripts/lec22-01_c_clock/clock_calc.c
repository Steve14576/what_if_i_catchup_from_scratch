// 第22讲：F103时钟树配置算术模拟。输入源/倍频/分频，算出各级频率并核上限。
// 纯算术验证：不接触真实寄存器，频率公式与上限来自ST参考手册（2026-11核实）。
// BEGIN:clock_calc
#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>

enum { SRC_HSI = 0, SRC_HSE = 1 };
enum { OK = 0, E_PLL_LIMIT = -1, E_APB1_LIMIT = -2, E_APB2_LIMIT = -3 };

#define HSI_HZ 8000000u          /* 内部RC，出厂约8MHz，精度约1% */
#define HSE_HZ 8000000u          /* 板载晶振（Blue Pill/Nucleo均为8MHz） */
#define SYSCLK_MAX 72000000u     /* F103系统时钟上限 */
#define APB1_MAX 36000000u       /* APB1总线（TIM2-4所在）上限 */
#define APB2_MAX 72000000u       /* APB2总线（TIM1、GPIO、ADC所在）上限 */

struct clock_cfg {
    uint8_t src;        /* SRC_HSI 或 SRC_HSE */
    uint8_t pll_mul;    /* PLL倍频 2..16 */
    uint8_t ahb_div;    /* AHB分频 1,2,4,... */
    uint8_t apb1_div;   /* APB1分频 1,2,4,... */
    uint8_t apb2_div;   /* APB2分频 1,2,4,... */
};

struct clock_freq {
    uint32_t src_hz;
    uint32_t sysclk_hz;
    uint32_t ahb_hz;
    uint32_t apb1_hz;
    uint32_t apb2_hz;
    uint32_t tim2_hz;   /* APB1上的定时器时钟（分频!=1时x2规则） */
    uint32_t tim1_hz;   /* APB2上的定时器时钟 */
};

static int solve(const struct clock_cfg *c, struct clock_freq *f)
{
    f->src_hz = (c->src == SRC_HSE) ? HSE_HZ : HSI_HZ;
    f->sysclk_hz = f->src_hz * c->pll_mul;
    if (f->sysclk_hz > SYSCLK_MAX) {
        return E_PLL_LIMIT;
    }
    f->ahb_hz = f->sysclk_hz / c->ahb_div;
    f->apb1_hz = f->ahb_hz / c->apb1_div;
    f->apb2_hz = f->ahb_hz / c->apb2_div;
    if (f->apb1_hz > APB1_MAX) {
        return E_APB1_LIMIT;
    }
    if (f->apb2_hz > APB2_MAX) {
        return E_APB2_LIMIT;
    }
    /* ST规则：APB分频不为1时，该总线上的定时器时钟x2（上限仍为各自定时器极限） */
    f->tim2_hz = (c->apb1_div == 1) ? f->apb1_hz : f->apb1_hz * 2;
    f->tim1_hz = (c->apb2_div == 1) ? f->apb2_hz : f->apb2_hz * 2;
    return OK;
}
// END:clock_calc

/* BEGIN:clock_main */
int main(void)
{
    struct clock_freq f;
    int r;

    /* 经典72MHz配置：HSE 8MHz x9，AHB=SYS，APB1二分频36，APB2全速72 */
    struct clock_cfg c72 = {SRC_HSE, 9, 1, 2, 1};
    r = solve(&c72, &f);
    printf("cfg72: r=%d sys=%u ahb=%u apb1=%u apb2=%u tim2=%u tim1=%u\n",
           r, f.sysclk_hz, f.ahb_hz, f.apb1_hz, f.apb2_hz, f.tim2_hz, f.tim1_hz);

    /* 超限例1：x16=128MHz超SYSCLK上限 */
    struct clock_cfg c_over = {SRC_HSE, 16, 1, 2, 1};
    r = solve(&c_over, &f);
    printf("cfg128: r=%d (expect %d)\n", r, E_PLL_LIMIT);

    /* 超限例2：APB1不分频则72MHz超36MHz上限 */
    struct clock_cfg c_apb1 = {SRC_HSE, 9, 1, 1, 1};
    r = solve(&c_apb1, &f);
    printf("cfg_apb1: r=%d (expect %d)\n", r, E_APB1_LIMIT);

    /* HSI路径：8MHz x6 = 48MHz；48超APB1的36上限，须二分频（tim2仍为x2=48） */
    struct clock_cfg c_hsi = {SRC_HSI, 6, 1, 2, 1};
    r = solve(&c_hsi, &f);
    printf("cfg48: r=%d sys=%u apb1=%u tim2=%u\n",
           r, f.sysclk_hz, f.apb1_hz, f.tim2_hz);
    return (r == 0) ? 0 : 1;
}
// END:clock_main
