// 第23讲：初始化顺序依赖实测。先配置再使能正确；反过来写入无效。
#include <stdio.h>
#include <stdint.h>

enum { ENABLED = 1u << 0 };

struct UART_sim {
    uint32_t enabled_mask;   /* 模拟时钟门控：1=外设接受配置 */
    uint32_t config;
};

static void write_config(struct UART_sim *u, uint32_t value)
{
    if ((u->enabled_mask & ENABLED) == 0u) {
        printf("  write config=0x%X -> IGNORED (clock gated)\n", value);
        return;
    }
    u->config = value;
    printf("  write config=0x%X -> accepted\n", value);
}

// BEGIN:init_order
int main(void)
{
    struct UART_sim u = {0, 0};

    printf("wrong order (configure before enable):\n");
    write_config(&u, 0x1234u);
    u.enabled_mask |= ENABLED;
    printf("  after enable, config=0x%X (lost)\n", u.config);

    u.enabled_mask = 0; u.config = 0;
    printf("right order (enable first):\n");
    u.enabled_mask |= ENABLED;
    write_config(&u, 0x1234u);
    printf("  config=0x%X (kept)\n", u.config);
    return 0;
}
// END:init_order
