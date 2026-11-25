"""第09讲四组SVG/PNG，目标 < 8秒；仅生成本讲，不覆盖既有图。

对应 ../09_运放、比较器与模拟调理.md 第3、5、7、8节。
图1、4记录真实金属导线和有序输入端；缺反馈及错误输入端做内存负例。
波形、范围、多极点、电压阈值均是教学假设，不是型号曲线或示波器实测。
"""
from __future__ import annotations

import math
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, Rectangle

plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,
                     "svg.fonttype":"path","axes.unicode_minus":False})
OUT=Path(__file__).resolve().parents[1]/"figures"
STEMS=["lec09_fig1_topologies","lec09_fig2_ranges_errors","lec09_fig3_dynamics","lec09_fig4_hysteresis"]
INK="#273747"


class Drawing:
    def __init__(self, ax):
        self.ax,self.wires,self.parts=ax,[],{}

    def wire(self,a,b):
        self.wires.append((a,b))
        self.ax.plot([a[0],b[0]],[a[1],b[1]],color=INK,lw=1.5)

    def resistor(self,name,a,b):
        self.parts[name]=(a,b)
        midpoint=((a[0]+b[0])/2,(a[1]+b[1])/2)
        if a[1]==b[1]:
            direction=1 if b[0]>a[0] else -1
            self.wire(a,(midpoint[0]-0.27*direction,midpoint[1]))
            self.wire((midpoint[0]+0.27*direction,midpoint[1]),b)
            self.ax.add_patch(Rectangle((midpoint[0]-0.27,midpoint[1]-0.13),0.54,0.26,
                                        fill=False,edgecolor=INK,lw=1.5))
            self.ax.text(midpoint[0],midpoint[1]+0.23,name,fontsize=8,ha="center")
        else:
            self.wire(a,(midpoint[0],midpoint[1]+0.27))
            self.wire((midpoint[0],midpoint[1]-0.27),b)
            self.ax.add_patch(Rectangle((midpoint[0]-0.13,midpoint[1]-0.27),0.26,0.54,
                                        fill=False,edgecolor=INK,lw=1.5))
            self.ax.text(midpoint[0]-0.19,midpoint[1],name,fontsize=8,ha="right",va="center")

    def amplifier(self):
        plus,minus,output=(2.5,2.6),(2.5,1.6),(5.1,2.1)
        self.ax.add_patch(Polygon([(3.0,1.1),(3.0,3.1),(4.6,2.1)],closed=True,
                                  fill=False,edgecolor=INK,lw=1.6))
        self.wire(plus,(3.0,2.6))
        self.wire(minus,(3.0,1.6))
        self.wire((4.6,2.1),output)
        self.ax.text(3.13,2.58,"+",ha="center",va="center",fontsize=12)
        self.ax.text(3.13,1.58,"-",ha="center",va="center",fontsize=12)
        self.ax.text(3.64,2.93,"VS+",fontsize=7,ha="center")
        self.ax.text(3.64,1.24,"VS-",fontsize=7,ha="center")
        return plus,minus,output

    def ref(self,a):
        x,y=a
        self.ax.plot([x,x],[y,y-0.12],color=INK,lw=1.4)
        for i,half in enumerate([0.20,0.13,0.06]):
            yy=y-0.12-i*0.06
            self.ax.plot([x-half,x+half],[yy,yy],color=INK,lw=1.4)
        self.ax.text(x,y-0.42,"REF",ha="center",fontsize=8)

    def dot(self,a):
        self.ax.plot(*a,"o",ms=4,color=INK)

    def verify(self,roles,terminals,mapping,wires=None):
        segments=self.wires if wires is None else wires
        points=set(roles.values())|set(terminals)
        for a,b in segments:
            points.update([a,b])
        for a,b in self.parts.values():
            points.update([a,b])
        parent={p:p for p in points}
        def root(p):
            while parent[p]!=p:
                parent[p]=parent[parent[p]]
                p=parent[p]
            return p
        for a,b in segments:
            dx,dy=b[0]-a[0],b[1]-a[1]
            for p in points:
                cross=(p[0]-a[0])*dy-(p[1]-a[1])*dx
                on=abs(cross)<1e-9 and min(a[0],b[0])-1e-9<=p[0]<=max(a[0],b[0])+1e-9 and min(a[1],b[1])-1e-9<=p[1]<=max(a[1],b[1])+1e-9
                if on:
                    parent[root(p)]=root(a)
        assert len({root(p) for p in roles.values()})==len(roles),"命名节点被导线短接"
        for p,label in terminals.items():
            assert root(p)==root(roles[label]),f"输入输出端连接错到{label}"
        for name,(first,second) in mapping.items():
            a,b=self.parts[name]
            assert root(a)==root(roles[first]) and root(b)==root(roles[second]),f"{name}连接错误"
            assert root(a)!=root(b),f"{name}被旁路"


def setup(ax,title):
    ax.set(title=title,xlim=(-0.55,6.4),ylim=(-0.65,4.2))
    ax.set_aspect("equal")
    ax.axis("off")


def save(fig,stem):
    fig.tight_layout()
    for suffix in ["svg","png"]:
        path=OUT/f"{stem}.{suffix}"
        if path.exists():
            raise FileExistsError("已有本讲图，默认不覆盖重跑")
        fig.savefig(path,dpi=150,bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] {stem}: SVG/PNG")


def basic_panel(ax,kind):
    c=Drawing(ax)
    plus,minus,output=c.amplifier()
    junction=(1.8,1.6)
    out_branch=(5.7,2.1)
    c.wire(output,out_branch)
    critical=(out_branch,(5.7,0.8))
    c.wire(*critical)
    c.wire((5.7,0.8),(4.5,0.8))
    c.wire((2.5,0.8),(1.8,0.8))
    c.wire((1.8,0.8),junction)
    c.wire(junction,minus)
    c.dot(junction)
    c.dot(out_branch)
    ax.text(5.77,2.35,"Vout",fontsize=8,ha="center")
    if kind=="follower":
        c.wire((4.5,0.8),(2.5,0.8))
    else:
        c.resistor("R2" if kind=="difference" else "Rf",(4.5,0.8),(2.5,0.8))
    mapping={}
    roles={"OUT":output,"MINUS":junction}
    if kind!="follower":
        mapping["R2" if kind=="difference" else "Rf"]=("OUT","MINUS")
    if kind in ["follower","noninverting"]:
        source=(0.1,2.6)
        c.wire(source,plus)
        ax.text(0.0,2.93,"Vin",fontsize=8)
        roles["INPUT"]=source
        terminals={plus:"INPUT",minus:"MINUS",output:"OUT"}
        if kind=="noninverting":
            c.wire(junction,(0.5,1.6))
            c.resistor("Rg",(0.5,1.6),(0.5,0))
            c.ref((0.5,0))
            roles["REF"]=(0.5,0)
            mapping["Rg"]=("MINUS","REF")
    elif kind=="inverting":
        bias=(0.1,2.6)
        source=(0.1,1.6)
        c.wire(bias,plus)
        c.resistor("Rin",source,junction)
        ax.text(0.0,2.93,"Vb",fontsize=8)
        ax.text(0.0,1.95,"Vin",fontsize=8)
        roles.update({"BIAS":bias,"INPUT":source})
        mapping["Rin"]=("INPUT","MINUS")
        terminals={plus:"BIAS",minus:"MINUS",output:"OUT"}
    else:
        positive=(1.8,2.6)
        first,second,reference=(0.1,1.6),(0.1,2.6),(0.1,3.7)
        c.resistor("R1",first,junction)
        c.resistor("R3",second,positive)
        c.wire(positive,plus)
        c.resistor("R4",reference,(1.8,3.7))
        c.wire((1.8,3.7),positive)
        c.dot(positive)
        ax.text(-0.05,1.93,"V1",fontsize=8)
        ax.text(-0.05,2.93,"V2",fontsize=8)
        ax.text(-0.05,4.0,"Vr",fontsize=8)
        roles.update({"PLUS":positive,"V1":first,"V2":second,"REF":reference})
        mapping.update({"R1":("V1","MINUS"),"R3":("V2","PLUS"),"R4":("REF","PLUS")})
        terminals={plus:"PLUS",minus:"MINUS",output:"OUT"}
    if kind=="follower":
        roles.pop("MINUS")
        terminals[minus]="OUT"
    c.verify(roles,terminals,mapping)
    if kind=="noninverting":
        wrong=dict(terminals)
        wrong[plus],wrong[minus]=wrong[minus],wrong[plus]
        for name,kwargs in [("missing feedback wire",{"wires":[item for item in c.wires if item!=critical]}),
                            ("wrong feedback input",{"terminals":wrong})]:
            try:
                args={"roles":roles,"terminals":terminals,"mapping":mapping}
                args.update(kwargs)
                c.verify(**args)
            except AssertionError:
                print(f"[OK] topology negative: {name}")
            else:
                raise AssertionError("负例未被识别")


def topologies():
    fig,axes=plt.subplots(2,2,figsize=(12,8.2))
    kinds=["follower","noninverting","inverting","difference"]
    titles=["Follower: output back to minus", "Non-inverting: divided output back to minus",
            "Inverting: input resistor and bias", "Difference: matched resistor ratios"]
    for ax,kind,title in zip(axes.flat,kinds,titles):
        setup(ax,title)
        basic_panel(ax,kind)
    fig.suptitle("Signal inputs + / - are not supply pins; supply wiring and protection omitted",fontsize=10)
    save(fig,STEMS[0])


def ranges_errors():
    fig,axes=plt.subplots(1,3,figsize=(12,3.9))
    source=np.linspace(0.0,0.25,600)
    ideal=25*source
    actual=np.clip(100000/(1+100000/25)*source,0.05,4.7)
    ax=axes[0]
    ax.plot(source,ideal,label="ideal gain25")
    ax.plot(source,actual,label="finite A and output limit")
    ax.set(title="Output saturation model",xlabel="input voltage (V)",ylabel="output voltage (V)")
    ax.legend(fontsize=8)
    ax=axes[1]
    ax.axvspan(0.1,4.5,alpha=0.15,color="C2",label="hypothetical common range")
    ax.axvline(0.02,color="C3",ls="--",label="source20mV outside range")
    ax.set(title="Input range is independent of output",xlabel="common input voltage (V)",ylim=(0,1))
    ax.set_yticks([])
    ax.set_xlim(-0.1,5)
    ax.legend(fontsize=8,loc="upper right")
    ax=axes[2]
    values=[12.5,-12.5,12]
    ax.bar([0,1,2],values,color=["C0","C3","C2"],width=0.55)
    ax.axhline(0,color="0.4",lw=0.8)
    ax.set_xticks([0,1,2],["Vos","IB+ x Rs","IB- x Rf"])
    ax.set(title="Signed error terms: sum=12mV",ylabel="output error (mV)")
    for i,value in enumerate(values):
        ax.text(i,value+(0.4 if value>0 else -1.8),f"{value:g}",ha="center",fontsize=8)
    ax.set_ylim(-16,16)
    for ax in axes:
        ax.grid(alpha=0.23)
    fig.suptitle("Independent teaching assumptions: not one component's data sheet",fontsize=10)
    save(fig,STEMS[1])


def dynamics():
    fig,axes=plt.subplots(2,2,figsize=(11.5,7))
    frequency=np.logspace(2,6,700)
    relative=1/np.sqrt(1+(frequency/40010)**2)
    ax=axes[0,0]
    ax.semilogx(frequency,relative,label="G25, one closed pole40.01kHz")
    ax.axhline(1/math.sqrt(2),color="0.5",ls="--")
    ax.set(title="Small-signal bandwidth",xlabel="frequency (Hz)",ylabel="gain / low-frequency gain")
    ax.legend(fontsize=8)
    ax=axes[0,1]
    count=20000
    steps=1000
    f=100000
    dt=1/(f*steps)
    value=2.5
    times=[]
    target_trace=[]
    limited=[]
    for i in range(count):
        t=(i+1)*dt
        target=2.5+math.sin(2*math.pi*f*t)
        change=max(-0.5e6*dt,min(0.5e6*dt,target-value))
        value+=change
        if i>=count-2*steps:
            times.append((t-(count-2*steps)*dt)*1e6)
            target_trace.append(target)
            limited.append(value)
    ax.plot(times,target_trace,label="wanted1Vpeak/100kHz")
    ax.plot(times,limited,label="toy slew limit0.5V/us")
    ax.set(title="Large-signal rate limit (toy model)",xlabel="time (us)",ylabel="voltage (V)")
    ax.legend(fontsize=8,loc="upper right")
    f=np.logspace(2,7,1000)
    for poles,color,label in [([10,100000],"C0","two poles"),([10,100000,20000],"C3","extra20kHz pole")]:
        magnitude=np.full_like(f,100000)
        phase=np.zeros_like(f)
        for pole in poles:
            magnitude/=np.sqrt(1+(f/pole)**2)
            phase-=np.degrees(np.arctan(f/pole))
        axes[1,0].semilogx(f,20*np.log10(magnitude),color=color,label=label)
        axes[1,1].semilogx(f,phase,color=color,label=label)
    axes[1,0].axhline(0,color="0.5",ls="--")
    axes[1,0].set(title="Unity-follower loop gain illustration",xlabel="frequency (Hz)",ylabel="loop magnitude (dB)")
    axes[1,1].axhline(-180,color="0.5",ls="--",label="-180 degrees")
    axes[1,1].set(title="Loop phase: added delay matters",xlabel="frequency (Hz)",ylabel="phase (degrees)")
    for ax in axes.flat:
        ax.grid(alpha=0.23)
        ax.legend(fontsize=8)
    save(fig,STEMS[2])


def hysteresis():
    fig,axes=plt.subplots(1,3,figsize=(13,4.5),gridspec_kw={"width_ratios":[1.6,1,1]})
    ax=axes[0]
    setup(ax,"Inverting hysteresis: signal to minus")
    ax.set_ylim(-0.1,4.4)
    c=Drawing(ax)
    plus,minus,output=c.amplifier()
    positive=(1.6,2.6)
    signal=(0.1,1.6)
    reference=(0.1,3.6)
    c.wire(signal,minus)
    c.wire(positive,plus)
    c.resistor("Rr 10k",reference,(1.6,3.6))
    c.wire((1.6,3.6),positive)
    c.wire(output,(5.8,2.1))
    c.wire((5.8,2.1),(5.8,4.0))
    c.resistor("Rh 100k",(5.8,4.0),(3.0,4.0))
    c.wire((3.0,4.0),(1.6,4.0))
    c.wire((1.6,4.0),positive)
    c.dot(positive)
    c.dot((5.8,2.1))
    ax.text(-0.2,1.90,"Vin",fontsize=8)
    ax.text(-0.2,3.94,"Vr=1.65V",fontsize=8)
    ax.text(5.62,1.20,"Vout\n0 or3.3V",fontsize=8,ha="center")
    ax.text(0.4,0.20,"Rise past1.8V -> LOW\nFall below1.5V -> HIGH",fontsize=8)
    c.verify({"VIN":signal,"VREF":reference,"PLUS":positive,"OUT":output},
             {plus:"PLUS",minus:"VIN",output:"OUT"},
             {"Rr 10k":("VREF","PLUS"),"Rh 100k":("OUT","PLUS")})
    x=np.arange(2000)/100
    source=1.65+0.08*np.sin(2*math.pi*(np.arange(2000)+0.25)/100)
    ax=axes[1]
    ax.plot(x,source,color="C0",lw=0.9)
    ax.axhline(1.8,color="C3",ls="--",label="rising1.8V")
    ax.axhline(1.5,color="C2",ls="--",label="falling1.5V")
    ax.set(title="Input stays inside hysteresis band",xlabel="noise cycles",ylabel="input voltage (V)",ylim=(1.45,1.85))
    ax.legend(fontsize=8)
    ax=axes[2]
    ordinary=np.where(source<1.65,3.3,0)
    ax.plot(x,ordinary,color="0.65",lw=0.8,label="one threshold:39changes")
    ax.axhline(3.3,color="C3",lw=1.6,label="hysteresis:holds initial HIGH")
    ax.set(title="Output is state-dependent",xlabel="noise cycles",ylabel="output voltage (V)",ylim=(-0.2,3.6))
    ax.legend(fontsize=8,loc="center")
    for ax in axes[1:]:
        ax.grid(alpha=0.23)
    fig.suptitle("Ideal3.3V push-pull comparator model, no real component specified",fontsize=10)
    save(fig,STEMS[3])


def main():
    start=time.perf_counter()
    OUT.mkdir(exist_ok=True)
    for stem in STEMS:
        for suffix in ["svg","png"]:
            if (OUT/f"{stem}.{suffix}").exists():
                raise FileExistsError("本讲图片已存在，不覆盖性重跑")
    topologies()
    ranges_errors()
    dynamics()
    hysteresis()
    print(f"runtime_seconds={time.perf_counter()-start:.3f}")
    print("LIMIT: teaching topologies, arbitrary model parameters, no hardware test")


if __name__=="__main__":
    main()
