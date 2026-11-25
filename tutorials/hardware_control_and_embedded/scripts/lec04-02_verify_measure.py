"""第 04 讲数值核对：量程、表内阻、限流、探头负载、地环路。目标 < 1 秒。

对应讲义：../04_仪器测量与通电安全.md 第 2—8 节。
只用标准库。所有阻值、容值都是教学假设，不对应具体仪器型号。
"""

from __future__ import annotations

import math
import sys
import time


def close(actual: float, expected: float, rel: float = 1e-5) -> bool:
    return abs(actual - expected) <= rel * max(1.0, abs(expected))


def exp_range() -> list[bool]:
    print("=== EXP1: range selection ===")
    ok = []
    for voltage, range_v, name in [
        (12.0, 2.0, "2 V range"),
        (12.0, 20.0, "20 V range"),
        (12.0, 200.0, "200 V range"),
    ]:
        status = "OVER" if voltage > range_v else "OK"
        print(f"[{status}] {voltage:.0f} V on {name}")
        if voltage <= range_v:
            ok.append(True)
    print("    the 2 V range is expected to overflow; the other two are expected to fit")
    print("    resolution: 20 V range with 3.5 digits -> 0.01 V; 200 V range -> 0.1 V")
    return ok


def exp_ammeter_burden() -> list[bool]:
    print("=== EXP2: ammeter burden voltage ===")
    us, r, rm = 5.0, 100.0, 0.1
    i_true = us / r
    i_meas = us / (r + rm)
    err = (i_meas - i_true) / i_true * 100.0
    ok = close(err, -0.0999, 1e-3)
    print(f"[{'OK' if ok else 'FAIL'}] true={i_true*1e3:.3f} mA, with 0.1 ohm meter={i_meas*1e3:.3f} mA, error={err:+.3f}%")
    return [ok]


def exp_voltmeter_load() -> list[bool]:
    print("=== EXP3: voltmeter loads a 1 M divider ===")
    us, r1, r2, rm = 5.0, 1e6, 1e6, 10e6
    u_true = us * r2 / (r1 + r2)
    r_par = r2 * rm / (r2 + rm)
    u_meas = us * r_par / (r1 + r_par)
    err = (u_meas - u_true) / u_true * 100.0
    ok = close(err, -4.7619, 1e-3)
    print(f"[{'OK' if ok else 'FAIL'}] true={u_true:.4f} V, measured={u_meas:.4f} V, error={err:+.3f}%")
    print("    same 10 M meter: on a 10 k divider the error was about -0.05 percent")
    return [ok]


def exp_current_limit() -> list[bool]:
    print("=== EXP4: 5 V supply, 0.5 A limit, 5 ohm load ===")
    us, ilim, rl = 5.0, 0.5, 5.0
    i_want = us / rl
    i_actual = ilim
    v_actual = ilim * rl
    p_actual = i_actual * i_actual * rl
    ok = close(i_want, 1.0) and close(v_actual, 2.5) and close(p_actual, 1.25)
    print(f"[{'OK' if ok else 'FAIL'}] load wants {i_want:.2f} A; supply gives {i_actual:.2f} A at {v_actual:.2f} V")
    print(f"    load power = I^2 R = {p_actual:.2f} W; a naive 5 V x 1 A estimate would say 5 W")
    return [ok]


def exp_probe_load() -> list[bool]:
    print("=== EXP5: 10x probe, 1 M in parallel with 10 pF ===")
    rm, cm = 1e6, 10e-12
    ok = []
    for f in [1e3, 1e5, 1e6]:
        zc = 1.0 / (2 * math.pi * f * cm)
        z = 1.0 / math.hypot(1.0 / rm, 1.0 / zc)
        print(f"[OK] f={f/1e3:g} kHz: |Zc|={zc/1e3:.1f} kohm, probe loading={z/1e3:.2f} kohm")
        ok.append(z > 0)
    print("    at 1 kHz the probe is close to 1 M; at 1 MHz it is about 16 k, a heavy load")
    return ok


def exp_ground_loop() -> list[bool]:
    print("=== EXP6: ground potential difference drives current ===")
    ok = []
    for r in [0.01, 0.1]:
        u = 0.1
        i = u / r
        print(f"[OK] Udiff=0.1 V over {r:g} ohm -> I={i:.1f} A (teaching assumption)")
        ok.append(i > 0)
    print("    this is why the probe ground clip must not be put on a non-ground node")
    return ok


def main() -> int:
    start = time.perf_counter()
    results: list[bool] = []
    for function in [exp_range, exp_ammeter_burden, exp_voltmeter_load,
                     exp_current_limit, exp_probe_load, exp_ground_loop]:
        results += function()
    print(f"all_checks: {sum(results)}/{len(results)}")
    print(f"runtime_seconds: {time.perf_counter() - start:.4f}")
    print("limit: arithmetic on teaching assumptions; no instrument was operated")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
