"""第 05 讲第 9 节案例核对：RC 定时、限流检测、掉电保持。目标 < 1 秒。

对应讲义：../05_电阻电容电感与实际参数.md 第 9 节。
全部为教学假设值，不对应具体器件。
"""

from __future__ import annotations

import math
import sys
import time


def close(actual: float, expected: float, rel: float = 1e-4) -> bool:
    return abs(actual - expected) <= rel * max(1.0, abs(expected))


def exp_rc_timing() -> list[bool]:
    print("=== EXP1: RC timing, 1 uF + 1 Mohm, threshold 2.5 V ===")
    r, c, us, uth = 1e6, 1e-6, 5.0, 2.5
    tau = r * c
    t = -tau * math.log(1 - uth / us)
    ok = close(tau, 1.0) and close(t, 0.693147, 1e-4)
    print(f"[{'OK' if ok else 'FAIL'}] tau={tau:.4f} s, time to 2.5 V = {t:.6f} s")
    print("    the delay is not tau unless the threshold is 63.2 percent of the supply")
    for tol_r, tol_c in [(0.01, 0.05)]:
        t_fast = -tau * (1 - tol_r) * (1 - tol_c) * math.log(1 - uth / us)
        t_slow = -tau * (1 + tol_r) * (1 + tol_c) * math.log(1 - uth / us)
        print(f"    R +-{tol_r*100:.0f}%, C +-{tol_c*100:.0f}% -> [{t_fast:.4f}, {t_slow:.4f}] s")
    return [ok]


def exp_sense_resistor() -> list[bool]:
    print("=== EXP2: 0.1 ohm sense resistor at 2 A ===")
    r, i = 0.1, 2.0
    u = i * r
    p = i * i * r
    ok = close(u, 0.2) and close(p, 0.4)
    print(f"[{'OK' if ok else 'FAIL'}] drop={u:.3f} V, power={p:.3f} W")
    print("    a 1 W resistor gives 2.5x margin; the 0.2 V signal still needs amplification")
    return [ok]


def exp_hold_up() -> list[bool]:
    print("=== EXP3: hold-up 100 ms, 5 V to 4.5 V, 100 mA ===")
    i_load, dt = 0.1, 0.1
    u1, u2 = 5.0, 4.5
    c = i_load * dt / (u1 - u2)
    e = 0.5 * c * (u1 * u1 - u2 * u2)
    p_avg = e / dt
    ok = close(c, 0.02) and close(e, 0.0475) and close(p_avg, 0.475, 1e-3)
    print(f"[{'OK' if ok else 'FAIL'}] C = I*dt/dU = {c*1e6:.0f} uF, stored energy={e:.4f} J, P={p_avg:.3f} W")
    print("    the capacitor is large; leakage and tolerance make the real hold-up shorter")
    return [ok]


def main() -> int:
    start = time.perf_counter()
    results: list[bool] = []
    for function in [exp_rc_timing, exp_sense_resistor, exp_hold_up]:
        results += function()
    print(f"all_checks: {sum(results)}/{len(results)}")
    print(f"runtime_seconds: {time.perf_counter() - start:.4f}")
    print("limit: arithmetic on teaching assumptions; no device was selected")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
