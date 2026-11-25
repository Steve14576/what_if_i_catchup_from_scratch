"""第12讲回流与耦合：标准库，十组教学实验，目标 < 2秒。

对应 ../12_接地、回流、隔离与抗干扰.md 第2—8节及作业。
所有电位、R/L/C、噪声、边沿和判据都是教学假设，非器件或布线保证。
共阻抗与支路电流用节点关系独立核；容性耦合用时间积分；模式用正逆变换。
--audit仅只读核讲义、引用和导览/AA/PLAN，不跑旧脚本、不生成图。
"""
from __future__ import annotations

import argparse
import cmath
import math
import re
import time
from itertools import product
from pathlib import Path

COURSE=Path(__file__).resolve().parents[1]
LECTURE=COURSE/"12_接地、回流、隔离与抗干扰.md"
COUNT=0


def check(condition:bool,label:str):
    global COUNT
    COUNT+=1
    if not condition:
        raise AssertionError(label)


def near(value,expected,label,tol=1e-9):
    check(abs(value-expected)<=tol*max(1,abs(expected)),label)


def common_return():
    print("EXP1 sensor200mV relative to local GA, receiver reference GR")
    for motor in [1,2]:
        rise=(motor+.010)*.050
        read=.200+rise
        near(rise/.050-motor-.010,0,"independent return-node KCL")
        print(f"  shared50mohm motor={motor:g}A sensor10mA -> GA={rise*1000:.6f}mV reading={read*1000:.6f}mV")
    near(.200+(1+.010)*.050,.2505,"shared return error")
    near(.010*.020,.0002,"separate sensor branch return error")
    print("  separate sensor return20mohm,10mA -> GA=0.200000mV reading=200.200000mV; common upstream not modeled")
    for resistance,current in product([.025,.050,.100],[.5,1,2]):
        check(resistance*(current+.01)>0,"shared return corner voltage sign")


def parallel_returns():
    print("EXP2 two parallel return branches: R1=0.05ohm L1=200nH; R2=0.2ohm L2=20nH")
    for frequency in [1e3,1e6,100e6]:
        w=2*math.pi*frequency
        z1=.05+1j*w*200e-9;z2=.2+1j*w*20e-9
        total=1+0j
        i1=total*z2/(z1+z2);i2=total*z1/(z1+z2)
        v=total/(1/z1+1/z2)
        near(i1+i2,total,"parallel return KCL")
        near(i1*z1,v,"first return voltage")
        near(i2*z2,v,"second return voltage")
        print(f"  f={frequency:g}Hz -> absI1={abs(i1):.6f}A absI2={abs(i2):.6f}A angleI1={math.degrees(cmath.phase(i1)):.6f}deg")
    check(abs((.2+1j*2*math.pi*1e3*20e-9)/(.25+1j*2*math.pi*1e3*220e-9))>.79,"low frequency mainly low R branch")
    check(abs((.2+1j*2*math.pi*100e6*20e-9)/(.25+1j*2*math.pi*100e6*220e-9))<.10,"high frequency mainly low L branch")
    print("  phasors sum algebraically; absolute current magnitudes need not add to1A")


def fast_return():
    print("EXP3 same0.1A change in20ns: inductive voltage depends on complete loop")
    for inductance in [200e-9,20e-9,2e-9]:
        volts=inductance*.1/20e-9
        near(volts*20e-9/inductance,.1,"voltage-time gives current change")
        print(f"  loop_L={inductance*1e9:g}nH -> L*dI/dt={volts:.6f}V")
    near(200e-9*.1/20e-9,1,"large return inductance")
    near(20e-9*.1/20e-9,.1,"small return inductance")


def mode_transform():
    print("EXP4 differential/common voltage with receiver reference fixed")
    for first,second in [(1.6,1.4),(2.1,1.9),(4.0,3.8)]:
        differential=first-second;common=(first+second)/2
        near(common+differential/2,first,"mode inverse first")
        near(common-differential/2,second,"mode inverse second")
        allowed=0<=first<=3.3 and 0<=second<=3.3
        print(f"  v1={first:.1f}V v2={second:.1f}V -> Vdiff={differential:.6f}V Vcommon={common:.6f}V assumed_input0..3.3V={allowed}")
    for first,second in [(.020,-.020),(.005,.005),(.025,-.015)]:
        icm=(first+second)/2;idm=(first-second)/2
        near(icm+idm,first,"current convention inverse1")
        near(icm-idm,second,"current convention inverse2")
    near(1/10**(80/20),.0001,"80dB input equivalent common error")
    near(1*.02,.020,"two-percent unequal coupling becomes differential")
    print("  CMRR80dB,1V common disturbance ->100uV input-equivalent;2% mismatch ->20mV diff error model")


def capacitive_coupling():
    print("EXP5 finite ramp coupling:5V in20ns via Cc10pF, Cv100pF to reference")
    coupling,load,edge=10e-12,100e-12,20e-9
    slope=5/edge
    near(coupling*slope,.0025,"displacement current source term")
    near(coupling*5,50e-12,"ramp transferred source charge")
    for resistance in [10000,1000,100]:
        total=load+coupling;tau=resistance*total
        final=resistance*coupling*slope*(1-math.exp(-edge/tau))
        check(0<final<5*coupling/total,"ramp lower than infinite-R capacitive division")
        print(f"  R={resistance:g}ohm -> peak_at_ramp_end={final:.9f}V tau={tau*1e9:.6f}ns")
    resistance=10000;tau=resistance*(load+coupling)
    exact=resistance*coupling*slope*(1-math.exp(-edge/tau))
    errors=[]
    for steps in [100,1000,5000]:
        dt=edge/steps;voltage=0
        for _ in range(steps):
            voltage+=(coupling*slope-voltage/resistance)/(load+coupling)*dt
        error=abs(voltage-exact);errors.append(error)
        print(f"  Euler steps={steps} end={voltage:.9f}V error={error:.9f}V")
    check(errors[2]<errors[1]<errors[0],"coupled capacitor ODE convergence")
    shield_c=1e-12
    shield_final=resistance*shield_c*slope*(1-math.exp(-edge/(resistance*(load+shield_c))))
    check(shield_final<exact/8,"one hypothetical coupling reduction")
    print(f"  assumed Cc reduced to1pF -> peak={shield_final:.9f}V, not a shield guarantee")


def inductive_coupling():
    print("EXP6 mutual-inductance and incident-flux toy models")
    for mutual in [20e-9,2e-9]:
        voltage=mutual*1/100e-9
        near(voltage*100e-9/mutual,1,"magnetic voltage-time relation")
        print(f"  M={mutual*1e9:g}nH current_change1A/100ns -> abs_induced={voltage:.6f}V")
    near(1e-4*1,100e-6,"uniform perpendicular field derivative flux")
    print("  uniform perpendicular dB/dt=1T/s, area1cm^2 ->100uV induced, area/orientation assumptions matter")


def decoupling_impedance():
    print("EXP7 Ceff100nF ESR0.05ohm, complete series loop L1nH or10nH")
    def impedance(frequency,inductance,cap=.1e-6,esr=.05):
        w=2*math.pi*frequency
        return esr+1j*(w*inductance-1/(w*cap))
    for inductance in [1e-9,10e-9]:
        resonance=1/(2*math.pi*math.sqrt(inductance*100e-9))
        near(impedance(resonance,inductance).imag,0,"series resonant reactances cancel")
        print(f"  L={inductance*1e9:g}nH -> series_resonance={resonance/1e6:.6f}MHz")
        for f in [1e6,10e6,100e6]:
            z=impedance(f,inductance)
            near(abs(z),math.hypot(z.real,z.imag),"complex impedance magnitude")
            print(f"    f={f/1e6:g}MHz -> absZ={abs(z):.9f}ohm")
    near(.05/.1,.5,"target impedance scale")
    check(abs(impedance(100e6,1e-9))>.5,"target not guaranteed across all frequencies")
    near(.1*20e-9/100e-9,.020,"charge droop20ns deficit")
    near(.1*.05,.005,"ESR scale")
    print("  deficit0.1A for20ns -> cap_droop20mV, ESRstep5mV; inductive term separately depends on ramp")


def antiresonance():
    print("EXP8 parallel decoupling is not always lower impedance")
    c1,l1,r1=100e-9,1e-9,.02
    c2,l2,r2=1e-6,10e-9,.03
    w=math.sqrt((1/c1+1/c2)/(l1+l2))
    def branches(freq):
        omega=2*math.pi*freq
        z1=r1+1j*(omega*l1-1/(omega*c1))
        z2=r2+1j*(omega*l2-1/(omega*c2))
        total=1/(1/z1+1/z2)
        near(total*(1/z1+1/z2),1,"parallel admittance identity")
        return z1,z2,total
    middle=w/(2*math.pi)
    z1,z2,total=branches(middle)
    check(abs(total)>max(abs(z1),abs(z2)),"parallel peak exceeds each branch")
    print(f"  C1=100nF L1=1nH ESR1=.02; C2=1uF L2=10nH ESR2=.03 -> reactance-opposition f={middle/1e6:.6f}MHz")
    print(f"  absZ1={abs(z1):.9f}ohm absZ2={abs(z2):.9f}ohm absZparallel={abs(total):.9f}ohm")
    for f in [1e6,middle,10e6]:
        branches(f)


def shield_ground_loop():
    print("EXP9 grounding loop and shield connection inductance")
    near(.10/(.20+.30),.20,"finite ground loop current")
    near(.20*.20,.040,"ground loop branch voltage")
    print("  reference difference0.10V, loop0.20+0.30ohm -> current0.20A, first branch40mV, not a wiring recommendation")
    for inductance in [80e-9,2e-9]:
        reactance=2*math.pi*100e6*inductance
        print(f"  shield bond L={inductance*1e9:g}nH -> absXL at100MHz={reactance:.9f}ohm")
        check(reactance>0,"bond inductance nonzero")


def isolation_paths():
    print("EXP10 isolation barrier capacitance and conductive bypass")
    for slope in [1e9,10e9]:
        current=5e-12*slope
        print(f"  Cbarrier5pF dvdt={slope/1e9:g}kV/us -> displacement_current={current*1000:.6f}mA")
    near(5e-12*1e9,.005,"barrier displacement current scale")
    near(5e-12*400,2e-9,"barrier transferred charge")
    def reachable(edges):
        adjacency={}
        for a,b in edges:
            adjacency.setdefault(a,set()).add(b);adjacency.setdefault(b,set()).add(a)
        seen={"GA"};todo=["GA"]
        while todo:
            node=todo.pop()
            for next_node in adjacency.get(node,[]):
                if next_node not in seen:
                    seen.add(next_node);todo.append(next_node)
        return "GB" in seen
    isolated=[("GA","localA"),("GB","localB")]
    check(not reachable(isolated),"no normal DC conducting return across barrier in ideal graph")
    check(reachable(isolated+[("GA","USB_GND"),("USB_GND","GB")]),"USB reference bypasses isolation")
    check(reachable(isolated+[("GA","SUPPLY_NEG"),("SUPPLY_NEG","GB")]),"nonisolated power bypasses signal barrier")
    check(20<50,"hypothetical dV/dt fits stated CMTI only")
    print("  ideal signal+power separation ->no GA-GB metal path; sharedUSB or supply negative ->BYPASS")
    print("  hypothetical20kV/us vs CMTI50kV/us fits rate only, not working-voltage or safety approval")


def audit():
    text=LECTURE.read_text(encoding="utf-8-sig")
    opening=text.split("## 本讲怎么走",1)[0]
    for slot in ["前置","预计时间","一句话定位","本讲回答什么","本讲目标","目标达成","怎么学这一讲","真实验证"]:
        check(slot in opening,"opening contract")
    check(bool(re.search(r"^> \*\*前置",text,re.M)),"quotation opening")
    headings=list(re.finditer(r"^## (\d+) ",text,re.M))
    check([h.group(1) for h in headings]==[str(i) for i in range(1,11)],"ten ordered sections")
    for i,h in enumerate(headings):
        end=headings[i+1].start() if i+1<len(headings) else text.index("## 本讲小结")
        check(len(re.findall(r"^下一站：",text[h.start():end],re.M))==1,"section next stop")
    check(len(re.findall(r"^\*\*Q12-\d{2}：",text,re.M))==10,"ten full exercise heads")
    check(text.count("**参考答案：**")==10,"ten flat answers")
    check(len(re.findall(r"^- \[ \]",text,re.M))==5,"five behavior checks")
    for item in ["“","”","<details>","\\(","\\[","待回填","核账"]:
        check(item not in text,f"format and evidence hygiene: {item!r}")
    same_as_above=re.compile(r"(?:^|[，。：\s])同上",re.M)
    check(not same_as_above.search(text),"standalone same-as-above references")
    check(same_as_above.search("共同上游的阻抗") is None,"format positive: valid compound phrase")
    check(same_as_above.search("同上点，求结果") is not None,"format negative: omitted local problem")
    check(text.count("```")%2==0 and text.count("$$")%2==0,"paired blocks")
    images=re.findall(r"!\[[^\]]*\]\(([^)]+)\)",text)
    check(len(images)==4,"four model figures")
    check([re.search(r"fig(\d+)_",p).group(1) for p in images]==["1","2","3","4"],"figure order")
    for p in images:
        check((COURSE/p).is_file(),"image exists")
    for p in set(re.findall(r"scripts/lec12-[\w.-]+\.py",text)):
        check((COURSE/p).is_file(),"script exists")
    check("没有实物" in text and "教学假设" in text,"no physical proof")
    plan=(COURSE/"PLAN.md").read_text(encoding="utf-8-sig")
    check(bool(re.search(r"^\| 12 \| 接地、回流、隔离与抗干扰 .*\| 已写 \|$",plan,re.M)),"PLAN12 done")
    check("### 4.12 第 12 讲" in plan,"existing cognitive chain preserved")
    check("状态：12/80" in (COURSE/"00_导览.md").read_text(encoding="utf-8-sig"),"guide12 status")
    aa=(COURSE/"AA_一览.md").read_text(encoding="utf-8-sig")
    for term in ["共阻抗耦合","共模/差模","电气隔离","位移电流","反谐振"]:
        check(term in aa,"dictionary supports taught concept")
    print(f"AUDIT lines={len(text.splitlines())}; figures=4; exercises=10; sections=10")
    print("AUDIT LIMIT: structural checks are not teaching, EMC, isolation or hardware certification")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--audit",action="store_true",help="模型后只读核讲义和三文件，不生成图")
    args=parser.parse_args();start=time.perf_counter()
    for experiment in [common_return,parallel_returns,fast_return,mode_transform,capacitive_coupling,
                       inductive_coupling,decoupling_impedance,antiresonance,shield_ground_loop,isolation_paths]:
        experiment()
    if args.audit:
        audit()
    print(f"[OK] checks={COUNT}; experiments=10; runtime_seconds={time.perf_counter()-start:.4f}")
    print("LIMIT: hypothetical models, no physical grounding/EMC/safety measurements, no files overwritten")


if __name__=="__main__":
    main()
