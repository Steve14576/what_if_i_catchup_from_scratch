"""第08讲晶体管开关：标准库核算，目标 < 2 秒。

对应 ../08_晶体管与功率开关.md 的第1—9节与作业。
参数与限制均为当场选取的教学假设，不对应具体芯片或MOSFET。
独立求和检查开关能量；R/C最坏角点、温度、驱动电流敏感性各自核。
--audit 只读核对合同、引用、格式和导览/AA/PLAN，不生成或覆盖图片。
"""
from __future__ import annotations

import argparse
import math
import re
import time
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
LECTURE = COURSE / "08_晶体管与功率开关.md"
COUNT = 0


def check(condition: bool, reason: str) -> None:
    global COUNT
    COUNT += 1
    if not condition:
        raise AssertionError(reason)


def near(actual: float, expected: float, reason: str, tol: float = 1e-9) -> None:
    check(math.isclose(actual, expected, rel_tol=tol, abs_tol=tol), reason)


def bjt_checks() -> None:
    print("EXP1 BJT: specified forced ratio=10, not an assumed universal hFE")
    heavy, light, ratio = 0.2, 0.02, 10
    required_heavy, required_light = heavy / ratio, light / ratio
    near(required_heavy, 0.02, "heavy base demand")
    check(required_heavy > 0.004, "hypothetical GPIO 4mA cannot directly drive heavy BJT")
    near(required_light, 0.002, "light base demand")
    ideal_r = (3.3 - 0.8) / required_light
    near(ideal_r, 1250, "base resistance nominal")
    # 实际示意含B-E泄放电阻100kohm，需减去分流。
    rbe = 100000
    currents = [(voh - vbe) / rb - vbe / rbe
                for voh in [3.0, 3.3] for vbe in [0.7, 0.9]
                for rb in [990, 1010]]
    check(min(currents) >= 0.002, "light BJT base corner meets stated condition")
    check(max(currents) < 0.004, "light BJT does not exceed teaching GPIO limit")
    near(0.2 * light, 0.004, "light collector loss")
    print(f"  heavy_IC=200mA -> required_IB={required_heavy*1000:g}mA -> REJECT for 4mA output")
    print(f"  light_IC=20mA -> required_IB=2mA; ideal_R={ideal_r:g}ohm")
    print(f"  Rb=1kohm+-1%, Rbe=100kohm, VOH=3..3.3V, VBE=0.7..0.9V -> IB=[{min(currents)*1000:.6f},{max(currents)*1000:.6f}]mA")
    print("  assumed VCEsat=0.2V at stated drive -> collector_loss=4mW")


def voltage_checks() -> None:
    print("EXP2 MOSFET references: VGS=VG-VS, not VG-to-ground")
    near(3.3 - 0, 3.3, "low-side gate")
    near(3.3 - 3, 0.3, "floating-source headroom")
    near(15.3 - 12, 3.3, "N high-side raised gate")
    near(8.7 - 12, -3.3, "P high-side negative VGS")
    check(abs(0 - 12) > 8, "hypothetical P gate limit +-8V not met by pulling to zero")
    print("  N low-side: VG=3.3V VS=0V -> VGS=3.3V")
    print("  N high-side: VG=3.3V VS=3V -> VGS=0.3V; target VS=12V needs VG=15.3V for 3.3V drive")
    print("  P high-side: VS=12V VG=8.7V -> VGS=-3.3V; VG=0V gives -12V, not automatically allowed")
    # 恒阻负载初算与假定恒流导通损耗属于两个不同模型。
    resistance = 0.05
    current = 12 / (6 + resistance)
    near(current, 1.9834710743801653, "loaded resistor operating point")
    near(current * resistance, 0.0991735537190083, "loaded VDS")
    print(f"  12V + 6ohm load + 0.05ohm channel -> I={current:.6f}A, VDS={current*resistance:.6f}V")


def charge_checks() -> None:
    print("EXP3 gate charge: Qg=20nC; Qgd=6nC; cycle=20kHz; drive=3.3V")
    total, plateau, frequency, drive = 20e-9, 6e-9, 20000, 3.3
    for current in [0.002, 0.01, 0.05]:
        total_time, plateau_time = total / current, plateau / current
        print(f"  Ig={current*1000:g}mA -> total_charge_time={total_time*1e6:.6f}us; Miller_time={plateau_time*1e6:.6f}us")
        near(current * plateau_time, plateau, "charge balance")
    near(total * frequency, 0.0004, "positive average gate charge current")
    near(total * drive * frequency, 0.00132, "gate driver supply power")
    print("  mean charging current=0.4mA, driver-supply power=1.32mW (not all dissipated in the MOSFET)")
    near(3.3 / 100, 0.033, "initial gate resistor current scale")
    print("  initial drive=3.3V across total100ohm -> 33mA scale estimate, not a GPIO capability claim")


def default_off_checks() -> None:
    print("EXP4 reset gate: separate constant-C toy model, not Qg datasheet equivalent")
    resistance, cap, initial, level = 100000, 1e-9, 3.3, 1.0
    tau = resistance * cap
    duration = tau * math.log(initial / level)
    near(initial * math.exp(-duration / tau), level, "pull-down decay")
    print(f"  Rpd=100kohm Ctoy=1nF -> tau={tau*1e6:.3f}us; 3.3V to 1V={duration*1e6:.6f}us")
    check(duration > 1 / 20000, "weak default pull-down is not a fast 20kHz gate driver")
    for factor in [0.5, 1, 2]:
        near(resistance * factor * cap * math.log(initial / level), duration * factor, "Rpd sensitivity")


def loss_checks() -> None:
    print("EXP5 losses: near-constant load I=2A, Vs=12V, D=0.4, f=20kHz")
    current, voltage, duty, frequency = 2, 12, 0.4, 20000
    resistance, hot_factor = 0.05, 1.7
    conduction = current ** 2 * resistance * duty
    hot = conduction * hot_factor
    near(conduction, 0.08, "conduction power")
    near(hot, 0.136, "hot conduction power")
    # 开关重叠取矩形电压、线性电流下降/上升三角模型独立求和。
    duration = 0.6e-6
    count = 5000
    event_energy = sum(voltage * current * ((i + 0.5) / count) * duration / count
                       for i in range(count))
    switching = 2 * event_energy * frequency
    near(switching, 0.288, "switching overlap independent sum")
    print(f"  conduction25={conduction:.6f}W; hot_factor=1.7 -> conduction_hot={hot:.6f}W")
    print(f"  on/off overlap each=0.6us -> switch_loss={switching:.6f}W; hot_channel+switch={hot+switching:.6f}W")
    for drive_current in [0.002, 0.01, 0.05]:
        each = 6e-9 / drive_current
        loss = 0.5 * voltage * current * (2 * each) * frequency
        print(f"  plateau_Ig={drive_current*1000:g}mA -> overlap_loss={loss:.6f}W")
    near(0.7 * 2 * (1 - duty), 0.84, "separate freewheel diode power")
    print("  assumed fixed freewheel diode Vf=0.7V -> separate diode_loss=0.84W")
    near(0.08 * (3 / 2) ** 2, 0.18, "conduction current square sensitivity")


def thermal_checks() -> None:
    print("EXP6 thermal and SOA: explicit hypothetical limits, not actual datasheet curves")
    loss, thermal, ambient = 0.424, 70, 60
    junction = ambient + loss * thermal
    near(junction, 89.68, "simple steady thermal estimate")
    print(f"  power={loss:g}W thetaJA={thermal:g}C/W Ta={ambient:g}C -> Tj_est={junction:.6f}C")
    for theta in [35, 70, 140]:
        print(f"  thetaJA={theta:g}C/W -> Tj={ambient + loss * theta:.6f}C")
    normal_rating, at_voltage_time, required = 20, 0.5, 1
    check(required < normal_rating and required > at_voltage_time, "current rating alone ignores stated SOA")
    print("  hypothetical rated20A; SOA at12V/10ms/defined initialT permits0.5A; request1A -> REJECT")
    near(6 * 0.5, 3, "linear-mode dissipation")
    print("  partially-on VDS=6V I=0.5A ->3W, requires duration and linear-mode SOA evidence")


def combination_checks() -> None:
    print("EXP7 shared impedance and parallel channels")
    near(2 * 0.04, 0.08, "shared source voltage")
    print("  shared return 0.04ohm at2A ->0.08V; source rise reduces VGS and shifts logic reference")
    total, first, second = 3, 0.02, 0.04
    i1 = total * second / (first + second)
    i2 = total - i1
    near(i1, 2, "unequal channel sharing first")
    near(i2, 1, "unequal channel sharing second")
    print(f"  parallel20/40mohm total3A -> I1={i1:g}A I2={i2:g}A; losses={i1*i1*first:g}/{i2*i2*second:g}W")
    near(total / 2, 1.5, "equal hot resistances")
    print("  thermal/current balancing tendency does not prove dynamic or linear-mode sharing")


def bridge_checks() -> None:
    print("EXP8 bridge leg: hypothetical command delays and resistance")
    high_off, programmed_dead, low_on_delay = 140e-9, 100e-9, 30e-9
    overlap = high_off - (programmed_dead + low_on_delay)
    near(overlap, 10e-9, "actual overlap despite command deadtime")
    shoot = 12 / 0.1
    near(shoot, 120, "shoot-through scale")
    print(f"  high turns off140ns after command; low command100ns later, conducts30ns later -> overlap={overlap*1e9:.3f}ns")
    print(f"  12V / total_loop0.1ohm ->{shoot:g}A scale; not a measured current and not a safe operating point")
    near(150e-9 + low_on_delay - high_off, 40e-9, "longer deadtime illustrative gap")
    print("  change command gap to150ns -> actual idealized gap40ns; no guarantee under changed drive/temperature")


def audit() -> None:
    text = LECTURE.read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走", 1)[0]
    for term in ["前置", "预计时间", "一句话定位", "本讲回答什么", "本讲目标", "目标达成", "怎么学这一讲", "真实验证"]:
        check(term in opening, "opening slot")
    headings = list(re.finditer(r"^## (\d+) ", text, re.M))
    check([h.group(1) for h in headings] == [str(i) for i in range(1, 11)], "ten sections in order")
    for i, heading in enumerate(headings):
        end = headings[i+1].start() if i+1 < len(headings) else text.index("## 本讲小结")
        check(len(re.findall(r"^下一站：", text[heading.start():end], re.M)) == 1, "specific next stop")
    check(len(re.findall(r"^\*\*Q08-\d{2}：", text, re.M)) == 8, "eight complete exercises")
    check(text.count("**参考答案：**") == 8, "eight flat answers")
    check(len(re.findall(r"^- \[ \]", text, re.M)) == 5, "goal linked self-check")
    for term in ["“", "”", "<details>", "\\(", "\\[", "待回填"]:
        check(term not in text, "format / evidence")
    check(text.count("```") % 2 == 0 and text.count("$$") % 2 == 0, "balanced blocks")
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    check(len(images) == 4, "four images")
    check([re.search(r"fig(\d+)_", path).group(1) for path in images] == ["1", "2", "3", "4"], "first use image order")
    for image in images:
        check((COURSE / image).is_file(), "image exists")
    for script in set(re.findall(r"scripts/lec08-[\w.-]+\.py", text)):
        check((COURSE / script).is_file(), "script exists")
    check("当场选取" in text and "没有实物" in text, "assumptions and scope")
    plan = (COURSE / "PLAN.md").read_text(encoding="utf-8-sig")
    check(bool(re.search(r"^\| 08 \| 晶体管与功率开关 .*\| 已写 \|$", plan, re.M)), "PLAN eighth done")
    check("状态：8/80" in (COURSE / "00_导览.md").read_text(encoding="utf-8-sig"), "guide status")
    aa = (COURSE / "AA_一览.md").read_text(encoding="utf-8-sig")
    for term in ["栅电荷", "安全工作区", "体二极管", "强迫电流比"]:
        check(term in aa, "dictionary corresponding term")
    print(f"AUDIT lines={len(text.splitlines())}; figures=4; exercises=8; sections=10")
    print("AUDIT LIMIT: counts and syntax do not assess natural exposition or hardware safety")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", action="store_true", help="数值后只读核对交付文件")
    args = parser.parse_args()
    start = time.perf_counter()
    for func in [bjt_checks, voltage_checks, charge_checks, default_off_checks,
                 loss_checks, thermal_checks, combination_checks, bridge_checks]:
        func()
    if args.audit:
        audit()
    print(f"[OK] checks={COUNT}; experiments=8; runtime_seconds={time.perf_counter()-start:.4f}")
    print("LIMIT: teaching assumptions; no hardware tests; no files overwritten")


if __name__ == "__main__":
    main()
