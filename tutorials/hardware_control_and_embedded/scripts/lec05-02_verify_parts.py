"""第 05 讲数值核对：储能、容差、并联 ESR、饱和、放电、降额。目标 < 1 秒。

对应讲义：../05_电阻电容电感与实际参数.md 第 6—9 节。
全部为教学假设值，不对应具体器件；降额曲线是示意，不是 datasheet。
"""

from __future__ import annotations

import math
import sys
import time


def close(actual: float, expected: float, rel: float = 1e-6) -> bool:
    return abs(actual - expected) <= rel * max(1.0, abs(expected))


def exp_cap_energy() -> list[bool]:
    print("=== EXP1: capacitor energy, E = 0.5*C*U^2 ===")
    ok = []
    for c, u, expect in [(100e-6, 5.0, 1.25e-3), (1000e-6, 12.0, 72e-3), (4700e-6, 24.0, 1.3536)]:
        e = 0.5 * c * u * u
        good = close(e, expect, 1e-3)
        ok.append(good)
        print(f"[{'OK' if good else 'FAIL'}] C={c*1e6:.0f} uF, U={u:g} V -> E={e*1e3:.4f} mJ")
    print("    note: 4700 uF at 24 V stores about 1.35 J, enough to be dangerous after power-off")
    return ok


def exp_ind_energy() -> list[bool]:
    print("=== EXP2: inductor energy, E = 0.5*L*I^2 ===")
    ok = []
    for l, i, expect in [(1e-3, 1.0, 0.5e-3), (10e-3, 3.0, 45e-3)]:
        e = 0.5 * l * i * i
        good = close(e, expect, 1e-6)
        ok.append(good)
        print(f"[{'OK' if good else 'FAIL'}] L={l*1e3:.0f} mH, I={i:g} A -> E={e*1e3:.3f} mJ")
    return ok


def exp_tolerance() -> list[bool]:
    print("=== EXP3: divider worst case with 5 percent resistors ===")
    us, r, tol = 5.0, 10e3, 0.05
    u_nom = us * r / (2 * r)
    u_min = us * (r * (1 - tol)) / (r * (1 + tol) + r * (1 - tol))
    u_max = us * (r * (1 + tol)) / (r * (1 - tol) + r * (1 + tol))
    ok = close(u_min, 2.375) and close(u_max, 2.625)
    print(f"[{'OK' if ok else 'FAIL'}] nominal={u_nom:.4f} V, worst range=[{u_min:.4f}, {u_max:.4f}] V")
    print(f"    relative: {(u_min-u_nom)/u_nom*100:+.2f}% .. {(u_max-u_nom)/u_nom*100:+.2f}%")
    return [ok]


def exp_parallel_esr() -> list[bool]:
    print("=== EXP4: two 100 uF, 1 ohm ESR in parallel ===")
    c1, esr1 = 100e-6, 1.0
    c = 2 * c1
    esr = esr1 / 2
    ok = close(c, 200e-6) and close(esr, 0.5)
    print(f"[{'OK' if ok else 'FAIL'}] C={c*1e6:.0f} uF, ESR={esr:.2f} ohm")
    print("    capacitance adds; ESR divides. The ESL path is not halved the same way.")
    return [ok]


def exp_saturation() -> list[bool]:
    print("=== EXP5: inductor saturation changes di/dt ===")
    u, l_nom, l_sat = 5.0, 1e-3, 0.2e-3
    d_nom = u / l_nom
    d_sat = u / l_sat
    ok = close(d_nom, 5000.0) and close(d_sat, 25000.0) and close(d_sat / d_nom, 5.0)
    print(f"[{'OK' if ok else 'FAIL'}] L=1 mH -> di/dt={d_nom:.0f} A/s; L=0.2 mH -> {d_sat:.0f} A/s")
    print("    once saturated, current rises 5x faster for the same voltage")
    return [ok]


def exp_discharge() -> list[bool]:
    print("=== EXP6: discharge 1000 uF through 1 kohm ===")
    c, r = 1000e-6, 1e3
    tau = r * c
    t5 = 5 * tau
    remain = math.exp(-5)
    ok = close(tau, 1.0) and close(remain, 0.006738, 1e-3)
    print(f"[{'OK' if ok else 'FAIL'}] tau={tau:.3f} s, 5*tau={t5:.1f} s, remaining={remain*100:.3f}%")
    print("    after 5 time constants the voltage is still about 0.7 percent; check before touching")
    return [ok]


def exp_derating() -> list[bool]:
    print("=== EXP7: derating example (illustrative curve) ===")
    p_rated = 0.25
    fraction = 0.67
    p_allowed = p_rated * fraction
    ok = close(p_allowed, 0.1675)
    print(f"[{'OK' if ok else 'FAIL'}] 0.25 W at 100 degC -> allowed {p_allowed:.4f} W (illustrative only)")
    print("    a real datasheet gives the actual derating curve and test conditions")
    return [ok]


def main() -> int:
    start = time.perf_counter()
    results: list[bool] = []
    for function in [exp_cap_energy, exp_ind_energy, exp_tolerance, exp_parallel_esr,
                     exp_saturation, exp_discharge, exp_derating]:
        results += function()
    print(f"all_checks: {sum(results)}/{len(results)}")
    print(f"runtime_seconds: {time.perf_counter() - start:.4f}")
    print("limit: arithmetic on teaching assumptions; no device datasheet was used")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
