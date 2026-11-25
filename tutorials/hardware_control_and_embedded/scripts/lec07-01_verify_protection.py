"""第07讲计算核对，目标 < 2秒；只使用标准库，不操作硬件。

对应：../07_二极管与保护器件.md 第2—9节、作业。
模型：LED固定压降；桥式正弦整流；固定R/L与恒钳位支路；教学脉冲。
所有数值与判据为当场选取，不能作具体器件推荐或硬件安全证明。
--audit 只读检查本讲结构、引用与导览/AA/PLAN，不生成或覆盖旧图。
"""
from __future__ import annotations

import argparse
import math
import re
import time
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
LECTURE = COURSE / "07_二极管与保护器件.md"
CHECKS = 0


def check(condition: bool, message: str) -> None:
    global CHECKS
    CHECKS += 1
    if not condition:
        raise AssertionError(message)


def close(actual: float, expected: float, message: str, tol: float = 1e-9) -> None:
    check(math.isclose(actual, expected, rel_tol=tol, abs_tol=tol), message)


def decay(voltage: float, inductance: float = 0.2, resistance: float = 60,
          initial: float = 0.2) -> tuple[float, float, float]:
    tau = inductance / resistance
    end = tau * math.log1p(resistance * initial / voltage)
    charge = tau * initial - voltage / resistance * end
    return tau, end, voltage * charge


def coil_current(t: float, voltage: float, inductance: float = 0.2,
                 resistance: float = 60, initial: float = 0.2) -> float:
    return max(0.0, (initial + voltage / resistance) * math.exp(-t * resistance / inductance)
               - voltage / resistance)


def led_checks() -> None:
    print("EXP1 LED: Vs=5 V; Vf=2 V; R=390 ohm")
    nominal = (5 - 2) / 390
    close(nominal, 1 / 130, "LED nominal current")
    candidates = [(vs - vf) / r for vs in [4.75, 5.25] for vf in [1.8, 2.2]
                  for r in [390 * 0.95, 390 * 1.05]]
    lowest, highest = min(candidates), max(candidates)
    check(highest < 0.01, "LED teaching limit 10mA")
    worst_power = (5.25 - 1.8) ** 2 / (390 * 0.95)
    print(f"  nominal={nominal * 1000:.6f} mA; corner_range=[{lowest * 1000:.6f},{highest * 1000:.6f}] mA; resistor_Pmax={worst_power:.6f} W")
    close((3.3 - 2) / 330, 0.003939393939, "Q07-01 LED")
    close((3.3 - 2) ** 2 / 330, 0.005121212121, "Q07-01 resistor power")
    # 模型允许改变参数：Vf不是固定的普适常数。
    check((5 - 1.8) / 390 > nominal > (5 - 2.2) / 390, "forward drop sensitivity")


def series_checks() -> None:
    print("EXP2 series reverse-polarity diode: Vs=5 V; load=0.5 A")
    for drop in [0.7, 0.35]:
        output, loss = 5 - drop, 0.5 * drop
        close(output + drop, 5, "series KVL")
        print(f"  Vf={drop:g} V -> output={output:.3f} V; loss={loss:.3f} W")
    close(12 - 0.4, 11.6, "Q07-02 voltage")
    close(0.8 * 0.4, 0.32, "Q07-02 loss")
    check(12 - 0.4 < 11.8, "Q07-02 normal voltage rejected")


def rectifier_checks() -> None:
    print("EXP3 rectification: ideal sine, 6 Vrms, 50 Hz")
    peak = 6 * math.sqrt(2)
    count = 20000
    half = full = bridge = 0.0
    for index in range(count):
        sample = peak * math.sin(2 * math.pi * (index + 0.5) / count)
        half += max(sample, 0)
        full += abs(sample)
        bridge += max(abs(sample) - 1.4, 0)
    close(half / count, peak / math.pi, "half-wave average independent sum", tol=1e-7)
    close(full / count, 2 * peak / math.pi, "full-wave average independent sum", tol=1e-7)
    print(f"  input_peak={peak:.6f} V; ideal_half_avg={half / count:.6f} V; ideal_full_avg={full / count:.6f} V")
    print(f"  bridge_Vf_each=0.7 V -> peak={peak - 1.4:.6f} V; unfiltered_average={bridge / count:.6f} V")
    for cap in [100e-6, 220e-6, 1000e-6]:
        ripple = 0.01 / (100 * cap)
        print(f"  load=10 mA; C={cap * 1e6:g} uF -> small-ripple_estimate={ripple:.6f} V")
    close(0.02 / (100 * 470e-6), 0.425531914894, "Q07-03 ripple")


def coil_checks() -> None:
    print("EXP4 coil clamp: Vs=12 V; L=0.2 H; R=60 ohm; initial=0.2 A")
    stored = 0.5 * 0.2 * 0.2 ** 2
    close(stored, 0.004, "initial inductive energy")
    for voltage in [0.7, 5, 24]:
        tau, end, clamp_energy = decay(voltage)
        count = 8000
        step = end / count
        winding_energy = sum(60 * coil_current((i + 0.5) * step, voltage) ** 2 * step
                             for i in range(count))
        numeric_clamp = sum(voltage * coil_current((i + 0.5) * step, voltage) * step
                            for i in range(count))
        close(numeric_clamp, clamp_energy, "clamp energy independent midpoint sum", tol=1e-9)
        close(winding_energy + numeric_clamp, stored, "energy conservation", tol=1e-9)
        close(coil_current(end, voltage), 0, "current zero endpoint")
        print(f"  clamp={voltage:g} V; zero_time={end * 1000:.6f} ms; switch_node={12 + voltage:.3f} V; clamp_energy={clamp_energy * 1000:.6f} mJ; winding_energy={winding_energy * 1000:.6f} mJ")
    # RK4从微分方程独立求解，不能在过零后继续得到负电流。
    errors = []
    for step in [20e-6, 5e-6, 1e-6]:
        value, when = 0.2, 0.0
        def slope(current: float) -> float:
            return -(60 * current + 0.7) / 0.2
        while when + step < 0.002:
            k1 = slope(value)
            k2 = slope(value + step * k1 / 2)
            k3 = slope(value + step * k2 / 2)
            k4 = slope(value + step * k3)
            value += step * (k1 + 2 * k2 + 2 * k3 + k4) / 6
            when += step
        error = abs(value - coil_current(when, 0.7))
        errors.append(error)
        print(f"  RK4 step={step * 1e6:g} us; error_at_approx_2ms={error:.3e} A")
    check(errors[-1] < 1e-9 and errors[0] < 1e-9, "RK4 vs analytical decay")
    check(decay(0.7)[1] > decay(5)[1] > decay(24)[1], "clamp speed sensitivity")
    close(0.5 * 0.050 * 0.4 ** 2, 0.004, "Q07-04 energy")
    # 电感量假设变化，而电流/电阻固定：所需时间和储能同比变化。
    for factor in [0.5, 1, 2]:
        close(decay(0.7, inductance=0.2 * factor)[1], decay(0.7)[1] * factor, "L sensitivity")


def zener_checks() -> None:
    print("EXP5 shunt zener: Vs=9..12 V; R=1 kohm; Vz=5.1 V")
    for vs in [9, 12]:
        for load in [0.001, 0.005]:
            source_current = (vs - 5.1) / 1000
            residual = source_current - load
            print(f"  Vs={vs:g} V; load={load * 1000:g} mA -> IR={source_current * 1000:.3f} mA; inferred_IZ={residual * 1000:.3f} mA")
            if vs == 9 and load == 0.005:
                check(residual < 0, "zener assumed regulated state impossible")
                close(vs - 1000 * load, 4.0, "unregulated constant current load example")
    close((12 - 5.1) / 1000, 0.0069, "Q07-05 source current")
    close(5.1 * 0.0069, 0.03519, "Q07-05 no-load zener power")
    check((12 - 5.1) / 1000 - 0.008 < 0, "Q07-05 regulated assumption fails")
    close(12 - 1000 * 0.008, 4, "Q07-05 off-zener output")


def tvs_checks() -> None:
    print("EXP6 TVS: illustrative ratings, not a selected component")
    normal, working, clamp, max_pin = 13.2, 15, 24, 20
    check(normal < working, "normal below working voltage")
    check(clamp > max_pin, "working voltage compatibility not enough")
    source, resistance, pulse = 30, 6, 200e-6
    current = (source - clamp) / resistance
    energy = clamp * current * pulse
    close(current, 1, "TVS pulse current")
    close(energy, 0.0048, "TVS rectangular pulse energy")
    print(f"  source=30 V; Rs=6 ohm; clamp=24 V -> I={current:g} A; 200us_energy={energy * 1000:.6f} mJ; protected_pin_limit=20 V -> REJECT")
    print("  normal=13.2 V < working=15 V is only one condition; actual clamp still exceeds 20 V")
    overshoot = 10e-9 * (2 / 2e-9)
    close(overshoot, 10, "layout inductive voltage")
    print(f"  extra_L=10 nH; deltaI=2 A / 2 ns -> L*di/dt={overshoot:g} V (scale estimate)")
    for duration in [100e-6, 200e-6, 1]:
        close(clamp * current * duration, 24 * duration, "pulse duration sensitivity")
    check(24 * current * 1 > energy * 1000, "persistent fault not a short pulse")


def rail_checks() -> None:
    print("EXP7 steering clamp: signal=5 V; R=1 kohm; live rail=3.3 V; Vf=0.3 V")
    live = (5 - (3.3 + 0.3)) / 1000
    off = (5 - 0.3) / 1000
    close(live, 0.0014, "powered rail injection")
    close(off, 0.0047, "initial unpowered rail injection")
    print(f"  rail_live_injection={live * 1000:.3f} mA; rail_initially_0V_injection={off * 1000:.3f} mA")
    for r in [470, 1000, 2200]:
        print(f"  R={r:g} ohm -> powered_injection={(5 - 3.6) / r * 1000:.6f} mA; with_20pF_tau={r * 20e-12 * 1e9:.3f} ns")
    check(off > live, "unpowered rail is worse initially")
    close(1000 * 20e-12, 20e-9, "input series resistor bandwidth tradeoff")


def fuse_checks() -> None:
    print("EXP8 fuse/PPTC: action time and temperature are explicit teaching assumptions")
    first, second = 4 ** 2 * 0.010, 0.5 ** 2 * 2
    close(first, 0.16, "pulse1 I2t")
    close(second, 0.5, "pulse2 I2t")
    print(f"  4A*10ms_I2t={first:.3f} A^2*s; 0.5A*2s_I2t={second:.3f} A^2*s; not a universal melt prediction")
    hold25, factor60, normal = 0.5, 0.70, 0.4
    hold60 = hold25 * factor60
    check(normal <= hold25 and normal > hold60, "PTC rerating can invalidate choice")
    print(f"  assumed_Ihold25={hold25:g} A; assumed_60C_factor={factor60:g}; Ihold60={hold60:.3f} A; normal={normal:g} A -> hold condition not guaranteed")
    fault, clamp, assumed_clear = 1, 24, 0.1
    energy = fault * clamp * assumed_clear
    close(energy, 2.4, "fuse coordination pulse duration")
    check(energy > 0.0048 * 100, "fuse delay can overheat clamp")
    print(f"  assumed_fault=1 A at 24 V; clearing=100 ms -> TVS energy={energy:g} J (requires actual time-current and thermal data)")


def audit() -> None:
    text = LECTURE.read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走", 1)[0]
    for title in ["前置", "预计时间", "一句话定位", "本讲回答什么", "本讲目标", "目标达成", "怎么学这一讲", "真实验证"]:
        check(title in opening, "opening slot")
    headings = list(re.finditer(r"^## (\d+) ", text, re.M))
    check([h.group(1) for h in headings] == [str(i) for i in range(1, 11)], "ordered ten sections")
    for i, heading in enumerate(headings):
        end = headings[i + 1].start() if i + 1 < len(headings) else text.index("## 本讲小结")
        section = text[heading.start():end]
        check(len(re.findall(r"^下一站：", section, re.M)) == 1, "section transition")
    check(len(re.findall(r"^\*\*Q07-\d{2}：", text, re.M)) == 8, "eight exercises")
    check(text.count("**参考答案：**") == 8, "flat answers")
    check(len(re.findall(r"^- \[ \]", text, re.M)) == 5, "goal aligned self-check")
    for forbidden in ["“", "”", "<details>", "\\(", "\\[", "待回填"]:
        check(forbidden not in text, "format and results")
    check(text.count("```") % 2 == 0 and text.count("$$") % 2 == 0, "balanced blocks")
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    check(len(images) == 4, "four referenced figures")
    check([re.search(r"fig(\d+)_", image).group(1) for image in images] == ["1", "2", "3", "4"], "figure first-use order")
    for image in images:
        check((COURSE / image).is_file(), "figure present")
    for script in set(re.findall(r"scripts/lec07-[\w.-]+\.py", text)):
        check((COURSE / script).is_file(), "script reference exists")
    check("没有实物" in text and "当场选取" in text, "evidence scope")
    plan = (COURSE / "PLAN.md").read_text(encoding="utf-8-sig")
    check(bool(re.search(r"^\| 07 \| 二极管与保护器件 .*\| 已写 \|$", plan, re.M)), "PLAN seventh done")
    guide = (COURSE / "00_导览.md").read_text(encoding="utf-8-sig")
    check("状态：7/80" in guide, "guide progress")
    aa = (COURSE / "AA_一览.md").read_text(encoding="utf-8-sig")
    for name in ["续流", "钳位电压", "反向恢复", "保持电流"]:
        check(name in aa, "AA concept")
    print(f"AUDIT lines={len(text.splitlines())}; figures=4; exercises=8; ordered_sections=10")
    print("AUDIT LIMIT: syntax and structure do not prove teaching quality or hardware safety")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", action="store_true", help="数值核对后只读检查交付文件")
    args = parser.parse_args()
    start = time.perf_counter()
    for function in [led_checks, series_checks, rectifier_checks, coil_checks,
                     zener_checks, tvs_checks, rail_checks, fuse_checks]:
        function()
    if args.audit:
        audit()
    print(f"[OK] checks={CHECKS}; experiments=8; runtime_seconds={time.perf_counter() - start:.4f}")
    print("LIMIT: teaching models, no physical protection test, no files overwritten")


if __name__ == "__main__":
    main()
