"""第 06 讲：独立核对暂态、频率、选值与作业，目标 < 3 秒。

对应文档：../06_暂态、频率响应与基础滤波.md，第 2—10 节及作业。
标准库；只输出 ASCII；不操作仪器、不修改旧图和旧脚本。
所有场景要求和参数是当场选取的教学条件，不是实物推荐。
积分误差标准只用于数值测试，并以步长收敛和独立解析关系核对。
加 --audit 可只读检查本讲合同、引用及当前三份文件同步。
"""
from __future__ import annotations

import argparse
import cmath
import math
import re
import time
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
LECTURE = COURSE / "06_暂态、频率响应与基础滤波.md"
CHECKS = 0


def require(condition: bool, label: str) -> None:
    global CHECKS
    CHECKS += 1
    if not condition:
        raise AssertionError(label)


def near(actual: float, expected: float, label: str,
         rel: float = 1e-8, absolute: float = 1e-12) -> None:
    require(math.isclose(actual, expected, rel_tol=rel, abs_tol=absolute), label)


def response(target: float, initial: float, duration: float, tau: float) -> float:
    return target + (initial - target) * math.exp(-duration / tau)


def lowpass(frequency: float, tau: float) -> complex:
    return 1 / complex(1, 2 * math.pi * frequency * tau)


def pwm_limits(voltage: float, frequency: float, duty: float, tau: float) -> tuple[float, float]:
    period = 1 / frequency
    alpha = math.exp(-duty * period / tau)
    beta = math.exp(-(1 - duty) * period / tau)
    maximum = voltage * (1 - alpha) / (1 - alpha * beta)
    return beta * maximum, maximum


def rc_checks() -> None:
    print("EXP1 RC: tau=10 ms; target=3.3 V; t=tau")
    near(response(3.3, 0, 0.01, 0.01), 3.3 * (1 - math.exp(-1)), "zero initial")
    near(response(3.3, 1, 0.01, 0.01), 2.4538772853, "nonzero initial", rel=1e-9)
    print(f"  zero_initial={response(3.3, 0, 0.01, 0.01):.6f} V; initial_1V={response(3.3, 1, 0.01, 0.01):.6f} V")
    errors = []
    # 从变化率做显式 Euler 积分，不调用指数响应函数。
    for divisions in [10, 50, 200]:
        step = 1 / divisions  # 时间已除以 tau。
        value, worst = 0.0, 0.0
        for index in range(5 * divisions):
            value += step * (3.3 - value)
            exact = 3.3 * (1 - math.exp(-(index + 1) * step))
            worst = max(worst, abs(value - exact))
        errors.append(worst)
        print(f"  Euler dt/tau={step:.3f}; max_error={worst:.7f} V")
    require(errors[2] < errors[1] < errors[0], "Euler convergence")
    require(errors[-1] < 0.0031, "Euler final absolute tolerance")
    for initial, target in [(1.0, 3.3), (3.3, 0.0), (3.3, 1.0)]:
        near(response(target, initial, 0, 0.01), initial, "t0 continuity")
        require(min(initial, target) <= response(target, initial, 0.005, 0.01) <= max(initial, target), "monotone bound")


def timing_checks() -> None:
    print("EXP2 timing: threshold, settling, and pulse accumulation")
    r = 1 / (1e-6 * math.log(2))
    near(r * 1e-6 * math.log(2), 1, "one second threshold")
    print(f"  C=1 uF; half_supply_1s_R={r / 1e6:.6f} Mohm; R=1.43 Mohm -> t={1.43 * math.log(2):.6f} s")
    for epsilon in [0.05, 0.01, 0.001]:
        duration = -0.01 * math.log(epsilon)
        near((3.3 - response(3.3, 0, duration, 0.01)) / 3.3, epsilon, "settling bound")
        print(f"  remaining={100 * epsilon:g}%; settle={duration * 1000:.6f} ms")
    peak = response(3.3, 0, 0.001, 0.01)
    near(peak, 0.31403652048, "single pulse", rel=1e-9)
    require(peak < 2, "single pulse rejected")
    value, train_peak = 0.0, 0.0
    for _ in range(20):
        value = response(3.3, value, 0.001, 0.01)
        train_peak = max(train_peak, value)
        value = response(0, value, 0.0001, 0.01)
    require(train_peak > 2, "short repeated pulses can trigger")
    print(f"  single_1ms_peak={peak:.6f} V; 20_pulses_1ms_with_0.1ms_gaps_peak={train_peak:.6f} V")
    print(f"  sustained_high_to_2V={-0.01 * math.log(1 - 2 / 3.3) * 1000:.6f} ms")


def rl_checks() -> None:
    print("EXP3 RL: U=6 V; R=10 ohm; L=20 mH")
    tau, final = 0.020 / 10, 6 / 10
    current = response(final, 0, tau, tau)
    voltage = 6 - 10 * current
    near(tau, 0.002, "RL tau")
    near(current, 0.3792723353, "RL current", rel=1e-9)
    near(voltage, 6 * math.exp(-1), "RL voltage")
    print(f"  tau={tau * 1000:.3f} ms; final={final:.3f} A; at_tau={current:.6f} A; uL={voltage:.6f} V")
    near(response(0, final, tau, tau), final / math.e, "closed-loop discharge")


def integrate_sine(ratio: float) -> complex:
    """用实际时间 RK4 积分，再投影正弦/余弦；不调用频率公式。"""
    tau = 0.01
    omega = ratio / tau
    period = 2 * math.pi / omega
    per_cycle = max(800, math.ceil(period / (tau / 20)))
    step = period / per_cycle
    warmup_cycles = max(2, math.ceil(20 * tau / period))
    samples = 8 * per_cycle
    value = 0.0
    sum_sine = sum_cosine = 0.0

    def slope(when: float, state: float) -> float:
        return (math.sin(omega * when) - state) / tau

    for index in range((warmup_cycles + 8) * per_cycle):
        t = index * step
        k1 = slope(t, value)
        k2 = slope(t + step / 2, value + step * k1 / 2)
        k3 = slope(t + step / 2, value + step * k2 / 2)
        k4 = slope(t + step, value + step * k3)
        value += step * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        if index >= warmup_cycles * per_cycle:
            theta = omega * (t + step)
            sum_sine += value * math.sin(theta)
            sum_cosine += value * math.cos(theta)
    return complex(2 * sum_sine / samples, 2 * sum_cosine / samples)


def frequency_checks() -> None:
    print("EXP4 frequency: LP formula versus independent time integration")
    for ratio in [0.1, 1, 10]:
        expected = 1 / complex(1, ratio)
        estimated = integrate_sine(ratio)
        require(abs(estimated - expected) < 1e-6, "independent frequency integration")
        hp = complex(0, ratio) / complex(1, ratio)
        near(abs(hp), ratio / math.sqrt(1 + ratio * ratio), "HP magnitude")
        print(f"  f/fc={ratio:g}; LP_gain={abs(expected):.6f}; phase={math.degrees(cmath.phase(expected)):.6f} deg; RK4_error={abs(estimated - expected):.3e}")
    near(20 * math.log10(1 / math.sqrt(2)), -3.0102999566, "minus 3 dB", rel=1e-9)
    near(20 * math.log10(0.1), -20, "minus 20 dB")
    tau = 0.01
    fc = 1 / (2 * math.pi * tau)
    near((math.pi / 4) / (2 * math.pi * fc), 0.00785398163397, "phase peak delay", rel=1e-9)
    print(f"  fc={fc:.6f} Hz; cutoff_phase_delay={1000 / (8 * fc):.6f} ms")
    near(1 / (2 * math.pi * 10 * 1e-6), 15915.4943092, "capacitive reactance 10Hz", rel=1e-9)
    near(1 / (2 * math.pi * 1000 * 1e-6), 159.154943092, "capacitive reactance 1kHz", rel=1e-9)


def loading_checks() -> None:
    print("EXP5 loading and cascade: actual nodal equations")
    r, c, rl = 1e4, 1e-6, 1e4
    k = rl / (r + rl)
    tau = r * rl / (r + rl) * c
    near(k, 0.5, "loaded gain")
    near(tau, 0.005, "loaded tau")
    print(f"  loaded_final={3.3 * k:.6f} V; tau={1000 * tau:.3f} ms; fc={1 / (2 * math.pi * tau):.6f} Hz")
    for ratio in [0.1, 1, 10]:
        jw_c = complex(0, ratio / r)
        # 两节点矩阵的行列式：不假定孤立增益可相乘。
        diagonal1 = 2 / r + jw_c
        diagonal2 = 1 / r + jw_c
        determinant = diagonal1 * diagonal2 - 1 / (r * r)
        nodal = (1 / (r * r)) / determinant
        formula = 1 / complex(1 - ratio * ratio, 3 * ratio)
        require(abs(nodal - formula) < 1e-12, "cascade nodal independent equality")
        if ratio == 1:
            near(abs(nodal), 1 / 3, "unbuffered at fc")
            near(abs(1 / complex(1, ratio) ** 2), 0.5, "buffered at fc")
    print("  at single-stage fc: buffered_gain=0.500000; direct_cascade_gain=0.333333")
    factor = math.sqrt(math.sqrt(2) - 1)
    near(1 / (1 + factor * factor), 1 / math.sqrt(2), "cascade minus3db")
    print(f"  buffered_total_fc / single_fc={factor:.6f}")


def sensor_checks() -> None:
    print("EXP6 sensor: useful 5 Hz >=99%; noise 1 kHz <=5%")
    lower = 5 / math.sqrt(1 / 0.99 ** 2 - 1)
    upper = 1000 / math.sqrt(1 / 0.05 ** 2 - 1)
    tau = 3900 * 1e-6
    fc = 1 / (2 * math.pi * tau)
    require(lower <= fc <= upper, "nominal design range")
    print(f"  fc_bounds=[{lower:.6f}, {upper:.6f}] Hz; selected_fc={fc:.6f} Hz")
    print(f"  gain_5Hz={abs(lowpass(5, tau)):.6f}; gain_1kHz={abs(lowpass(1000, tau)):.6f}; settle1pct={-tau * math.log(0.01) * 1000:.6f} ms")
    bounds = []
    for r_factor in [0.99, 1.01]:
        for c_factor in [0.95, 1.05]:
            actual_tau = tau * r_factor * c_factor
            require(abs(lowpass(5, actual_tau)) >= 0.99, "sensor tolerance useful")
            require(abs(lowpass(1000, actual_tau)) <= 0.05, "sensor tolerance noise")
            bounds.append(1 / (2 * math.pi * actual_tau))
    print(f"  R+-1%, effective_C+-5% -> fc=[{min(bounds):.6f}, {max(bounds):.6f}] Hz")
    require(20 / math.sqrt(1 / 0.05 ** 2 - 1) < lower, "20Hz case infeasible")


def pwm_checks() -> None:
    print("EXP7 PWM: 0/3.3 V; 20 kHz; D=0.3; periodic steady state")
    for tau in [0.0001, 0.001, 0.01]:
        minimum, maximum = pwm_limits(3.3, 20000, 0.3, tau)
        value = 0.0
        for _ in range(math.ceil(30 * tau * 20000) + 10):
            peak = response(3.3, value, 0.3 / 20000, tau)
            value = response(0, peak, 0.7 / 20000, tau)
        near(value, minimum, "PWM periodic iteration", absolute=1e-10)
        near(peak, maximum, "PWM periodic peak", absolute=1e-10)
        period = 1 / 20000
        hi, lo = 0.3 * period, 0.7 * period
        area_hi = 3.3 * hi + (minimum - 3.3) * tau * (1 - math.exp(-hi / tau))
        area_lo = maximum * tau * (1 - math.exp(-lo / tau))
        near((area_hi + area_lo) / period, 0.99, "PWM exact average", rel=1e-10)
        print(f"  tau={tau * 1000:g} ms; min={minimum:.6f} V; max={maximum:.6f} V; ripple={(maximum - minimum) * 1000:.6f} mV; settle1pct={-tau * math.log(0.01) * 1000:.6f} ms")


def coupling_checks() -> None:
    print("EXP8 highpass: 50 Hz; tau=10 ms; input_AC_peak=0.2 V")
    ratio = math.pi
    hp = complex(0, ratio) / complex(1, ratio)
    near(abs(hp), 0.952890513989, "HP coupling", rel=1e-9)
    print(f"  gain={abs(hp):.6f}; output_peak={0.2 * abs(hp):.6f} V; phase={math.degrees(cmath.phase(hp)):.6f} deg")


def homework_checks() -> None:
    print("EXP9 homework: all eight exercise results and boundaries")
    near(response(5, 1, 0.002, 0.002), 3.528482235314, "Q06-01", rel=1e-9)
    near(-0.002 * math.log(0.01), 0.009210340371976, "Q06-01 settle", rel=1e-9)
    near(0.99 * 0.95, 0.9405, "Q06-02 fast")
    near(1.01 * 1.05, 1.0605, "Q06-02 slow")
    lp = lowpass(1000, 0.001)
    hp = 1 - lp
    near(abs(lp), 0.157176725478, "Q06-03 LP", rel=1e-9)
    near(abs(hp), 0.987570492151, "Q06-03 HP", rel=1e-9)
    near(3.3 * 0.5, 1.65, "Q06-04 final")
    require(20 / math.sqrt(399) < 5 / math.sqrt(1 / 0.99 ** 2 - 1), "Q06-05 infeasible")
    minimum, maximum = pwm_limits(3.3, 20000, 0.3, 0.001)
    require(0.0346 < maximum - minimum < 0.0347, "Q06-06 ripple")
    near(response(0, 0.6, 0.002, 0.002), 0.6 / math.e, "Q06-07 only closed loop")
    near(abs(1 / complex(0, 3)), 1 / 3, "Q06-08 direct cascade")
    print("  Q06-01 .. Q06-08: numeric values and explicit model boundaries checked")


def audit() -> None:
    text = LECTURE.read_text(encoding="utf-8-sig")
    for slot in ["前置", "预计时间", "一句话定位", "本讲回答什么", "本讲目标", "目标达成", "怎么学这一讲", "真实验证"]:
        require(slot in text[:text.index("## 本讲怎么走")], "reader opening " + slot)
    require(re.findall(r"^## (\d+) ", text, re.M) == [str(i) for i in range(1, 11)], "ten ordered sections")
    for index in range(1, 11):
        start = re.search(rf"^## {index} ", text, re.M).start()
        next_heading = re.search(r"^## ", text[start + 3:], re.M)
        end = start + 3 + next_heading.start() if next_heading else len(text)
        require(len(re.findall(r"^下一站：", text[start:end], re.M)) == 1, "section next " + str(index))
    require(len(re.findall(r"^\*\*Q06-\d{2}", text, re.M)) == 8, "eight exercises")
    require(text.count("**参考答案：**") == 8, "eight flat answers")
    require(len(re.findall(r"^- \[ \]", text, re.M)) == 5, "five goal-linked self checks")
    for token in ["<details>", "“", "”", "\\(", "\\["]:
        require(token not in text, "format hygiene")
    require(text.count("```") % 2 == 0, "balanced code fences")
    require(text.count("$$") % 2 == 0, "balanced display formulas")
    for relative in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text):
        require((COURSE / relative).is_file(), "image exists " + relative)
    for relative in sorted(set(re.findall(r"scripts/lec06-[\w.-]+\.py", text))):
        require((COURSE / relative).is_file(), "script exists " + relative)
    require("实跑结果待回填" not in text, "results filled")
    require("没有操作实物" in text, "hardware scope")
    plan = (COURSE / "PLAN.md").read_text(encoding="utf-8-sig")
    require(bool(re.search(r"^\| 06 \| 暂态、频率响应与基础滤波 .*\| 已写 \|$", plan, re.M)), "PLAN current lecture")
    guide = (COURSE / "00_导览.md").read_text(encoding="utf-8-sig")
    require("状态：6/80" in guide, "guide progress")
    dictionary = (COURSE / "AA_一览.md").read_text(encoding="utf-8-sig")
    for concept in ["截止频率", "分贝", "频率响应", "建立时间"]:
        require(concept in dictionary, "AA new concept")
    print(f"AUDIT: lines={len(text.splitlines())}; figures={len(re.findall(r'!\[', text))}; exercises=8; section_mapping=10")
    print("AUDIT LIMIT: structure is not a teaching-quality or safety approval")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", action="store_true", help="只读核对本讲文档与同步，不重新生成图")
    args = parser.parse_args()
    start = time.perf_counter()
    for function in [rc_checks, timing_checks, rl_checks, frequency_checks, loading_checks,
                     sensor_checks, pwm_checks, coupling_checks, homework_checks]:
        function()
    if args.audit:
        audit()
    print(f"[OK] all_checks={CHECKS}; experiments=9; runtime_seconds={time.perf_counter() - start:.4f}")
    print("LIMIT: teaching models; no hardware operated; no files overwritten")


if __name__ == "__main__":
    main()
