"""第09讲：运放、比较器与模拟调理数值核对，目标 < 2 秒。

对应 ../09_运放、比较器与模拟调理.md，第2—9节及作业。
标准库；只读讲义；不操作仪器、不改旧脚本或图片。
所有具体电气数值、范围、单/多极点模型及误差目标为教学假设。
--audit 核本讲合同、引用、顺序与导览/AA/PLAN，同步检查不证明教学质量。
"""
from __future__ import annotations

import argparse
import cmath
import math
import re
import time
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
LECTURE = COURSE / "09_运放、比较器与模拟调理.md"
COUNT = 0


def check(condition: bool, label: str) -> None:
    global COUNT
    COUNT += 1
    if not condition:
        raise AssertionError(label)


def near(value: float, expected: float, label: str, tol: float = 1e-9) -> None:
    check(math.isclose(value, expected, rel_tol=tol, abs_tol=tol), label)


def clipped(value: float, low: float, high: float) -> float:
    return min(high, max(low, value))


def finite_gain_checks() -> None:
    print("EXP1 negative feedback: A=100000; Rf=240kohm; Rg=10kohm")
    a, beta, desired = 100000, 1/25, 25
    gain = a / (1 + a * beta)
    near(gain, 24.993751562109, "finite closed gain")
    print(f"  ideal_gain={desired:g}; finite_gain={gain:.9f}; relative_gain_error={(gain/desired-1)*100:.6f}%")
    for source in [0.02, 0.1, 0.2]:
        prediction = clipped(gain * source, 0.05, 4.7)
        # 对饱和方程vout=clip(A*(Vin-beta*vout))做独立二分求解。
        low, high = 0.05, 4.7
        for _ in range(90):
            middle = (low + high) / 2
            residual = middle - clipped(a * (source - beta * middle), 0.05, 4.7)
            if residual > 0:
                high = middle
            else:
                low = middle
        near((low+high)/2, prediction, "independent saturation fixed-point")
        error = source - beta * prediction
        print(f"  Vin={source:g}V -> Vout={prediction:.9f}V; input_difference={error*1e6:.6f}uV")
    check(0.2 - 4.7 * beta > 0.01, "virtual short invalid when saturated")


def configuration_checks() -> None:
    print("EXP2 buffer, reference inverting and difference configurations")
    unbuffered = 1 * 100000 / (100000 + 100000)
    near(unbuffered, 0.5, "source load division")
    print("  source=1V with100kohm; load100kohm ->0.5V; ideal high-Z buffer isolates loading, not unlimited power")
    reference, k = 1.65, 10
    for source in [1.63, 1.65, 1.67]:
        output = reference - k * (source - reference)
        print(f"  inverting around1.65V: Vin={source:.2f}V -> Vout={output:.6f}V")
    near(reference - k*(1.63-reference), 1.85, "Q09-02 bias inverting")
    near(reference - k*(1.67-reference), 1.45, "Q09-02 upper source")
    bias = reference/(1+k)
    near(bias, 0.15, "zero-centered input reference")
    for source in [-0.02, 0, 0.02]:
        near((1+k)*bias-k*source, reference-k*source, "zero-centered input bias output")
    print("  zero-centered input at k=10: Vb=1.65/11=0.15V -> desired output center1.65V")
    first, second = 2, 2.01
    plus = (k*second + reference)/(1+k)
    output = (1+k)*plus-k*first
    near(output, 1.75, "matched difference network")
    mismatched_k = 10.1
    plus_common = (mismatched_k*first + reference)/(1+mismatched_k)
    common_out = (1+k)*plus_common-k*first
    near(common_out-reference, 0.003153153153, "ratio mismatch common voltage conversion")
    print(f"  difference: V2=2.01V V1=2V k=10 -> Vout={output:.6f}V; input_plus={plus:.6f}V")
    print(f"  V1=V2=2V, k1=10 k2=10.1 -> output={common_out:.9f}V; unwanted_common_error={(common_out-reference)*1000:.6f}mV")


def range_error_checks() -> None:
    print("EXP3 range and error budgets: explicit independent parameter assumptions")
    check(0.02 < 0.1, "hypothetical CM low limit0.1V rejects20mV direct input")
    check(4.7 > 3.3, "opamp clipping rail can overdrive ADC")
    gains = [1 + 240000*rf/(10000*rg) for rf in [0.99, 1.01] for rg in [0.99, 1.01]]
    print(f"  Rf/Rg each+-1% -> gain=[{min(gains):.9f},{max(gains):.9f}]")
    check(min(gains) < 25 < max(gains), "gain corner sensitivity")
    gn, offset, ibp, ibn, rs, rf = 25, 0.0005, 50e-9, 50e-9, 10000, 240000
    error = gn*offset - gn*ibp*rs + rf*ibn
    near(error, 0.012, "full signed offset and bias error")
    worst_unmatched = abs(gn*offset)+abs(gn*ibp*rs)+abs(rf*ibn)
    near(worst_unmatched, 0.037, "worst magnitudes bound")
    print(f"  Vos=+0.5mV, IB+=IB-=50nA, Rs=10kohm -> output_error={error*1000:.6f}mV")
    print(f"  independent unknown signs bounded by magnitudes -> error_bound={worst_unmatched*1000:.6f}mV (not including resistor, drift, all noise)")
    density, bandwidth = 20e-9, 1000
    output_noise = gn * density * math.sqrt(bandwidth)
    near(output_noise, 15.811388300842e-6, "white voltage noise example")
    print(f"  white eN=20nV/sqrtHz, effective_B=1kHz -> output_noise_rms={output_noise*1e6:.6f}uV")
    near(gn*density*math.sqrt(4*bandwidth), 2*output_noise, "noise bandwidth sensitivity")


def frequency_checks() -> None:
    print("EXP4 frequency and slew rate: one-pole approximation is explicit")
    a0, fp, beta = 100000, 10, 1/25
    low_gain = a0/(1+a0*beta)
    pole = fp*(1+a0*beta)
    near(pole, 40010, "finite one-pole closed bandwidth")
    print(f"  A0={a0:g}, fp={fp:g}Hz -> ft_approx={a0*fp:g}Hz; G0={low_gain:.9f}; closed_fc={pole:.6f}Hz")
    for f in [100, 10000, 40010, 100000]:
        opened = a0 / complex(1, f/fp)
        exact = opened/(1+opened*beta)
        normalized = 1/complex(1, f/pole)
        near(abs(exact)/low_gain, abs(normalized), "open/closed frequency equality")
        print(f"  f={f:g}Hz -> relative_gain={abs(normalized):.6f}; phase={math.degrees(cmath.phase(normalized)):.6f}deg")
    sr, peak, f = 0.5e6, 1, 100000
    required = 2*math.pi*f*peak
    near(required/1e6, 0.628318530718, "slew requirement")
    check(required > sr, "large-signal slew fails despite modest small-signal attenuation")
    print(f"  output_peak=1V at100kHz needs_SR={required/1e6:.6f}V/us; assumed_SR=0.5V/us -> FAIL")
    near(sr/(2*math.pi*peak), 79577.4715459477, "slew limiting frequency")


def loop_value(frequency: float, poles: tuple[float, ...], beta: float = 1) -> complex:
    value = complex(100000*beta)
    for pole in poles:
        value /= complex(1, frequency/pole)
    return value


def crossover(poles: tuple[float, ...], beta: float) -> tuple[float, float]:
    low, high = 1.0, 1e8
    for _ in range(100):
        middle = math.sqrt(low*high)
        if abs(loop_value(middle, poles, beta)) > 1:
            low = middle
        else:
            high = middle
    frequency = math.sqrt(low*high)
    phase = -sum(math.degrees(math.atan(frequency/pole)) for pole in poles)
    return frequency, 180+phase


def stability_checks() -> None:
    print("EXP5 loop model: extra output pole, not a real amplifier characterization")
    for poles, beta in [((10, 100000), 1), ((10, 100000, 20000), 1), ((10, 100000, 20000), 1/25)]:
        frequency, margin = crossover(poles, beta)
        near(abs(loop_value(frequency, poles, beta)), 1, "unity loop crossover")
        print(f"  poles={poles}, beta={beta:g} -> loop_cross={frequency:.6f}Hz; phase_margin={margin:.6f}deg")
    check(crossover((10, 100000), 1)[1] > 0, "two-pole example has positive margin")
    check(crossover((10, 100000, 20000), 1)[1] < 0, "extra pole invalidates unity follower stability in stated model")
    check(crossover((10, 100000, 20000), 1/25)[1] > 0, "feedback factor changes crossover")
    # 独立Routh三次判别仅用于脚本互核；正文不要求预先掌握它。
    p1, p2, p3 = 10, 100000, 20000
    coefficient2 = p1+p2+p3
    coefficient1 = p1*p2+p1*p3+p2*p3
    for beta in [1, 1/25]:
        coefficient0 = p1*p2*p3*(1+100000*beta)
        stable_r = coefficient2*coefficient1 > coefficient0
        check(stable_r == (crossover((p1,p2,p3), beta)[1] > 0), "independent polynomial stability criterion")


def threshold(output: float, reference: float = 1.65, rref: float = 10000,
              rfb: float = 100000) -> float:
    return (reference/rref + output/rfb)/(1/rref + 1/rfb)


def hysteresis_trace(values: list[float], initial: float) -> list[float]:
    output, trace = initial, []
    for value in values:
        if output > 1 and value > threshold(output):
            output = 0
        elif output < 1 and value < threshold(output):
            output = 3.3
        trace.append(output)
    return trace


def count_changes(values: list[float]) -> int:
    return sum(first != second for first, second in zip(values, values[1:]))


def comparator_checks() -> None:
    print("EXP6 inverting comparator hysteresis: Rref=10kohm Rfb=100kohm")
    high, low = threshold(3.3), threshold(0)
    near(high, 1.8, "rising input threshold")
    near(low, 1.5, "falling input threshold")
    source = [1.65+0.08*math.sin(2*math.pi*(i+0.25)*20/2000) for i in range(2000)]
    ordinary = [3.3 if value < 1.65 else 0 for value in source]
    high_initial = hysteresis_trace(source, 3.3)
    low_initial = hysteresis_trace(source, 0)
    check(count_changes(ordinary) > 30, "single threshold chatter in teaching signal")
    near(count_changes(high_initial), 0, "band retains high state")
    near(count_changes(low_initial), 0, "band retains low state")
    ramp = [1.4+i*0.6/100 for i in range(101)] + [2-i*0.6/100 for i in range(1,101)]
    check(count_changes(hysteresis_trace(ramp, 3.3)) == 2, "whole excursion two transitions")
    print(f"  rising_input -> output_low at{high:.6f}V; falling_input -> output_high at{low:.6f}V")
    print(f"  noise1.65+-0.08V,20cycles: single_threshold_changes={count_changes(ordinary)}; hysteresis_changes={count_changes(high_initial)}")
    for rfb in [50000, 100000, 200000]:
        print(f"  Rfb={rfb:g}ohm -> thresholds=[{threshold(0,rfb=rfb):.6f},{threshold(3.3,rfb=rfb):.6f}]V")


def reference_output_checks() -> None:
    print("EXP7 reference loading and open-drain rising edge")
    rth, current, nominal = 5000, 100e-6, 1.65
    near(nominal-current*rth, 1.15, "unbuffered reference loading")
    print("  two10kohm divider from3.3V ->1.65V unloaded, Rth=5kohm;100uA load ->1.15V")
    tau = 10000*100e-12
    rise = tau*math.log(9)
    near(rise, 2.197224577336e-6, "10-90 rising edge")
    print(f"  open-drain Rpull=10kohm, C=100pF ->tau={tau*1e6:.6f}us;10-90_rise={rise*1e6:.6f}us")
    near(3.3/10000, 0.00033, "pullup low-state current")
    for capacitance in [50e-12, 100e-12, 200e-12]:
        near(10000*capacitance*math.log(9), rise*capacitance/100e-12, "rise capacitance sensitivity")


def chain_checks() -> None:
    print("EXP8 gain stages, current drive and exercise cross-checks")
    combined = 5*5
    near(combined, 25, "independent stages scalar gain")
    relative = 1/math.sqrt(1+(10000/200000)**2)**2
    print(f"  twoindependent_G5_stages, each_fc200kHz at10kHz ->total_relative_gain={relative:.9f}")
    near(2.5/10000, 0.00025, "output RL10kohm")
    near(2.5/100, 0.025, "output RL100ohm")
    check(0.025 > 0.005, "hypothetical amplifier5mA budget fails25mA load")
    near(10*0.01+1.65, 1.75, "difference exercise")
    near(1e6/25, 40000, "bandwidth approximation exercise")
    print("  2.5V across10kohm ->0.25mA; across100ohm ->25mA, exceeds assumed5mA drive")


def audit() -> None:
    text = LECTURE.read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走",1)[0]
    for term in ["前置","预计时间","一句话定位","本讲回答什么","本讲目标","目标达成","怎么学这一讲","真实验证"]:
        check(term in opening, "reader opening slot")
    headings = list(re.finditer(r"^## (\d+) ", text, re.M))
    check([item.group(1) for item in headings] == [str(i) for i in range(1,11)], "ten ordered sections")
    for i, item in enumerate(headings):
        end = headings[i+1].start() if i+1 < len(headings) else text.index("## 本讲小结")
        check(len(re.findall(r"^下一站：", text[item.start():end], re.M)) == 1, "specific next stop")
    check(len(re.findall(r"^\*\*Q09-\d{2}：", text, re.M)) == 8, "eight complete exercises")
    check(text.count("**参考答案：**") == 8, "eight flat answers")
    check(len(re.findall(r"^- \[ \]", text, re.M)) == 5, "five goal-linked checks")
    for term in ["“","”","<details>","\\(","\\[","待回填"]:
        check(term not in text, "format/evidence hygiene")
    check(text.count("```")%2 == 0 and text.count("$$")%2 == 0, "balanced blocks")
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    check(len(images) == 4, "four images")
    check([re.search(r"fig(\d+)_",name).group(1) for name in images] == ["1","2","3","4"], "first-use figure order")
    for image in images:
        check((COURSE/image).is_file(), "image exists")
    for script in set(re.findall(r"scripts/lec09-[\w.-]+\.py", text)):
        check((COURSE/script).is_file(), "script reference")
    check("当场选取" in text and "没有实物" in text, "evidence scope")
    plan = (COURSE/"PLAN.md").read_text(encoding="utf-8-sig")
    check(bool(re.search(r"^\| 09 \| 运放、比较器与模拟调理 .*\| 已写 \|$",plan,re.M)), "PLAN ninth done")
    check("状态：9/80" in (COURSE/"00_导览.md").read_text(encoding="utf-8-sig"), "guide status")
    aa = (COURSE/"AA_一览.md").read_text(encoding="utf-8-sig")
    for term in ["虚短","共模输入","压摆率","比较器"]:
        check(term in aa, "dictionary concept")
    print(f"AUDIT lines={len(text.splitlines())}; figures=4; exercises=8; sections=10")
    print("AUDIT LIMIT: structure does not prove natural exposition or physical reliability")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit",action="store_true",help="数值后只读核对讲义和三文件")
    args = parser.parse_args()
    start = time.perf_counter()
    for function in [finite_gain_checks,configuration_checks,range_error_checks,frequency_checks,
                     stability_checks,comparator_checks,reference_output_checks,chain_checks]:
        function()
    if args.audit:
        audit()
    print(f"[OK] checks={COUNT}; experiments=8; runtime_seconds={time.perf_counter()-start:.4f}")
    print("LIMIT: teaching models and hypothetical parameters, no hardware, no files overwritten")


if __name__ == "__main__":
    main()
