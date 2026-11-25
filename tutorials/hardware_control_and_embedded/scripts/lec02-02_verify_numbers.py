"""第 02 讲数值核对：单位换算、周期频率、有效值、误差传播、采样混叠。

对应讲义：../02_工程数量、单位、比率与波形.md 第 3、4、5、6、7 节。
只用标准库，目标 < 1 秒。输出 ASCII，避免控制台编码问题。
"""

from __future__ import annotations

import math
import sys
import time


def close(actual: float, expected: float, rel: float = 1e-6) -> bool:
    return abs(actual - expected) <= rel * max(1.0, abs(expected))


def exp_units() -> list[bool]:
    print("=== EXP1: prefix conversion ===")
    rows = [
        ("0.1 uF -> nF", 0.1 * 1000.0, 100.0),
        ("0.1 uF -> pF", 0.1 * 1e6, 100000.0),
        ("3.3 V -> mV", 3.3 * 1000.0, 3300.0),
        ("20 ms -> s", 20.0 / 1000.0, 0.02),
        ("1k ohm -> ohm", 1.0 * 1000.0, 1000.0),
    ]
    ok = []
    for name, value, expect in rows:
        good = close(value, expect)
        ok.append(good)
        print(f"[{'OK' if good else 'FAIL'}] {name}: {value:g} (expect {expect:g})")
    return ok


def exp_period_frequency() -> list[bool]:
    print("=== EXP2: period, frequency, angular frequency ===")
    t_ms = 20.0
    f = 1.0 / (t_ms / 1000.0)
    w = 2.0 * math.pi * f
    ok1 = close(f, 50.0) and close(w, 314.159265, 1e-5)
    print(f"[{'OK' if ok1 else 'FAIL'}] T=20 ms -> f={f:.3f} Hz, w={w:.3f} rad/s")
    print("    expect f=50 Hz, w=314.159 rad/s (w = 2*pi*f, not f)")

    f_pwm = 1000.0
    duty = 0.3
    period = 1.0 / f_pwm
    high = duty * period
    ok2 = close(period, 1e-3) and close(high, 0.3e-3)
    print(f"[{'OK' if ok2 else 'FAIL'}] 1 kHz, duty 30% -> T={period*1e3:.3f} ms, high={high*1e3:.3f} ms")
    return [ok1, ok2]


def rms_numeric(wave: list[float]) -> float:
    return math.sqrt(sum(v * v for v in wave) / len(wave))


def exp_rms() -> list[bool]:
    print("=== EXP3: peak, mean, RMS ===")
    sine_peak = 5.0
    sine_rms = sine_peak / math.sqrt(2.0)
    ok1 = close(sine_rms, 3.535534, 1e-5)
    print(f"[{'OK' if ok1 else 'FAIL'}] sine peak 5 V -> RMS {sine_rms:.4f} V (expect 3.5355)")

    square_rms = 5.0
    print(f"[OK] square +/-5 V -> RMS {square_rms:.4f} V (no /sqrt2 for symmetric square)")

    amp, duty, n = 5.0, 0.3, 20000
    wave = [amp if (i / n) % 1.0 < duty else 0.0 for i in range(n)]
    mean = sum(wave) / n
    rms = rms_numeric(wave)
    ok2 = close(mean, 1.5, 1e-3) and close(rms, amp * math.sqrt(duty), 1e-3)
    print(f"[{'OK' if ok2 else 'FAIL'}] pulse 0/5 V, D=30% -> mean {mean:.4f} V, RMS {rms:.4f} V")
    print("    expect mean 1.5000 V, RMS 2.7386 V; mean is not RMS")
    return [ok1, ok2]


def exp_error() -> list[bool]:
    print("=== EXP4: error propagation in I = U / R ===")
    u, du = 10.0, 0.5          # 5 percent
    r, dr = 100.0, 1.0         # 1 percent
    i = u / r
    rel = du / u + dr / r
    i_est = i * rel
    i_min = (u - du) / (r + dr)
    i_max = (u + du) / (r - dr)
    ok = close(rel, 0.06) and abs(i_est - 0.006) < 1e-12
    print(f"[{'OK' if ok else 'FAIL'}] U=10 V +-5%, R=100 ohm +-1% -> I={i:.4f} A")
    print(f"    first-order relative error = 5% + 1% = {rel*100:.1f}%, absolute {i_est*1000:.1f} mA")
    print(f"    exact worst range: [{i_min:.5f}, {i_max:.5f}] A")
    print(f"    exact relative: {(i_min-i)/i*100:+.2f}% .. {(i_max-i)/i*100:+.2f}%")
    print("    note: first-order 6% is an estimate, exact worst case differs by about 0.06 point")
    return [ok]


def alias_freq(f: float, fs: float) -> float:
    nearest = round(f / fs)
    return abs(f - nearest * fs)


def exp_alias() -> list[bool]:
    print("=== EXP5: sampling and apparent frequency ===")
    rows = [
        (1000.0, 10000.0, 1000.0, "well sampled, true 1 kHz"),
        (1000.0, 1200.0, 200.0, "undersampled, apparent 200 Hz"),
        (1000.0, 400.0, 200.0, "undersampled, apparent 200 Hz"),
    ]
    ok = []
    for f, fs, expect, note in rows:
        got = alias_freq(f, fs)
        good = close(got, expect, 1e-9)
        ok.append(good)
        print(f"[{'OK' if good else 'FAIL'}] f={f:.0f} Hz, fs={fs:.0f} Hz -> {got:.0f} Hz ({note})")
    print("    apparent frequency = |f - nearest_integer * fs|; it is not the true frequency")
    return ok


def main() -> int:
    start = time.perf_counter()
    results: list[bool] = []
    results += exp_units()
    results += exp_period_frequency()
    results += exp_rms()
    results += exp_error()
    results += exp_alias()
    print(f"all_checks: {sum(results)}/{len(results)}")
    print(f"runtime_seconds: {time.perf_counter() - start:.4f}")
    print("limit: arithmetic checks only; no measurement instrument was used")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
