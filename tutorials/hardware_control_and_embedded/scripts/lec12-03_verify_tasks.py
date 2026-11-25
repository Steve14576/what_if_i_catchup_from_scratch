"""第12讲具体任务补充：目标数值 < 2秒、单图 < 5秒。

对应任务A（UNO R3、电位器、LED、100ohm共用返回）、ADS1115差分辨析。
5V、LED固定2V压降、理想10k电位器为计算条件，板级值需测量。
默认只算和只读核新增讲解；--figures生成新的任务图A，不覆盖已交付图。
不导入/运行lec12-01/02，不写全局配置，不冒充Arduino编译或实物试验。
"""
from __future__ import annotations

import argparse
import math
import re
import time
from itertools import product
from pathlib import Path

COURSE=Path(__file__).resolve().parents[1]
COUNT=0


def check(condition,label):
    global COUNT
    COUNT+=1
    if not condition:
        raise AssertionError(label)


def state(vcc=5.0,rg=100.0,rpot=10000.0,rled=1000.0,vf=2.0,alpha=.5,on=False,shared=True):
    led_in_common=on and shared
    conductance=1/rg+1/rpot+(1/rled if led_in_common else 0)
    current_term=vcc/rpot+((vcc-vf)/rled if led_in_common else 0)
    ga=current_term/conductance
    ipot=(vcc-ga)/rpot
    iled=(vcc-(ga if shared else 0)-vf)/rled if on else 0
    w=ga+alpha*(vcc-ga)
    return ga,w,ipot,iled


def solve_node_bisection(vcc,rg,rpot,rled,vf,on,shared):
    def residual(v):
        ipot=(vcc-v)/rpot
        iled=(vcc-v-vf)/rled if on and shared else 0
        return v/rg-ipot-iled
    low,high=0.,vcc-vf
    for _ in range(70):
        middle=(low+high)/2
        if residual(middle)<0:
            low=middle
        else:
            high=middle
    return (low+high)/2


def numbers():
    print("TASK A: UNO R3,10k pot midpoint,100ohm return,LED1k; Vcc5V,Vf2V model")
    for label,on,shared in [("LED_OFF",False,True),("LED_SHARED",True,True),("LED_SEPARATE",True,False)]:
        ga,w,ipot,iled=state(on=on,shared=shared)
        bisect=solve_node_bisection(5,100,10000,1000,2,on,shared)
        check(abs(ga-bisect)<1e-12,"node solution vs independent bisection")
        check(abs(ga/100-ipot-(iled if shared else 0))<1e-12,"shared return KCL")
        check(0<ga<w<5,"UNO analog signal remains within this model supply")
        scaled=w/5*1024
        print(f"  {label}: GA={ga:.9f}V A0={w:.9f}V ideal_code_scale={scaled:.6f} Ipot={ipot*1000:.6f}mA Iled={iled*1000:.6f}mA")
    ga0,w0,_,_=state()
    ga1,w1,_,_=state(on=True)
    ga2,w2,_,_=state(on=True,shared=False)
    check(abs(w1-w0-(295/111-255/101))<1e-12,"A0 change matches independently simplified rational result")
    check(abs(w2-w0)<1e-12,"moving LED return removes its contribution to pot GA")
    print(f"  shared switch change_A0={(w1-w0)*1000:.6f}mV change_scaled_code={(w1-w0)/5*1024:.6f}")
    d0=w0-ga0;d1=w1-ga1
    check(abs((d1-d0)+(w1-w0))<1e-12,"halfway potentiometer excitation changes even with differential sensing")
    print(f"  hypothetical ADS1115 AIN0=W AIN1=GA: diff_OFF={d0:.9f}V diff_SHARED={d1:.9f}V")
    print("  differential removes additive GA offset, not the changed5V-to-GA excitation")
    check(2.048<min(d0,d1) and max(d0,d1)<4.096,"2.048V range clips while4.096V contains task differences")
    # 参数变化仍必须使LED实际导通、AIN未越供电，固定VF不是LED器件保证。
    shifts=[]
    for vcc,rg,rpot,rled,vf,alpha in product([4.75,5.25],[95,105],[9000,11000],[950,1050],[1.8,2.2],[.25,.5,.75]):
        off=state(vcc,rg,rpot,rled,vf,alpha)
        shared=state(vcc,rg,rpot,rled,vf,alpha,on=True)
        fixed=state(vcc,rg,rpot,rled,vf,alpha,on=True,shared=False)
        check(0<shared[1]<vcc and shared[3]>0,"all corners retain positive LED current and in-rail A0")
        check(shared[1]>off[1],"fixed-position wiper shifts upward for these shared-return corners")
        check(abs(fixed[1]-off[1])<1e-12,"separate LED return retains off A0 across these corners")
        shifts.append((shared[1]-off[1])/vcc*1024)
    print(f"  selected component/supply/position corners: code_shift={min(shifts):.6f}..{max(shifts):.6f} (predictions only)")
    check(100*(ga1/100)**2<.002,"shared100ohm resistor loss below2mW at this stated point")
    for a,b,vdd in [(1.6,1.4,3.3),(2.1,1.9,3.3),(4.,3.8,3.3)]:
        diff=a-b
        valid=0<=a<=vdd and 0<=b<=vdd
        check(math.isclose(diff,.2),"same differential size")
        print(f"  ADS1115 atVDD{vdd:g}V: AIN0={a:g}V AIN1={b:g}V diff={diff:.1f}V operating_range={valid}")
    print("LIMIT: scaled code is ideal1024-bin coordinate, not a measured ADC guarantee")


def audit():
    text=(COURSE/"12_接地、回流、隔离与抗干扰.md").read_text(encoding="utf-8-sig")
    for phrase in ["任务A","100Ω","滑动端","analogRead(A0)","任务图A","ADS1115","USB-ISO","USB_DEVICE","USB_HOST"]:
        check(phrase in text,f"concrete local explanation: {phrase}")
    check("0.1μF" in text and "8脚" in text and "3脚" in text,"real decoupling pin facts locally stated")
    for forbidden in ["<details>","待回填","“","”"]:
        check(forbidden not in text,"format hygiene")
    sketch=COURSE/"scripts/lec12-04_analog_read/lec12-04_analog_read.ino"
    code=sketch.read_text(encoding="utf-8")
    for command in ["Serial.begin(9600);","analogRead(A0)","Serial.println(sensorValue);","delay(100);"]:
        check(command in code and command in text,"sketch and explanation agree")
    check("未编译" in text and "未上板" in text,"Arduino evidence boundary")
    plan=(COURSE/"PLAN.md").read_text(encoding="utf-8-sig")
    check("任务驱动" in plan and "用户撤回" in plan,"updated task preference recorded")
    opening=text.split("## 本讲怎么走",1)[0]
    for term in ["前置","预计时间","一句话定位","本讲回答什么","本讲目标","目标达成","怎么学这一讲","真实验证"]:
        check(term in opening,"reader contract slot")
    check(len(re.findall(r"^\*\*Q12-\d{2}：",text,re.M))==12,"twelve exercise heads")
    check(text.count("**参考答案：**")==12,"twelve flat answers")
    check(len(re.findall(r"^- \[ \]",text,re.M))==5,"five behavior checks")
    check(len(re.findall(r"^下一站：",text,re.M))==10,"ten next stops")
    images=re.findall(r"!\[[^\]]*\]\(([^)]+)\)",text)
    check(len(images)==5,"original four images plus separate task image")
    for image in images:
        check((COURSE/image).is_file(),"all image references exist")
    check(text.count("```")%2==0,"balanced fenced blocks")
    guide=(COURSE/"00_导览.md").read_text(encoding="utf-8-sig")
    check("状态：12/80" in guide and "十二题" in guide,"guide revision keeps course progress and exercise count")
    check("电位器与滑动端" in (COURSE/"AA_一览.md").read_text(encoding="utf-8-sig"),"dictionary supports added task concept")
    print("AUDIT: local tasks/pins, sketch agreement, five images/twelve exercises and synchronization checked")


def figure():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle,Rectangle
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"svg.fonttype":"path","axes.unicode_minus":False})
    output=COURSE/"figures"
    paths=[output/f"lec12_task1_returns.{suffix}" for suffix in ["svg","png"]]
    if any(path.exists() for path in paths):
        raise FileExistsError("任务图已存在，默认拒绝覆盖")
    fig,axes=plt.subplots(1,2,figsize=(12,5.4))
    for ax,shared in zip(axes,[True,False]):
        ax.set(xlim=(-.4,6.8),ylim=(-1.,5.6),title="A: LED shares GA return" if shared else "B: move only LED return to UNO GND")
        ax.set_aspect("equal");ax.axis("off")
        wires=[];components={}
        def wire(a,b):
            wires.append((a,b));ax.plot([a[0],b[0]],[a[1],b[1]],color="#293d4b",lw=1.6)
        def resistor(name,a,b,label):
            center=((a[0]+b[0])/2,(a[1]+b[1])/2)
            x,y=center
            assert a[0]==b[0]
            first=(x,y+.23);second=(x,y-.23)
            wire(a,first);wire(second,b)
            components[name]=(first,second)
            ax.add_patch(Rectangle((x-.13,y-.23),.26,.46,fill=False,edgecolor="#293d4b",lw=1.5))
            ax.text(x+.22,y,label,va="center",fontsize=8)
        vcc,gr,ga,w=(.2,5.0),(.2,0.),(2.0,1.8),(2.0,3.2)
        wire(vcc,(5,5));wire(gr,(5,0))
        wire((2,5),(2,4.3));resistor("Ptop",(2,4.3),w,"pot upper5k")
        resistor("Pbottom",w,ga,"pot lower5k");resistor("Rg",ga,(2,0),"100ohm")
        wire(w,(3.8,3.2));ax.text(3.85,3.2,"UNO A0",va="center",fontsize=9)
        resistor("Rled",(5,5),(5,3.7),"1kohm")
        wire((5,3.7),(5,3.55));wire((5,2.85),(5,2.6))
        components["LED"]=((5,3.55),(5,2.85))
        ax.add_patch(Circle((5,3.2),.35,fill=False,edgecolor="#bf6b24",lw=1.5))
        ax.text(5,3.2,"LED",ha="center",va="center",fontsize=7)
        ax.text(4.7,3.5,"A",fontsize=8);ax.text(4.7,2.85,"K",fontsize=8)
        components["switch"]=((5,2.6),(5,2.15))
        ax.plot([5,5.17],[2.6,2.22],color="#293d4b",lw=1.6)
        ax.text(5.35,2.4,"switch",fontsize=8)
        if shared:
            wire((5,2.15),(5,1.8));wire(ga,(5,1.8))
        else:
            wire((5,2.15),(5,0))
        ax.text(.2,5.22,"UNO5V",fontsize=9)
        ax.text(.2,-.3,"UNO GND=GR",fontsize=9)
        ax.text(1.25,1.88,"GA",fontsize=9)
        for p in [vcc,gr,ga,w,(2,0),(5,5)]:
            ax.plot(*p,"o",color="#293d4b",ms=4)
        # 用实际绘图端子和金属线建立连接图，而非只核设计意图。
        points={vcc,gr,ga,w}
        for pair in wires+list(components.values()):
            points.update(pair)
        parent={p:p for p in points}
        def root(p):
            while parent[p]!=p:
                parent[p]=parent[parent[p]];p=parent[p]
            return p
        for a,b in wires:
            for p in points:
                cross=(p[0]-a[0])*(b[1]-a[1])-(p[1]-a[1])*(b[0]-a[0])
                if abs(cross)<1e-8 and min(a[0],b[0])-1e-8<=p[0]<=max(a[0],b[0])+1e-8 and min(a[1],b[1])-1e-8<=p[1]<=max(a[1],b[1])+1e-8:
                    parent[root(p)]=root(a)
        expected={"Ptop":(vcc,w),"Pbottom":(w,ga),"Rg":(ga,gr)}
        for name,(a,b) in expected.items():
            first,second=components[name]
            check(root(first)==root(a) and root(second)==root(b),"task drawing potentiometer/resistor terminals")
            check(root(first)!=root(second),"task resistor not metal bypassed")
        check(root(components["switch"][1])==root(ga if shared else gr),"LED branch returns to intended actual node")
        check(len({root(p) for p in [vcc,gr,ga,w]})==4,"UNO supply/GND/wiper/GA remain distinct")
        off=state();on=state(on=True,shared=shared)
        ax.text(.2,-.85,f"Fixed midpoint: OFF ~{off[1]/5*1024:.0f}; ON ~{on[1]/5*1024:.0f}\nModel5V,Vf2V. LED symbol is functional, not a footprint.",fontsize=8)
    fig.tight_layout()
    for path in paths:
        fig.savefig(path,dpi=150,bbox_inches="tight")
    plt.close(fig)
    print("FIGURE: lec12_task1_returns SVG/PNG created, original four figures untouched")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--audit",action="store_true",help="只读核返修新增任务")
    parser.add_argument("--figures",action="store_true",help="新增任务图，不覆盖旧图")
    args=parser.parse_args();start=time.perf_counter()
    numbers()
    if args.audit:
        audit()
    if args.figures:
        figure()
    print(f"[OK] checks={COUNT}; runtime_seconds={time.perf_counter()-start:.4f}")
    print("LIMIT: no Arduino compilation/hardware measurement; original scripts not executed")


if __name__=="__main__":
    main()
