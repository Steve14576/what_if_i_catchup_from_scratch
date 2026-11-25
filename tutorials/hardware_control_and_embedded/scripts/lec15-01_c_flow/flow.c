// 第15讲第2—8节：合法C11控制流、传值与寿命实验，无硬件访问。
#include <stdio.h>
#include <stdbool.h>

// BEGIN:clamp
static int clamp_percent(int value)
{
    if (value < 0) {
        return 0;
    }
    if (value > 100) {
        return 100;
    }
    return value;
}
// END:clamp

static void change_copy(int count)
{
    count += 1;
    printf("parameter=%d\n", count);
}

static int increment(int count)
{
    return count + 1;
}

// BEGIN:recursive
static unsigned sum_down(unsigned n)
{
    if (n == 0u) {
        return 0u;
    }
    return n + sum_down(n - 1u);
}
// END:recursive

// BEGIN:auto_static
static int auto_tick(void)
{
    int count = 0;
    count += 1;
    return count;
}

static int static_tick(void)
{
    static int count = 0;
    count += 1;
    return count;
}
// END:auto_static

// BEGIN:stop_scan
static int stop_scan(void)
{
    for (int round = 0; round < 2; round += 1) {
        for (int channel = 0; channel < 4; channel += 1) {
            if (channel == 2) {
                return -1;
            }
            printf("scan=%d,%d\n", round, channel);
        }
    }
    return 0;
}
// END:stop_scan

// BEGIN:retry_function
static int retry_count(int ready_at, int limit)
{
    int attempts = 0;
    while (attempts < limit) {
        attempts += 1;
        if (attempts == ready_at) {
            return attempts;
        }
    }
    return -1;
}
// END:retry_function

int main(void)
{
    // BEGIN:branches
    {
        int mv = 3000;
        int read_status = 0;
        if (read_status != 0) {
            puts("read failed");
        } else if (mv >= 3000) {
            puts("alarm");
        } else {
            puts("normal");
        }
        bool fresh = true;
        bool high = fresh && (mv >= 3000);
        int alarm = high ? 1 : 0;
        printf("bool high=%d alarm=%d\n", high, alarm);
    }
    // END:branches

    // BEGIN:status_switch
    {
        enum ReadState { READ_OK, READ_RETRY, READ_FAILED };
        enum ReadState state = READ_RETRY;
        switch (state) {
        case READ_OK:
            puts("use value");
            break;
        case READ_RETRY:
            puts("retry");
            break;
        case READ_FAILED:
            puts("report failure");
            break;
        default:
            puts("unknown state");
            break;
        }
        puts("after switch");
    }
    // END:status_switch

    // BEGIN:fallthrough
    {
        int command = 0;
        switch (command) {
        case 0:
            puts("configure");
            /* fall through */
        case 1:
            puts("convert");
            break;
        default:
            puts("reject command");
            break;
        }
    }
    // END:fallthrough

    // BEGIN:for_count
    {
        int count = 0;
        for (int channel = 0; channel < 4; channel += 1) {
            printf("channel=%d\n", channel);
            count += 1;
        }
        printf("count=%d\n", count);
    }
    // END:for_count

    // BEGIN:for_reverse
    {
        for (unsigned remaining = 4; remaining > 0; remaining -= 1) {
            unsigned channel = remaining - 1;
            printf("reverse=%u\n", channel);
        }
        for (int channel = 0; channel < 4; channel += 2) {
            printf("step=%d\n", channel);
        }
    }
    // END:for_reverse

    // BEGIN:skip_for
    {
        for (int channel = 0; channel < 4; channel += 1) {
            if (channel == 1) {
                continue;
            }
            printf("accepted=%d\n", channel);
        }
    }
    // END:skip_for

    // BEGIN:retry_loop
    {
        int attempts = 0;
        bool ready = false;
        while (attempts < 3 && !ready) {
            attempts += 1;
            ready = (attempts == 2);
            printf("try=%d ready=%d\n", attempts, ready);
        }
    }
    // END:retry_loop

    // BEGIN:while_do
    {
        int while_count = 0;
        while (while_count < 0) {
            while_count += 1;
        }
        int do_count = 0;
        do {
            do_count += 1;
        } while (do_count < 0);
        printf("while=%d do=%d\n", while_count, do_count);
    }
    // END:while_do

    // BEGIN:switch_in_for
    {
        for (int channel = 0; channel < 3; channel += 1) {
            switch (channel) {
            case 1:
                continue;
            case 2:
                break;
            default:
                printf("default=%d\n", channel);
                break;
            }
            printf("tail=%d\n", channel);
        }
    }
    // END:switch_in_for

    // BEGIN:nested_break
    {
        for (int round = 0; round < 2; round += 1) {
            for (int channel = 0; channel < 3; channel += 1) {
                if (channel == 1) {
                    break;
                }
                printf("pair=%d,%d\n", round, channel);
            }
            printf("round complete=%d\n", round);
        }
    }
    // END:nested_break

    // BEGIN:short_circuit
    {
        int checks = 0;
        bool enabled = false;
        bool result = enabled && (++checks > 0);
        printf("short checks=%d result=%d\n", checks, result);
    }
    // END:short_circuit

    // BEGIN:goto_done
    {
        int status = 0;
        int failed = 1;
        if (failed) {
            status = -1;
            goto done;
        }
        puts("process value");
    done:
        printf("finish status=%d\n", status);
    }
    // END:goto_done

    // BEGIN:value_call
    {
        int count = 4;
        change_copy(count);
        printf("caller=%d\n", count);
        count = increment(count);
        printf("assigned caller=%d\n", count);
    }
    // END:value_call

    // BEGIN:shadow_block
    {
        int channel = 2;
        {
            int channel = 9;
            printf("inner=%d\n", channel);
        }
        printf("outer=%d\n", channel);
    }
    // END:shadow_block

    int a1 = auto_tick();
    int a2 = auto_tick();
    int s1 = static_tick();
    int s2 = static_tick();
    printf("auto=%d,%d static=%d,%d\n", a1, a2, s1, s2);
    printf("clamp=%d,%d,%d\n", clamp_percent(-5), clamp_percent(40), clamp_percent(130));
    printf("recursive=%u\n", sum_down(5u));
    printf("retry success=%d failure=%d zero=%d\n", retry_count(2, 3), retry_count(4, 3), retry_count(2, 0));
    int stopped = stop_scan();
    printf("returned=%d caller continues\n", stopped);
    return 0;
}
