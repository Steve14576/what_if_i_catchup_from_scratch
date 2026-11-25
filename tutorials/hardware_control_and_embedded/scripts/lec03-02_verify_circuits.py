"""第 03 讲数值核对：单回路、串并联、分压带载、内阻、戴维南、表内阻。

对应讲义：../03_电压电流功率与基本电路.md 第 3—8 节。
只用标准库，目标 < 1 秒。输出 ASCII。
"""

from __future__ import annotations

import sys
import time


def close(actual: float, expected: float, rel: float = 1e-6) -> bool:
    return abs(actual - expected) <= rel * max(1.0, abs(expected))


def exp_loop() -> list[bool]:
    print("=== EXP1: one loop, 5 V across R ===")
    ok = []
    for r, i_expect, p_expect in [(100.0, 0.05, 0.25), (10.0, 0.5, 2.5)]:
        i = 5.0 / r
        p = 5.0 * i
        good = close(i, i_expect) and close(p, p_expect)
        ok.append(good)
        print(f"[{'OK' if good else 'FAIL'}] R={r:g} ohm -> I={i*1000:.2f} mA, P={p:.3f} W")
    print("    same source, different load: current and power are set by both sides")
    return ok


def exp_series() -> list[bool]:
    print("=== EXP2: series 1k + 2k on 5 V ===")
    r1, r2, us = 1000.0, 2000.0, 5.0
    i = us / (r1 + r2)
    u1, u2 = i * r1, i * r2
    ok = close(i, 1.6666667e-3, 1e-4) and close(u1, 1.6666667) and close(u2, 3.3333333)
    print(f"[{'OK' if ok else 'FAIL'}] I={i*1e3:.4f} mA, U1={u1:.4f} V, U2={u2:.4f} V")
    print(f"    check: U1+U2={u1+u2:.4f} V equals 5 V; same current through both")
    return [ok]


def exp_parallel() -> list[bool]:
    print("=== EXP3: parallel 1k and 2k on 5 V ===")
    r1, r2, us = 1000.0, 2000.0, 5.0
    req = r1 * r2 / (r1 + r2)
    it = us / req
    i1, i2 = us / r1, us / r2
    ok = close(req, 666.6667) and close(it, 7.5e-3) and close(i1, 5e-3) and close(i2, 2.5e-3)
    print(f"[{'OK' if ok else 'FAIL'}] Req={req:.2f} ohm, Itotal={it*1e3:.3f} mA, I1={i1*1e3:.3f} mA, I2={i2*1e3:.3f} mA")
    print(f"    check: I1+I2={((i1+i2)*1e3):.3f} mA; same voltage across both")
    return [ok]


def exp_divider_loading() -> list[bool]:
    print("=== EXP4: divider 10k/10k, 5 V, with and without 10k load ===")
    us, r1, r2, rl = 5.0, 10000.0, 10000.0, 10000.0
    u_open = us * r2 / (r1 + r2)
    r_par = r2 * rl / (r2 + rl)
    u_load = us * r_par / (r1 + r_par)
    ok = close(u_open, 2.5) and close(u_load, 5.0 * 5000.0 / 15000.0)
    print(f"[{'OK' if ok else 'FAIL'}] unloaded Uout={u_open:.4f} V; loaded Uout={u_load:.4f} V")
    print(f"    drop: {(u_open-u_load)/u_open*100:.2f}% of the unloaded value")
    print("    the formula assumes nothing else is connected at the output node")
    return [ok]


def exp_real_source() -> list[bool]:
    print("=== EXP5: real source Us=5 V, Rs=10 ohm ===")
    us, rs = 5.0, 10.0
    ok = []
    for r, i_expect, u_expect in [(100.0, 5.0 / 110.0, 5.0 * 100.0 / 110.0),
                                  (10.0, 5.0 / 20.0, 2.5)]:
        i = us / (rs + r)
        u = us - i * rs
        good = close(i, i_expect) and close(u, u_expect)
        ok.append(good)
        print(f"[{'OK' if good else 'FAIL'}] R={r:g} ohm -> I={i*1e3:.3f} mA, terminal U={u:.4f} V")
    print("    terminal voltage falls as load current rises; it is not a fixed 5 V")
    return ok


def exp_thevenin() -> list[bool]:
    print("=== EXP6: Thevenin of 5 V + 1k/1k divider, seen from R2 ===")
    us, r1, r2 = 5.0, 1000.0, 1000.0
    uoc = us * r2 / (r1 + r2)
    isc = us / r1
    rth = uoc / isc
    rl = 500.0
    u_model = uoc * rl / (rth + rl)
    # direct nodal solution: (5-u)/1000 = u/1000 + u/500
    u_direct = 5.0 * (1.0 / 1000.0) / (1.0 / 1000.0 + 1.0 / 1000.0 + 1.0 / 500.0)
    ok = close(rth, r1 * r2 / (r1 + r2)) and close(u_model, u_direct, 1e-9)
    print(f"[{'OK' if ok else 'FAIL'}] Uoc={uoc:.4f} V, Isc={isc*1e3:.3f} mA, Rth={rth:.2f} ohm")
    print(f"    load 500 ohm: model U={u_model:.6f} V, direct nodal U={u_direct:.6f} V")
    print("    equal results: Thevenin model and full circuit agree at the terminals")
    return [ok]


def exp_meter_loading() -> list[bool]:
    print("=== EXP7: voltmeter 10 M ohm across R2 = 10k ===")
    r1, r2, rm, us = 10000.0, 10000.0, 10e6, 5.0
    r_par = r2 * rm / (r2 + rm)
    u_true = us * r2 / (r1 + r2)
    u_meas = us * r_par / (r1 + r_par)
    err = (u_meas - u_true) / u_true * 100.0
    ok = close(err, -0.05, 1e-4)
    print(f"[{'OK' if ok else 'FAIL'}] true={u_true:.6f} V, measured={u_meas:.6f} V, error={err:+.4f}%")
    print("    a high-impedance meter barely disturbs this divider; a low-impedance one would not")
    return [ok]


def main() -> int:
    start = time.perf_counter()
    results: list[bool] = []
    for function in [exp_loop, exp_series, exp_parallel, exp_divider_loading,
                     exp_real_source, exp_thevenin, exp_meter_loading]:
        results += function()
    print(f"all_checks: {sum(results)}/{len(results)}")
    print(f"runtime_seconds: {time.perf_counter() - start:.4f}")
    print("limit: arithmetic checks on ideal models; no physical circuit was built")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
