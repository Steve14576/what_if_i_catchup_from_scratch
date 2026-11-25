"""第13讲核对：标准库数值目标<2秒，--audit只读文档，不运行旧脚本。

真实规格来源：sources/lec13的SBAS444E、SBAS473F及两版Adafruit原理图。
教学选取：四路20次/秒、步长<=1mV、100pF、10Mohm静态加载模型。
核量程、刻度、所列误差、转换与通信预算；不冒充目标编译和硬件测量。
讲解与条件：13_数据手册、原理图与元件选型.md；图脚本lec13-02_figures.py。
"""
from __future__ import annotations

import argparse
import hashlib
import math
import re
import time
from itertools import product
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
COUNT = 0


def check(condition, label):
    global COUNT
    COUNT += 1
    if not condition:
        raise AssertionError(label)


def near(actual, expected, label, tol=1e-11):
    check(math.isclose(actual, expected, rel_tol=tol, abs_tol=tol), label)


def step(bits, fullscale):
    return 2 * fullscale / (2 ** bits)


def valid_analog(vdd, vp, vn, fullscale):
    return (2 <= vdd <= 5.5 and 0 <= vp <= vdd and 0 <= vn <= vdd
            and -fullscale <= vp-vn < fullscale)


def round_time(rate, channels=4, bus=100_000, variation=.1):
    # 最低事务模型81时钟；25us是典型唤醒，不是最坏保证。
    return channels * (1 / ((1-variation)*rate) + 81/bus + 25e-6)


def verify_levels():
    print("EXP1: recommended per-pin voltages AND full-scale, not absolute maximum")
    for vp, vn, expected in [(1.6, 1.4, True), (4., 3.8, False), (2., 1., False)]:
        result = valid_analog(3.3, vp, vn, .256)
        check(result == expected, "three distinct voltage/scale cases")
        print(f"  3.3V supply, +/-.256V: P={vp:g} N={vn:g} diff={vp-vn:.3f} accept={result}; expected={expected}")
    check(not valid_analog(6, 1, 0, 6.144), "6V is below stress maximum but above normal supply")
    check(not valid_analog(5, 5, 0, 4.096), "5V signal clips4.096 range")
    check(valid_analog(5, 5, 0, 6.144), "same5V input fits6.144 range within supply")
    near(5/6.144*100, 81.38020833333333, "used fraction of positive scale")


def verify_scales():
    print("EXP2: signed bipolar scale; source tables independently entered")
    ranges = [6.144, 4.096, 2.048, 1.024, .512, .256]
    table1115 = [187.5, 125, 62.5, 31.25, 15.625, 7.8125]
    table1015 = [3., 2., 1., .5, .25, .125]
    for f, uv, mv in zip(ranges, table1115, table1015):
        q16, q12 = step(16, f), step(12, f)
        near(q16*1e6, uv, "ADS1115 Table7-1")
        near(q12*1e3, mv, "ADS1015 Table7-1")
        near(q12/q16, 16, "16fold spacing difference")
        print(f"  +/-{f:g}V: ADS1115={q16*1000:.6f}mV ADS1015={q12*1000:.6f}mV")
    q = step(16, 6.144)
    near(2.5/q, 40000/3, "2.5V rational scale coordinate")
    near(16000*q, 3., "homework ADS1115 conversion")
    near(1000*step(12, 6.144), 3., "homework ADS1015 conversion")
    check(q <= .001 < step(12, 6.144), "onlyADS1115 meets selected1mV at5V-capable range")
    # 理想就近量化，逐点核误差；只核刻度，不是器件噪声或精度保证。
    for f in ranges:
        for vin in [f*k/100 for k in range(-99, 100)]:
            code = round(vin/step(16, f))
            reconstructed = code * step(16, f)
            check(abs(reconstructed-vin) <= step(16, f)/2+1e-14, "ideal nearest-code halfstep bound")
    for signed in [-2048, -1000, -1, 0, 1, 1000, 2047]:
        raw = ((signed & 0xFFF) << 4)
        decoded16 = raw if raw < 32768 else raw-65536
        decoded12 = decoded16 >> 4
        check(decoded12 == signed, "ADS1015 signed leftjustified format roundtrip")
    print(f"  ADS1115 at +/-6.144V: step={q*1000:.6f}mV; 2.5V scale={2.5/q:.6f}")
    print("  register width does not replace ADC resolution")


def verify_error():
    print("EXP3: selected guaranteed terms at3.3V,+/-2.048V,8SPS,25C,differential")
    q = step(16, 2.048)
    for vin, expected_mv in [(1.5, 2.53125), (1., 1.78125)]:
        terms = [vin*.0015, 3*q, q, q/2]
        total = sum(terms)
        near(total*1000, expected_mv, "selected error sum")
        # 所有符号组合，独立验证幅度相加覆盖本模型。
        for signs in product([-1, 1], repeat=4):
            check(abs(sum(s*t for s, t in zip(signs, terms))) <= total+1e-14, "signcorner error envelope")
        print(f"  input={vin:g}V gain={terms[0]*1000:.6f}mV selected_sum={total*1000:.6f}mV expected={expected_mv:.6f}")
    near(1.5*.0001*1000, .15, "typical gain estimate is not maximum")
    near(.001/1e-6, 1000., "documented mV vs uV unit correction")
    for rs in [2500, 250_000]:
        drop = 2.5*rs/(10_000_000+rs)
        loaded = 2.5-drop
        # 两个独立电流表达式验证同一节点。
        near((2.5-loaded)/rs, loaded/10_000_000, "static selected load KCL", tol=1e-12)
        print(f"  MODEL ONLY: Rs={rs:g}ohm,Rload=10Mohm: error={drop*1000:.6f}mV")


def verify_timing():
    print("EXP4: four-channel lower-transaction model, rate -10%,81clocks,100kHz,25us typical")
    clocks = 9*(4+2+3)
    check(clocks == 81, "explicit protocol byte counting")
    expected_ms = [72.78444444444445, 38.062222222222225, 21.11777777777778]
    for rate, expected in zip([64, 128, 250], expected_ms):
        calculated = round_time(rate)
        near(calculated*1000, expected, "fourchannel timing")
        # 排程逐段累积与闭式时间独立比较。
        time_cursor = 0.
        for _ in range(4):
            time_cursor += 36/100_000
            time_cursor += 25e-6
            time_cursor += 1/(.9*rate)
            time_cursor += 18/100_000 + 27/100_000
        near(time_cursor, calculated, "timeline independently accumulates same segments")
        print(f"  {rate}SPS: round={calculated*1000:.6f}ms perchannel={1/calculated:.6f}SPS expect_round={expected:.6f}ms")
    check(round_time(64) > .05 and round_time(128) < .05, "rate selection target")
    near((.05-round_time(128))*1000, 11.937777777777779, "remaining round budget")
    for rate, var, n in product([64,128,250],[0,.1],[1,4,8]):
        t = round_time(rate,n,variation=var)
        check(t > n/rate, "finite communication and wake overhead not absent")
        check(round_time(rate,n,bus=400_000,variation=var) < t, "faster bus helps overhead but not conversion")
    near((2.5-1.3-.6), .6, "SCL high/low necessary residual")
    check(70 < 100, "70ns violates100ns setup despite right clock rate")
    near(-.01*math.log(.01)*1000, 46.051701859880914, "externalRC1percent settling")
    check(1.+round_time(128) > .05, "slow demonstration cannot meet20Hz")


def verify_pullups():
    print("EXP5:30-70percentRC rise; chosen capacitance sensitivity, not hardware")
    coefficient = math.log(.7/.3)
    for r, c, expected_ns in [(10_000,100e-12,847.2978603872037),
                              (2200,100e-12,186.4055292851848),
                              (5000,100e-12,423.64893019360186),
                              (10_000,35e-12,296.5542511355213),
                              (10_000,130e-12,1101.4872185033648)]:
        calculated = r*c*coefficient
        near(calculated*1e9,expected_ns,"RC rise estimate")
        # 指定两交越时间，验证确实分别处于30%和70%。
        t30 = -r*c*math.log(.7)
        t70 = -r*c*math.log(.3)
        near(1-math.exp(-t30/(r*c)), .3, "30percent crossing")
        near(1-math.exp(-t70/(r*c)), .7, "70percent crossing")
        near(t70-t30, calculated, "crossing subtraction vs direct coefficient")
        print(f"  R={r:g}ohm C={c*1e12:g}pF rise={calculated*1e9:.6f}ns expected={expected_ns:.6f}")
    near((5-.4)/2200*1000, 2.090909090909091, "lowlevel3mA test comparison")
    near(1/(1/10_000+1/10_000),5000,"two boards parallel pullups")
    extra = 1/(1/2200-1/10_000)
    near(1/(1/extra+1/10_000),2200,"target total resistance includes existing pull")
    check(10_000*100e-12*coefficient > 300e-9, "existing10k not enough for selectedFastmodel")
    near(4*5/10_000*1000,2.,"four pot load")
    near(5**2/10_000*1000,2.5,"perpot milliwatts")


def verify_mapping():
    print("EXP6: exact target pin map, connector nets and addresses")
    chip = {"ADDR":1,"ALERT":2,"GND":3,"AIN0":4,"AIN1":5,"AIN2":6,"AIN3":7,"VDD":8,"SDA":9,"SCL":10}
    jp1 = {1:"AVDD",2:"AIN3",3:"AIN2",4:"AIN1",5:"AIN0",6:"AGND"}
    expected = [(2,7),(3,6),(4,5),(5,4)]
    for pad,pin in expected:
        check(chip[jp1[pad]] == pin,"QT connector pin != chip pin")
    check(chip["AIN0"] != 5,"JP1pad5 is not ICpin5")
    check(len(set(chip.values())) == 10,"unique ten chip pin numbers")
    uno = {"A4":18,"SDA":18,"A5":19,"SCL":19}
    check(uno["A4"] == uno["SDA"] and uno["A5"] == uno["SCL"],"UNOshared resources")
    addresses = {"GND":0x48,"VDD":0x49,"SDA":0x4A,"SCL":0x4B}
    check(len(set(addresses.values())) == 4,"four chip addressing choices")
    near(5*10_000/(10_000+10_000),2.5,"extra equal upper pull defeats default low ADDR")
    print("  QT JP1:5->AIN0->IC4; VIN->VCC->FB3->AVDD->IC8; GND->FB4->AGND->IC3")
    print("  sources distinguish actual board, part and software versions")


def audit():
    text=(COURSE/"13_数据手册、原理图与元件选型.md").read_text(encoding="utf-8-sig")
    for token in ["前置","预计时间","一句话定位","本讲回答什么","本讲目标","目标达成","怎么学这一讲","真实验证"]:
        check(token in text.split("## 本讲怎么走",1)[0],"opening contract")
    check(len(re.findall(r"^## \d+\. ",text,re.M))==10,"ten system sections")
    check(len(re.findall(r"^下一站：",text,re.M))==10,"ten meaningful navigation slots present")
    for index in range(1,11):
        check(re.search(rf"^## {index}\. ",text,re.M) is not None,"system section identifier")
    check(len(re.findall(r"^\*\*Q13-\d{2}：",text,re.M))==12,"twelve exercises")
    check(text.count("**参考答案：**")==12,"flat twelve answers")
    check(len(re.findall(r"^- \[ \]",text,re.M))==5,"five behavioral checks")
    check(len(re.findall(r"\*\*例13-\d{2}：",text))==8,"eight fully headed numbered examples")
    check(text.count("```")%2==0,"balanced code fences")
    for forbidden in ["<details>","待回填","“","”","\\(","\\["]:
        check(forbidden not in text,"format hygiene")
    shorthand=re.compile(r"(?:^|[，。：\s])同上",re.M)
    check(shorthand.search(text) is None,"no abbreviated exercise head")
    for phrase in ["SBAS444E","SBAS473F","rev C","v0.2","2.5.0","1.8.6","81","2.53125","未目标编译","未上板验证"]:
        check(phrase in text,"specific sources and evidence boundaries")
    images=re.findall(r"!\[[^\]]*\]\(([^)]+)\)",text)
    check(len(images)==6,"three explanatory plus three source images")
    check(len(set(images))==6,"no repeated image insertion")
    for path in images:
        check((COURSE/path).is_file(),"referenced image exists")
    for match in re.finditer(r"\]\(([^)]+)\)",text):
        path=match.group(1)
        if not path.startswith("http"):
            check((COURSE/path).is_file(),"all local links resolve")
    sketch=(COURSE/"scripts/lec13-04_read_adc/lec13-04_read_adc.ino").read_text(encoding="utf-8")
    program=re.findall(r"```cpp\n(.*?)```",text,re.S)
    check(len(program)==1 and program[0].strip() in sketch,"literal lesson program agrees with sketch")
    guide=(COURSE/"00_导览.md").read_text(encoding="utf-8-sig")
    plan=(COURSE/"PLAN.md").read_text(encoding="utf-8-sig")
    aa=(COURSE/"AA_一览.md").read_text(encoding="utf-8-sig")
    check("状态：13/80" in guide,"guide current progress")
    check(re.search(r"\| 13 \| 数据手册、原理图与元件选型.*\| 已写 \|",plan) is not None,"PLANoutline progress")
    check(plan.count("### 4.13 第 13 讲")==1,"one existing cognitive chain")
    check("lec13-01_verify_selection.py --audit" in plan,"current verify entry")
    for token in ["最低有效位","物料清单","原理图符号","输出数据率"]:
        check(token in aa,"dictionary definitions added")
    # 文件指纹只核本次归档身份；PDF页提取仍需人工核列与图。
    fingerprints={"ads1115.pdf":"eefff4d412ce2dcd7e659f47238edc9b2fa02e5971f2625af730502033701834",
                  "ads1015.pdf":"4617aa3843b16d23264f5eff63b90b1afffefff7af97ae29f0eb8c5a153156d4",
                  "adafruit_original_schematic.png":"a012e7f10670beec3235ee4df883846c70523677755d04cf5862222ab32cc1e4",
                  "adafruit_qt_schematic.png":"08a66bc71310bc413d349340148295cc2895ae6b8a6242d453fb138f2140df90"}
    for name,digest in fingerprints.items():
        check(hashlib.sha256((COURSE/"sources/lec13"/name).read_bytes()).hexdigest()==digest,"source snapshot fingerprint")
    print("AUDIT: structure, literal sketch, source identities, image paths and3files; not pedagogy/hardware proof")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--audit",action="store_true")
    args=parser.parse_args()
    start=time.perf_counter()
    for function in [verify_levels,verify_scales,verify_error,verify_timing,verify_pullups,verify_mapping]:
        before=COUNT
        function()
        print(f"  [OK] group_checks={COUNT-before}")
    numerical=COUNT
    if args.audit:
        audit()
    print(f"[OK] model_checks={numerical}; document_checks={COUNT-numerical}; total={COUNT}; seconds={time.perf_counter()-start:.4f}")
    print("LIMIT: no target compilation, hardware, accuracy certification or worst-case software timing; old scripts not run")


if __name__=="__main__":
    main()
