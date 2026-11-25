"""第10讲数字接口：标准库数值、逻辑与状态核对，目标 < 2 秒。

对应 ../10_数字逻辑、电平与接口匹配.md，第2—9节及作业。
所有电压、电流、阻抗、时间限制为当场选取的教学假设，非实际芯片规格。
角点、独立时间积分、共享线状态、逻辑真值与时序分别核对。
--audit 只读检查讲义合同、引用和三文件同步，不生成或覆盖旧图。
"""
from __future__ import annotations

import argparse
import math
import re
import time
from itertools import product
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
LECTURE = COURSE / "10_数字逻辑、电平与接口匹配.md"
COUNT = 0


def check(condition: bool, label: str) -> None:
    global COUNT
    COUNT += 1
    if not condition:
        raise AssertionError(label)


def near(actual: float, expected: float, label: str, tol: float = 1e-9) -> None:
    check(math.isclose(actual, expected, rel_tol=tol, abs_tol=tol), label)


def guaranteed_logic(voltage: float, vil: float = 0.8, vih: float = 2.0) -> str:
    if voltage <= vil:
        return "L"
    if voltage >= vih:
        return "H"
    return "UNSPECIFIED"


def logic_levels() -> None:
    print("EXP1 logic margins: hypothetical VOHmin=2.7V VOLmax=0.4V")
    near(2.7-2.0, 0.7, "high margin")
    near(0.8-0.4, 0.4, "low margin")
    check(guaranteed_logic(1.2) == "UNSPECIFIED", "between limits is not guaranteed logic")
    check(2.7 < 0.7*5, "3.3V driver not guaranteed for this5V CMOS receiver")
    print("  receiver VIHmin2.0V VILmax0.8V -> margins H=0.7V L=0.4V")
    print("  receiver5V requiring VIHmin3.5V -> high guarantee fails, not proof of actual LOW")
    near(2.7-0.2-2, 0.5, "negative reference shift high margin")
    near(0.8-(0.4+0.2), 0.2, "positive reference shift low margin")
    print("  uncertain ground shift+-0.2V -> worst margins H=0.5V L=0.2V")


def logic_gates() -> None:
    print("EXP2 Boolean functions and active-low shared alarm")
    for a,b in product([0,1], repeat=2):
        row=(a&b, a|b, a^b, 1-(a&b), 1-(a|b))
        expected={(0,0):(0,0,0,1,1),(0,1):(0,1,1,1,0),
                  (1,0):(0,1,1,1,0),(1,1):(1,1,0,0,0)}[(a,b)]
        check(row==expected, "AND OR XOR NAND NOR truth")
        line=(1-a)*(1-b)  # a,b为高有效故障请求，开漏线低有效。
        check(1-line == (a|b), "wired active-low alarm logic")
        print(f"  A={a} B={b} -> AND OR XOR NAND NOR={row}; faultA/B={a}/{b} -> LINE={line}")
    for power_good, request, fault in product([0,1], repeat=3):
        enabled=power_good&request&(1-fault)
        check(bool(enabled)==bool(power_good and request and not fault), "enable function")
    print("  enable=power_good AND request AND NOT fault; truth does not prove safe timing")


def driver_states() -> None:
    print("EXP3 push-pull contention and tri-state resolution")
    current=3.3/(25+25)
    node=current*25
    near(current,0.066,"opposed driver current scale")
    near(node,1.65,"opposed driver node")
    check(guaranteed_logic(node)=="UNSPECIFIED","contended node uncertain")
    print(f"  opposed3.3V/0V through25ohm each -> current={current*1000:.6f}mA node={node:.6f}V (scale only)")
    def resolve(first:str,second:str,pull:str|None=None)->str:
        active={item for item in [first,second] if item!="Z"}
        if len(active)>1:
            return "CONTENTION"
        if active:
            return next(iter(active))
        return pull if pull else "UNSPECIFIED"
    check(resolve("H","L")=="CONTENTION","simultaneous opposing outputs")
    check(resolve("H","Z")=="H","one active driver")
    check(resolve("Z","Z")=="UNSPECIFIED","released line without defined pull")
    check(resolve("Z","Z","H")=="H","released line with pull")
    print("  H+Z ->H; H+L ->CONTENTION; Z+Z ->UNSPECIFIED without pull, H with valid pull")


def default_pulls() -> None:
    print("EXP4 default bias:3.3V supply, assumed20uA leakage")
    for resistance in [10000,100000]:
        upper=3.3-20e-6*resistance
        lower=20e-6*resistance
        print(f"  R={resistance:g}ohm -> pulled-high={upper:.6f}V, pulled-low={lower:.6f}V")
    check(guaranteed_logic(3.3-20e-6*10000)=="H","10k pullup high guarantee")
    check(guaranteed_logic(20e-6*10000)=="L","10k pulldown low guarantee")
    check(guaranteed_logic(3.3-20e-6*100000)=="UNSPECIFIED","100k pullup lacks guarantee")
    near((3.3-2)/20e-6,65000,"pullup leakage maximum")
    near(0.8/20e-6,40000,"pulldown leakage maximum")
    print("  static Rmax: pullup65kohm, pulldown40kohm, at given leakage and thresholds")
    near(3.3/10000,0.00033,"closed button current")


def rise_times() -> None:
    print("EXP5 open-drain:Vpu3.3V sink_budget3mA C200pF,30-70rise_limit300ns")
    factor=math.log(0.7/0.3)
    low=3.3/0.003  # 低电平可接近0，按允许电流取保守界。
    high=300e-9/(factor*200e-12)
    print(f"  conservative Rmin={low:.6f}ohm, Rmax={high:.6f}ohm")
    check(low<1500<high,"nominal common feasible interval")
    tau=1500*200e-12
    rise=factor*tau
    threshold_time=-tau*math.log(1-2/3.3)
    near(rise,254.189358116e-9,"30-70 rise")
    near(3.3*(1-math.exp(-threshold_time/tau)),2,"VIH crossing")
    print(f"  R1.5kohm -> sink_upper={3.3/1500*1000:.6f}mA rise30-70={rise*1e9:.6f}ns, zero_to2V={threshold_time*1e9:.6f}ns")
    for voltage,resistance,cap in product([3.3*.95,3.3*1.05],[1500*.95,1500*1.05],[200e-12*.9,200e-12*1.1]):
        check(voltage/resistance<=0.003,"corner sink upper")
        check(factor*resistance*cap<=300e-9,"corner rise time")
        check(voltage-20e-6*resistance>=2,"corner pulled high with leakage")
    worst=factor*(1500*1.05)*(200e-12*1.1)
    print(f"  V+-5% R+-5% C+-10% -> worst_rise={worst*1e9:.6f}ns; high_min={3.3*.95-20e-6*1500*1.05:.6f}V")
    high_large=300e-9/(factor*800e-12)
    check(high_large<low,"800pF gives no interval at300ns")
    print(f"  C800pF -> Rmax={high_large:.6f}ohm < Rmin -> infeasible under same limits")
    # 用变化率Euler积分核门限时间附近的充电趋势，缩步长取敏感性。
    errors=[]
    for pieces in [100,1000,5000]:
        value=0.0
        step=1/pieces
        for _ in range(pieces):
            value+=step*(3.3-value)
        errors.append(abs(value-3.3*(1-math.exp(-1))))
    check(errors[2]<errors[1]<errors[0],"independent RC integration converges")
    print("  RC time integration converges with smaller dt/tau; no measured waveform")


def shared_pullups() -> None:
    print("EXP6 multiple pullups and mixed supplies")
    for count in [1,2,3]:
        resistance=2200/count
        sink=3.3/resistance
        rise=math.log(0.7/0.3)*resistance*200e-12
        print(f"  {count}pulls of2.2kohm -> Req={resistance:.6f}ohm sink_upper={sink*1000:.6f}mA rise={rise*1e9:.6f}ns")
    near(3.3/(2200/2),.003,"two pulls reach nominal current limit")
    check(3.3/(2200/3)>.003,"third pull can exceed sink budget")
    mixed=(3.3/4700+5/4700)/(2/4700)
    rail_current=(5-3.3)/(2*4700)
    near(mixed,4.15,"mixed pullup rails node")
    print(f"  ideal3.3V and5V rails, both4.7k -> released_node={mixed:.6f}V rail_to_rail_current={rail_current*1e6:.6f}uA")
    check(mixed>3.6,"mixed pullups may violate receiver range")


def divider_translation() -> None:
    print("EXP7 one-way divider:Rt12kohm Rb18kohm input_high4.4..5.25V")
    values=[]
    for source,top,bottom in product([4.4,5.25],[12000*.99,12000*1.01],[18000*.99,18000*1.01]):
        node=source*bottom/(top+bottom)
        values.append(node)
        check(2<=node<=3.6,"divider static high and normal range corners")
    print(f"  static high corners=[{min(values):.9f},{max(values):.9f}]V; nominal5V ->3.0V")
    low_values=[]
    for top,bottom in product([12000*.99,12000*1.01],[18000*.99,18000*1.01]):
        low_node=.4*bottom/(top+bottom)
        low_values.append(low_node)
        check(low_node<=.8,"divider low guarantee corners")
    print(f"  source_VOLmax0.4V -> output_low_max={max(low_values):.9f}V <= VILmax0.8V (input current ignored)")
    for scale in [1,0.1,0.01]:
        top,bottom=12000*scale,18000*scale
        rth=top*bottom/(top+bottom)
        rise=rth*100e-12*math.log(9)
        drive=5/(top+bottom)
        print(f"  scale={scale:g} -> Rth={rth:g}ohm rise10-90={rise*1e9:.6f}ns source_current={drive*1000:.6f}mA")
    check(7200*100e-12*math.log(9)>200e-9,"large resistors too slow for assumed200ns")
    check(5/300>0.004,"lowest resistors exceed assumed4mA drive")
    check(720*100e-12*math.log(9)<200e-9 and 5/3000<.004,"middle nominal divider meets two limits")
    for top,bottom in product([1200*.99,1200*1.01],[1800*.99,1800*1.01]):
        check(5.25/(top+bottom)<.004,"middle divider drive corners")
        check(top*bottom/(top+bottom)*120e-12*math.log(9)<200e-9,"middle divider cap and resistor corners")
    print("  divider is unidirectional model, not a universal bidirectional converter")


def timing_powerdown() -> None:
    print("EXP8 timing, Schmitt thresholds and initial powerdown injection")
    period,max_path,setup=50e-9,(12+8+5)*1e-9,8e-9
    setup_margin=period-max_path-setup
    min_path,hold=(1+2+1)*1e-9,5e-9
    near(setup_margin,17e-9,"setup margin")
    check(min_path<hold,"hold fails despite positive setup margin")
    print(f"  50ns period,latest_data25ns,setup8ns -> margin={setup_margin*1e9:.6f}ns; earliest_next_change4ns < hold5ns -> FAIL")
    values=[1.5+.1*math.sin(2*math.pi*(i+.25)*20/2000) for i in range(2000)]
    state=0
    trace=[]
    for value in values:
        if state==0 and value>1.8:
            state=1
        elif state==1 and value<1.2:
            state=0
        trace.append(state)
    check(sum(a!=b for a,b in zip(trace,trace[1:]))==0,"Schmitt band retains initial state")
    near((5-.3)/1000,.0047,"initial rail injection")
    print("  Schmitt toy thresholds1.8V rising/1.2V falling retain state for1.5+-0.1V")
    print("  signal5V through1k into initially0V rail via0.3V diode -> initial4.7mA, rail may rise")


def audit() -> None:
    text=LECTURE.read_text(encoding="utf-8-sig")
    opening=text.split("## 本讲怎么走",1)[0]
    for term in ["前置","预计时间","一句话定位","本讲回答什么","本讲目标","目标达成","怎么学这一讲","真实验证"]:
        check(term in opening,"opening slot")
    headings=list(re.finditer(r"^## (\d+) ",text,re.M))
    check([item.group(1) for item in headings]==[str(i) for i in range(1,11)],"ordered ten sections")
    for i,item in enumerate(headings):
        end=headings[i+1].start() if i+1<len(headings) else text.index("## 本讲小结")
        check(len(re.findall(r"^下一站：",text[item.start():end],re.M))==1,"specific next stop")
    check(len(re.findall(r"^\*\*Q10-\d{2}：",text,re.M))==8,"eight exercises")
    check(text.count("**参考答案：**")==8,"eight flat answers")
    check(len(re.findall(r"^- \[ \]",text,re.M))==5,"five goal linked checks")
    for term in ["“","”","<details>","\\(","\\[","待回填"]:
        check(term not in text,"format/evidence hygiene")
    check(text.count("```")%2==0 and text.count("$$")%2==0,"balanced blocks")
    images=re.findall(r"!\[[^\]]*\]\(([^)]+)\)",text)
    check(len(images)==4,"four figures")
    check([re.search(r"fig(\d+)_",item).group(1) for item in images]==["1","2","3","4"],"figure first-use order")
    for image in images:
        check((COURSE/image).is_file(),"image exists")
    for script in set(re.findall(r"scripts/lec10-[\w.-]+\.py",text)):
        check((COURSE/script).is_file(),"script exists")
    check("当场选取" in text and "没有实物" in text,"model scope")
    plan=(COURSE/"PLAN.md").read_text(encoding="utf-8-sig")
    check(bool(re.search(r"^\| 10 \| 数字逻辑、电平与接口匹配 .*\| 已写 \|$",plan,re.M)),"PLAN tenth done")
    check("状态：10/80" in (COURSE/"00_导览.md").read_text(encoding="utf-8-sig"),"guide status")
    aa=(COURSE/"AA_一览.md").read_text(encoding="utf-8-sig")
    for term in ["噪声裕量","三态","电平转换","建立/保持时间"]:
        check(term in aa,"dictionary concept")
    print(f"AUDIT lines={len(text.splitlines())}; figures=4; exercises=8; sections=10")
    print("AUDIT LIMIT: structure does not prove natural teaching or physical compatibility")


def main() -> None:
    parser=argparse.ArgumentParser()
    parser.add_argument("--audit",action="store_true",help="数值后只读核对讲义和三文件")
    args=parser.parse_args()
    start=time.perf_counter()
    for function in [logic_levels,logic_gates,driver_states,default_pulls,rise_times,
                     shared_pullups,divider_translation,timing_powerdown]:
        function()
    if args.audit:
        audit()
    print(f"[OK] checks={COUNT}; experiments=8; runtime_seconds={time.perf_counter()-start:.4f}")
    print("LIMIT: hypothetical model parameters, no hardware test, no files overwritten")


if __name__=="__main__":
    main()
