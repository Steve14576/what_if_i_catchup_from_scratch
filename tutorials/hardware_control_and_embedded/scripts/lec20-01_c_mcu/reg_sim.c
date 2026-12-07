// 第20讲：外设寄存器操作的代码形态模拟。
// 真实芯片上 reg 组映射到外设基址，写 CTRL 触发硬件动作、STATUS 由硬件置位；
// 本程序由普通 C 代码顺序扮演硬件置位动作，仅为代码形态演示，不是真实外设。
// BEGIN:reg_sim
#include <stdio.h>
#include <stdint.h>

enum { CTRL_OFFSET = 0x00, STATUS_OFFSET = 0x04, DATA_OFFSET = 0x08 };

enum { CTRL_START = 1u << 0, CTRL_ENABLE = 1u << 4 };
enum { STATUS_READY = 1u << 0, STATUS_OVERRUN = 1u << 3 };

struct ADC_regs {
    volatile uint32_t CTRL;
    volatile uint32_t STATUS;
    volatile uint32_t DATA;
};

static struct ADC_regs adc;   /* 真实芯片上这是外设基址处的映射，不是普通变量 */

static void hardware_side(void)   /* 这里顺序扮演硬件：真实芯片由电路自动完成 */
{
    if ((adc.CTRL & CTRL_START) != 0u) {
        adc.DATA = 0x0ABCu;
        adc.STATUS |= STATUS_READY;
    }
}

int main(void)
{
    adc.CTRL = CTRL_ENABLE;               /* 使能外设：先清后置的写形态 */
    adc.CTRL |= CTRL_START;               /* 置启动位：读改写，真实芯片上触发转换 */
    printf("status=0x%X (waiting)\n", (unsigned)adc.STATUS);
    hardware_side();                      /* 真实驱动这里是 while (!(STATUS & READY)) {} */
    if ((adc.STATUS & STATUS_READY) != 0u) {
        printf("data=0x%X status=0x%X\n", (unsigned)adc.DATA, (unsigned)adc.STATUS);
        adc.STATUS &= ~STATUS_READY;      /* 写1清零的标志：用完归还 */
    }
    return 0;
}
// END:reg_sim
