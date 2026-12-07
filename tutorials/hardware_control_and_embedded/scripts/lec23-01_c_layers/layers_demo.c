// 第23讲：同一件"点亮引脚"的三层写法模拟。真实芯片上寄存器组在0x48000000等基址，
// 本程序用普通结构体扮演寄存器以在宿主核对三层写法产生相同的寄存器序列。
#include <stdio.h>
#include <stdint.h>

/* ---------- 第20讲形态的模拟寄存器组 ---------- */
enum { MODER_OFFSET = 0x00, BSRR_OFFSET = 0x18 };

enum { MODER_OUTPUT = 1u, PIN5 = 1u << 5, BR5 = 1u << 21, BS5 = 1u << 5 };

struct GPIO_regs {
    volatile uint32_t MODER;
    volatile uint32_t OTYPER;
    volatile uint32_t OSPEEDR;
    volatile uint32_t PUPDR;
    volatile uint32_t IDR;
    volatile uint32_t ODR;
    volatile uint32_t BSRR;
};
static struct GPIO_regs gpio;   /* 真实芯片上这是外设基址映射 */

static void dump(const char *who)
{
    printf("%-28s MODER=0x%X BSRR=0x%X\n", who, gpio.MODER, gpio.BSRR);
}

/* ---------- 写法一：直接操作寄存器（第20讲形态） ---------- */
static void led_direct(void)
{
    gpio.MODER = (gpio.MODER & ~(3u << 10)) | (MODER_OUTPUT << 10);
    gpio.BSRR = BS5;
    dump("direct register");
    gpio.BSRR = BR5;
    dump("direct register");
}

/* ---------- 写法二：LL式薄封装（每个函数几乎一行寄存器写入） ---------- */
static void LL_GPIO_SetPinMode5(void)
{
    gpio.MODER = (gpio.MODER & ~(3u << 10)) | (MODER_OUTPUT << 10);
}
static void LL_GPIO_SetPin5(void)
{
    gpio.BSRR = BS5;
}
static void LL_GPIO_ResetPin5(void)
{
    gpio.BSRR = BR5;
}

static void led_ll(void)
{
    LL_GPIO_SetPinMode5();
    LL_GPIO_SetPin5();
    dump("LL thin wrapper");
    LL_GPIO_ResetPin5();
    dump("LL thin wrapper");
}

/* ---------- 写法三：HAL式（初始化结构体 + 句柄 + 统一函数名） ---------- */
struct GPIO_InitTypeDef {
    uint32_t Pin;
    uint32_t Mode;
};
#define GPIO_PIN_5  PIN5
#define GPIO_MODE_OUTPUT  MODER_OUTPUT
#define GPIOA  (&gpio)

static void HAL_GPIO_Init(struct GPIO_regs *port, const struct GPIO_InitTypeDef *init)
{
    /* HAL内部替你算掩码、写寄存器：跨系列时这里的代码不同，调用形态相同 */
    (void)init->Pin;
    port->MODER = (port->MODER & ~(3u << 10)) | ((init->Mode & 3u) << 10);
}
static void HAL_GPIO_WritePin(struct GPIO_regs *port, uint32_t pin, uint32_t val)
{
    port->BSRR = val ? pin : (pin << 16);
}

static void led_hal(void)
{
    struct GPIO_InitTypeDef init = {GPIO_PIN_5, GPIO_MODE_OUTPUT};
    HAL_GPIO_Init(GPIOA, &init);
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, 1);
    dump("HAL abstraction");
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, 0);
    dump("HAL abstraction");
}

// BEGIN:layers_main
int main(void)
{
    led_direct();
    gpio.MODER = 0; gpio.BSRR = 0;   /* 复位模拟，让三种写法从同一状态出发 */
    led_ll();
    gpio.MODER = 0; gpio.BSRR = 0;
    led_hal();
    return 0;
}
// END:layers_main
