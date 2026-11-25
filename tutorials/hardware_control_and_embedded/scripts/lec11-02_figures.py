"""第11讲四组SVG/PNG，目标 < 8秒；默认拒绝覆盖已有图。

对应 ../11_供电、稳压、电池与功耗预算.md 第2、4、5、7节。
Buck/Boost核命名节点、元件真实绘图端子及方向，并设置缺线/反向/旁路负例。
所有波形为教学解析模型；未仿真具体闭环，未测实际电源、电池或充电安全。
"""
from __future__ import annotations

import argparse
import math
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle,Polygon,Rectangle

plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,
                     "svg.fonttype":"path","axes.unicode_minus":False})
OUT=Path(__file__).resolve().parents[1]/"figures"
STEMS=["lec11_fig1_ldo","lec11_fig2_switching","lec11_fig3_transient","lec11_fig4_battery_paths"]
INK="#263747"
REPLACE_DRAFT=False


class Circuit:
    def __init__(self,ax):
        self.ax=ax;self.wires=[];self.parts={}

    def wire(self,a,b):
        a=tuple(float(x) for x in a);b=tuple(float(x) for x in b)
        self.wires.append((a,b))
        self.ax.plot([a[0],b[0]],[a[1],b[1]],color=INK,lw=1.4)

    def dot(self,p):
        self.ax.plot(*p,"o",ms=3.8,color=INK)

    def reference(self,p):
        x,y=p
        self.ax.plot([x,x],[y,y-.1],color=INK,lw=1.4)
        for i,w in enumerate([.2,.13,.06]):
            yy=y-.1-.07*i
            self.ax.plot([x-w,x+w],[yy,yy],color=INK,lw=1.4)
        self.ax.text(x,y-.5,"REF",ha="center",fontsize=8)

    def component(self,name,a,b,kind):
        a=np.array(a,dtype=float);b=np.array(b,dtype=float)
        unit=(b-a)/np.linalg.norm(b-a);normal=np.array([-unit[1],unit[0]])
        center=(a+b)/2
        half={"V":.42,"L":.55,"C":.13,"D":.25,"SW":.22,"R":.4}[kind]
        first=center-half*unit;second=center+half*unit
        self.parts[name]=(tuple(first),tuple(second))
        self.wire(a,first);self.wire(second,b)
        if kind=="V":
            self.ax.add_patch(Circle(center,half,fill=False,edgecolor=INK,lw=1.4))
            self.ax.text(*(center-.17*unit),"+",ha="center",va="center",fontsize=11)
            self.ax.text(*(center+.17*unit),"-",ha="center",va="center",fontsize=11)
        elif kind=="L":
            u=np.linspace(-half,half,150)
            curve=center[:,None]+unit[:,None]*u+normal[:,None]*.12*np.sin(8*math.pi*(u+half)/(2*half))
            self.ax.plot(curve[0],curve[1],color=INK,lw=1.4)
        elif kind=="C":
            for plate in [first,second]:
                left=plate-.27*normal;right=plate+.27*normal
                self.ax.plot([left[0],right[0]],[left[1],right[1]],color=INK,lw=1.6)
        elif kind=="D":
            self.ax.add_patch(Polygon([first-.25*normal,first+.25*normal,second],
                                     closed=True,fill=False,edgecolor=INK,lw=1.4))
            left=second-.3*normal;right=second+.3*normal
            self.ax.plot([left[0],right[0]],[left[1],right[1]],color=INK,lw=1.6)
        elif kind=="SW":
            self.dot(first);self.dot(second)
            blade=first+.34*unit+.17*normal
            self.ax.plot([first[0],blade[0]],[first[1],blade[1]],color=INK,lw=1.4)
        else:
            vertices=[first-.15*normal,first+.15*normal,second+.15*normal,second-.15*normal]
            self.ax.add_patch(Polygon(vertices,closed=True,fill=False,edgecolor=INK,lw=1.4))
        label=center+.52*normal
        self.ax.text(*label,name,ha="center",va="center",fontsize=8)
        return self.wires[-1]

    def verify(self,roles,expected,wires=None,parts=None):
        wires=self.wires if wires is None else wires
        parts=self.parts if parts is None else parts
        points=set(roles.values())
        for a,b in wires:
            points.update([a,b])
        for a,b in parts.values():
            points.update([a,b])
        parent={p:p for p in points}
        def root(p):
            while parent[p]!=p:
                parent[p]=parent[parent[p]];p=parent[p]
            return p
        for a,b in wires:
            dx,dy=b[0]-a[0],b[1]-a[1]
            for p in points:
                cross=(p[0]-a[0])*dy-(p[1]-a[1])*dx
                on=abs(cross)<1e-8 and min(a[0],b[0])-1e-8<=p[0]<=max(a[0],b[0])+1e-8 and min(a[1],b[1])-1e-8<=p[1]<=max(a[1],b[1])+1e-8
                if on:
                    parent[root(p)]=root(a)
        assert len({root(p) for p in roles.values()})==len(roles),"命名节点被金属线短接"
        for name,(first,second) in expected.items():
            a,b=parts[name]
            assert root(a)==root(roles[first]) and root(b)==root(roles[second]),f"{name}端子缺线或接错方向"
            assert root(a)!=root(b),f"{name}被金属线旁路"


def save(fig,stem):
    fig.tight_layout()
    for suffix in ["svg","png"]:
        path=OUT/f"{stem}.{suffix}"
        if path.exists() and not REPLACE_DRAFT:
            raise FileExistsError("图片已有，默认不覆盖")
        fig.savefig(path,dpi=150,bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] {stem}: SVG/PNG")


def arrow(ax,a,b,label=None,color=INK,style="-"):
    ax.annotate("",xy=b,xytext=a,arrowprops={"arrowstyle":"->","color":color,"lw":1.4,"linestyle":style})
    if label:
        center=((a[0]+b[0])/2,(a[1]+b[1])/2)
        ax.text(center[0],center[1]+.12,label,ha="center",fontsize=8,color=color)


def box(ax,xy,width,height,text):
    ax.add_patch(Rectangle(xy,width,height,facecolor="#f0f5f8",edgecolor=INK,lw=1.2))
    ax.text(xy[0]+width/2,xy[1]+height/2,text,ha="center",va="center",fontsize=8)


def ldo_figure():
    fig,axes=plt.subplots(1,2,figsize=(11.4,4.3),gridspec_kw={"width_ratios":[1.25,1]})
    ax=axes[0];ax.set(xlim=(-.5,7.4),ylim=(-.1,4.5),title="LDO functional feedback: output determines pass-path control")
    ax.axis("off")
    box(ax,(.0,2.6),1.1,.7,"Input")
    box(ax,(2.0,2.5),1.5,.9,"Controlled\npass path")
    box(ax,(5.5,2.6),1.1,.7,"Output\n+ load")
    box(ax,(2.0,.6),1.5,.9,"Reference\n+ controller")
    arrow(ax,(1.1,2.95),(2,2.95));arrow(ax,(3.5,2.95),(5.5,2.95))
    arrow(ax,(2.75,1.5),(2.75,2.5),"control")
    ax.plot([6.05,6.05,3.5],[2.6,1.05,1.05],color="C0",lw=1.4)
    arrow(ax,(4.0,1.05),(3.5,1.05),color="C0")
    ax.text(5.4,1.35,"sense output",color="C0",ha="center",fontsize=8)
    ax.text(.05,.05,"Functional blocks are not chip pin wiring.\nCurrent and dropout guarantees remain conditional.",fontsize=8)
    ax=axes[1]
    vin=np.linspace(3.6,13.2,400)
    loss=(vin-3.3)*.2+vin*.001
    ax.plot(vin,loss,label="Vout3.3V, Iout200mA, control1mA")
    ax.axhline((125-40)/50,ls="--",color="C3",label="thermal budget1.7W assumed")
    ax.scatter([5,12],[.345,1.752],color="C1")
    ax.annotate("5V ->0.345W",(5,.345),xytext=(5.4,.25),fontsize=8)
    ax.annotate("12V ->1.752W",(12,1.752),xytext=(8.2,1.88),fontsize=8)
    ax.set(xlabel="input voltage (V)",ylabel="LDO loss (W)",title="Larger voltage drop produces more heat",ylim=(0,2.2))
    ax.legend(fontsize=7,loc="upper left");ax.grid(alpha=.23)
    save(fig,STEMS[0])


def converter(ax,kind):
    ax.set(xlim=(-.95,8.7),ylim=(-1.05,5.3),title=f"Ideal nonsynchronous {kind.capitalize()}")
    ax.set_aspect("equal");ax.axis("off")
    c=Circuit(ax)
    roles={"VIN":(0.,4.),"SW":(3.,4.),"OUT":(6.,4.),"REF":(0.,0.)}
    c.component("Vin",roles["VIN"],roles["REF"],"V")
    c.wire((0,4),(1,4));c.wire((6,4),(8,4));c.wire((0,0),(8,0))
    c.component("Cout",(6,4),(6,0),"C")
    c.component("Load",(8,4),(8,0),"R")
    if kind=="buck":
        c.component("High switch",(1,4),(3,4),"SW")
        cut=c.component("L47uH",(3,4),(6,4),"L")
        c.component("D (A->K)",(3,0),(3,4),"D")
        expected={"Vin":("VIN","REF"),"Cout":("OUT","REF"),"Load":("OUT","REF"),
                  "High switch":("VIN","SW"),"L47uH":("SW","OUT"),"D (A->K)":("REF","SW")}
        caption="ON: input ->switch ->L ->output\nOFF: REF ->diode ->L ->output ->REF"
    else:
        c.component("L22uH",(1,4),(3,4),"L")
        cut=c.component("D (A->K)",(3,4),(6,4),"D")
        c.component("Low switch",(3,4),(3,0),"SW")
        expected={"Vin":("VIN","REF"),"Cout":("OUT","REF"),"Load":("OUT","REF"),
                  "L22uH":("VIN","SW"),"Low switch":("SW","REF"),"D (A->K)":("SW","OUT")}
        caption="ON: input ->L ->switch ->REF; Cout feeds load\nOFF: input ->L ->diode ->output ->REF"
    for p in [(0,4),(3,4),(6,4),(3,0),(6,0),(8,0)]:
        c.dot(p)
    c.reference((0,0))
    ax.text(3,4.98,"SW",ha="center",fontsize=8);ax.text(6.3,4.65,"+OUT",fontsize=8)
    ax.text(1.1,-.68,caption,fontsize=7)
    c.verify(roles,expected)
    missing=[wire for wire in c.wires if wire!=cut]
    try:
        c.verify(roles,expected,wires=missing)
    except AssertionError:
        print(f"[OK] {kind} topology negative: missing output lead")
    else:
        raise AssertionError("缺线负例未识别")
    if kind=="buck":
        wrong_wires=c.wires+[((3.,4.),(6.,4.))]
        try:
            c.verify(roles,expected,wires=wrong_wires)
        except AssertionError:
            print("[OK] buck topology negative: inductor bypass")
        else:
            raise AssertionError("旁路负例未识别")
    else:
        wrong=dict(c.parts);wrong["D (A->K)"]=tuple(reversed(wrong["D (A->K)"]))
        try:
            c.verify(roles,expected,parts=wrong)
        except AssertionError:
            print("[OK] boost topology negative: reversed diode")
        else:
            raise AssertionError("二极管方向负例未识别")


def switching_figure():
    fig,axes=plt.subplots(2,2,figsize=(12,8.5),gridspec_kw={"height_ratios":[1.5,1]})
    converter(axes[0,0],"buck");converter(axes[0,1],"boost")
    time_us=np.linspace(0,6,2401)
    for ax,kind,duty,mean,ripple,high in [(axes[1,0],"Buck",.275,.2,.101808510638,12),
                                       (axes[1,1],"Boost",.4,1/3,.109090909091,5)]:
        phase=np.mod(time_us/2,1)
        on=phase<duty
        current=np.where(on,mean-ripple/2+ripple*phase/duty,
                         mean+ripple/2-ripple*(phase-duty)/(1-duty))
        sw=np.where(on,high if kind=="Buck" else 0,0 if kind=="Buck" else high)
        ax.plot(time_us,sw,color="C0",label="SW voltage")
        second=ax.twinx()
        second.plot(time_us,current*1000,color="C1",label="inductor current")
        ax.set(xlabel="time (us)",ylabel="SW voltage (V)",title=f"{kind}: analytic CCM cycle, f500kHz")
        ax.set_ylim(-1,high+2);second.set_ylabel("inductor current (mA)",color="C1")
        ax.grid(alpha=.2)
        ax.legend(loc="lower left",fontsize=7);second.legend(loc="upper right",fontsize=7)
    fig.suptitle("Hypothetical paths and cycles, not a regulated hardware supply",fontsize=11)
    save(fig,STEMS[1])


def transient_figure():
    fig,axes=plt.subplots(2,2,figsize=(11.4,7.6))
    t=np.linspace(-5,50,700)
    for cap,label in [(100e-6,"Ceff100uF"),(20e-6,"Ceff20uF")]:
        terminal=np.where(t<0,3.3,3.3-.018-.18*np.maximum(t,0)*1e-6/cap)
        axes[0,0].plot(t,terminal,label=label)
    axes[0,0].axhline(3.0,color="C3",ls="--",label="assumed floor3V")
    axes[0,0].set(title="Before source response: fixed180mA deficit",xlabel="time (us)",ylabel="terminal voltage (V)")
    axes[0,0].legend(fontsize=8)
    cap_u=np.linspace(15,150,300)
    drop=.18*50/cap_u+.018
    axes[0,1].plot(cap_u,drop)
    axes[0,1].axhline(.3,color="C3",ls="--",label="3.3V to3.0V budget")
    axes[0,1].set(title="Effective C matters, not only printed value",xlabel="effective capacitance (uF)",ylabel="50us drop with ESR0.1ohm (V)")
    axes[0,1].legend(fontsize=8)
    ramp_t=np.linspace(0,12,700)
    axes[1,0].plot(ramp_t,np.minimum(ramp_t/10,1)*5,label="controlled0-to5V ramp")
    axes[1,0].set(title="1000uF ramp in10ms: capacitor draws0.5A",xlabel="time (ms)",ylabel="capacitor voltage (V)")
    axes[1,0].text(.5,4.25,"System load current is additional.\nNo startup loop stability claimed.",fontsize=8)
    hold=.00602*.9/.5
    hold_t=np.linspace(0,hold,700)
    volts=np.sqrt(25-2*.5*hold_t/(.9*.001))
    axes[1,1].plot(hold_t*1000,volts,label="constant output0.5W, efficiency0.9")
    axes[1,1].axhline(3.6,color="C3",ls="--",label="input stop3.6V assumed")
    axes[1,1].set(title="Independent hold model:10.836ms",xlabel="time (ms)",ylabel="converter input voltage (V)")
    axes[1,1].legend(fontsize=8)
    for ax in axes.flat:
        ax.grid(alpha=.23)
    save(fig,STEMS[2])


def battery_paths_figure():
    fig,axes=plt.subplots(1,2,figsize=(11.5,4.8),gridspec_kw={"width_ratios":[1,1.55]})
    ax=axes[0]
    values=[7.4,5.92,5.328]
    ax.bar([0,1,2],values,color=["C0","C1","C2"],width=.55)
    for index,value in enumerate(values):
        ax.text(index,value+.15,f"{value:g}Wh",ha="center",fontsize=9)
    ax.set_xticks([0,1,2],["3.7V*2Ah","usable0.8","converter0.9"])
    ax.set(title="Battery estimate: energy, not output-side Ah",ylabel="energy (Wh)",ylim=(0,8.7))
    ax.text(.5,8.15,"0.5W load ->10.656h model",ha="center",fontsize=9)
    ax.grid(axis="y",alpha=.2)
    ax=axes[1];ax.set(xlim=(-.15,9.0),ylim=(-.3,5.2),title="Power-path functions, not pin-level wiring")
    ax.axis("off")
    box(ax,(0,3.6),1.5,.8,"External\nsource")
    box(ax,(3.2,3.6),1.7,.8,"Source/path\nmanagement")
    box(ax,(6.3,3.6),1.8,.8,"System supply\n+ load")
    box(ax,(.1,1.35),1.5,.8,"Charging\ncontrol")
    box(ax,(3.2,1.35),1.7,.8,"Battery +\nprotection")
    arrow(ax,(1.5,4),(3.2,4));arrow(ax,(4.9,4),(6.3,4),"SYS")
    arrow(ax,(.85,3.6),(.85,2.15),"input")
    arrow(ax,(1.6,1.75),(3.2,1.75),"charge")
    arrow(ax,(4.05,2.15),(4.05,3.6),"discharge",color="C1",style="--")
    box(ax,(6.3,1.35),1.8,.8,"Voltage/current\nmonitoring")
    arrow(ax,(4.9,1.75),(6.3,1.75),"sense",color="C0",style="--")
    ax.text(.1,.35,"Solid arrows: supply/charge functions.\nDashed paths need corresponding support and conditions.\nReferences and actual pins must be checked in the real design.",fontsize=8)
    save(fig,STEMS[3])


def main():
    global REPLACE_DRAFT
    parser=argparse.ArgumentParser()
    parser.add_argument("--figure",type=int,choices=[1,2,3,4],action="append",help="仅生成指定图，可重复")
    parser.add_argument("--replace-draft",action="store_true",help="本轮未交付工作图局部修复，交付后仍须用户同意")
    args=parser.parse_args()
    if args.replace_draft and not args.figure:
        parser.error("修工作图必须指定图号，禁止整组默认覆盖")
    REPLACE_DRAFT=args.replace_draft
    selected=[x-1 for x in dict.fromkeys(args.figure)] if args.figure else list(range(4))
    start=time.perf_counter();OUT.mkdir(exist_ok=True)
    for index in selected:
        for suffix in ["svg","png"]:
            if (OUT/f"{STEMS[index]}.{suffix}").exists() and not REPLACE_DRAFT:
                raise FileExistsError("本讲图已存在，默认不覆盖")
    functions=[ldo_figure,switching_figure,transient_figure,battery_paths_figure]
    for index in selected:
        functions[index]()
    print(f"runtime_seconds={time.perf_counter()-start:.3f}")
    print("LIMIT: functional/analytic teaching models; no hardware power or charging safety test")


if __name__=="__main__":
    main()
