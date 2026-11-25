"""第10讲四组SVG/PNG，目标 < 8秒；不覆盖本讲或旧讲已有图。

对应 ../10_数字逻辑、电平与接口匹配.md 第2、4、6、8节。
端子连通检查覆盖功能通路、上下拉、分压，并设置错接及缺线负例。
电流、门限、波形和时序均为教学假设，不是实际GPIO或接口测量。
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
from matplotlib.patches import Circle,Rectangle

plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,
                     "svg.fonttype":"path","axes.unicode_minus":False})
OUT=Path(__file__).resolve().parents[1]/"figures"
STEMS=["lec10_fig1_levels","lec10_fig2_output_modes","lec10_fig3_pulls_rise","lec10_fig4_translation_timing"]
INK="#263747"
REPLACE_DRAFT=False


class Circuit:
    def __init__(self,ax):
        self.ax,self.wires,self.parts=ax,[],{}

    def wire(self,a,b):
        self.wires.append((a,b))
        self.ax.plot([a[0],b[0]],[a[1],b[1]],color=INK,lw=1.5)

    def component(self,name,a,b,kind="R"):
        self.parts[name]=(a,b)
        a=np.array(a,dtype=float);b=np.array(b,dtype=float)
        direction=(b-a)/np.linalg.norm(b-a)
        normal=np.array([-direction[1],direction[0]])
        middle=(a+b)/2
        half=.28 if kind=="R" else .18
        self.wire(tuple(a),tuple(middle-half*direction))
        self.wire(tuple(middle+half*direction),tuple(b))
        if kind=="R":
            points=[middle-half*direction+.14*normal,middle+half*direction+.14*normal,
                    middle+half*direction-.14*normal,middle-half*direction-.14*normal]
            self.ax.add_patch(plt.Polygon(points,closed=True,fill=False,edgecolor=INK,lw=1.5))
        else:
            p=middle-half*direction;q=middle+half*direction
            for end in [p,q]:
                self.ax.add_patch(Circle(end,.035,color=INK))
            blade=p+.30*direction+.16*normal
            self.ax.plot([p[0],blade[0]],[p[1],blade[1]],color=INK,lw=1.5)
        label=middle+.36*normal
        self.ax.text(label[0],label[1],name,ha="center",va="center",fontsize=8)

    def dot(self,p):
        self.ax.plot(*p,"o",color=INK,ms=4)

    def ref(self,p):
        x,y=p
        self.ax.plot([x,x],[y,y-.12],color=INK,lw=1.5)
        for i,w in enumerate([.20,.13,.06]):
            yy=y-.12-i*.06
            self.ax.plot([x-w,x+w],[yy,yy],color=INK,lw=1.5)
        self.ax.text(x,y-.45,"REF",ha="center",fontsize=8)

    def verify(self,roles,expected,wires=None):
        segments=self.wires if wires is None else wires
        points=set(roles.values())
        for a,b in segments:
            points.update([a,b])
        for a,b in self.parts.values():
            points.update([a,b])
        parent={p:p for p in points}
        def root(p):
            while parent[p]!=p:
                parent[p]=parent[parent[p]];p=parent[p]
            return p
        for a,b in segments:
            dx,dy=b[0]-a[0],b[1]-a[1]
            for p in points:
                cross=(p[0]-a[0])*dy-(p[1]-a[1])*dx
                on=abs(cross)<1e-9 and min(a[0],b[0])-1e-9<=p[0]<=max(a[0],b[0])+1e-9 and min(a[1],b[1])-1e-9<=p[1]<=max(a[1],b[1])+1e-9
                if on:
                    parent[root(p)]=root(a)
        assert len({root(p) for p in roles.values()})==len(roles),"命名节点被金属线短接"
        for name,(first,second) in expected.items():
            a,b=self.parts[name]
            assert root(a)==root(roles[first]) and root(b)==root(roles[second]),f"{name}接错节点"
            assert root(a)!=root(b),f"{name}被导线旁路"


def setup(ax,title,xmax=5.0):
    ax.set(title=title,xlim=(-.7,xmax),ylim=(-.7,4.3))
    ax.set_aspect("equal");ax.axis("off")


def save(fig,stem):
    fig.tight_layout()
    for suffix in ["svg","png"]:
        path=OUT/f"{stem}.{suffix}"
        if path.exists() and not REPLACE_DRAFT:
            raise FileExistsError("本讲图片已存在，默认不覆盖")
        fig.savefig(path,dpi=150,bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] {stem}: SVG/PNG")


def levels():
    fig,ax=plt.subplots(figsize=(10,4.0))
    rows=[("Driver3.3V guarantees",.4,2.7,3.3),
          ("ReceiverA3.3V requirements",.8,2.0,3.6),
          ("ReceiverB5V requirements",1.5,3.5,5.5)]
    for y,(label,low,high,maximum) in zip([2,1,0],rows):
        ax.plot([0,low],[y,y],color="C0",lw=12,solid_capstyle="butt")
        ax.plot([high,maximum],[y,y],color="C2",lw=12,solid_capstyle="butt")
        ax.text(low,y+.16,f"LOW <= {low:g}V",ha="center",fontsize=8)
        ax.text(high,y+.16,f"HIGH >= {high:g}V",ha="left",fontsize=8)
        ax.text((low+high)/2,y-.28,"not guaranteed",ha="center",color="0.4",fontsize=8)
    ax.set_yticks([2,1,0],[item[0] for item in rows])
    ax.set(xlim=(-.1,5.7),ylim=(-.5,2.5),xlabel="voltage relative to receiver reference (V)",
           title="Hypothetical voltage guarantees: logic and voltage range are separate checks")
    ax.grid(axis="x",alpha=.25)
    save(fig,STEMS[0])


def output_modes():
    fig,axes=plt.subplots(1,3,figsize=(12,4.7))
    for ax,mode in zip(axes,["Push-pull","Open-drain","Three-state"]):
        setup(ax,mode)
        c=Circuit(ax)
        high,out,ref=(2.2,3.8),(2.2,2.0),(2.2,0)
        if mode=="Open-drain":
            c.component("Rpull",high,(2.2,2.6))
            c.wire((2.2,2.6),out)
            expected={"Rpull":("SUPPLY","OUT")}
        else:
            c.component("H path",high,(2.2,2.6),"SW")
            c.wire((2.2,2.6),out)
            expected={"H path":("SUPPLY","OUT")}
        c.wire(out,(2.2,1.5))
        c.component("L path",(2.2,1.5),ref,"SW")
        expected["L path"]=("OUT","REF")
        c.wire(out,(4.1,2.0));c.dot(out);c.ref(ref)
        ax.text(2.2,4.02,"+V",ha="center",fontsize=9)
        ax.text(3.8,2.25,"OUT",ha="center",fontsize=9)
        if mode=="Push-pull":
            caption="HIGH: H on, L off\nLOW: H off, L on"
        elif mode=="Open-drain":
            caption="LOW: L on\nReleased: L off, Rpull charges line"
        else:
            caption="Enabled: H or L drives\nDisabled: both off -> Z"
        ax.text(-.45,.28,caption,fontsize=8)
        c.verify({"SUPPLY":high,"OUT":out,"REF":ref},expected)
    fig.suptitle("Switch symbols denote controlled paths, not one measured operating state",fontsize=10)
    save(fig,STEMS[1])


def pulls_rise():
    fig,axes=plt.subplots(2,2,figsize=(11.5,7.3))
    ax=axes[0,0];setup(ax,"Button example: pullup defines idle HIGH")
    c=Circuit(ax)
    supply,node,ref=(2.0,3.6),(2.0,2.0),(2.0,0)
    c.component("Rpull",supply,(2.0,2.6))
    critical=((2.0,2.6),node)
    c.wire(*critical)
    c.wire(node,(2.0,1.4))
    c.component("button",(2.0,1.4),ref,"SW")
    c.wire(node,(4.0,2.0));c.dot(node);c.ref(ref)
    ax.text(2.0,3.98,"3.3 V",ha="center",fontsize=9)
    ax.text(3.7,2.3,"input",fontsize=9)
    ax.text(-.55,2.85,"Open: HIGH\nPressed: LOW",fontsize=8)
    roles={"SUPPLY":supply,"INPUT":node,"REF":ref}
    mapping={"Rpull":("SUPPLY","INPUT"),"button":("INPUT","REF")}
    c.verify(roles,mapping)
    for name,wires in [("missing pullup to input",[w for w in c.wires if w!=critical]),
                       ("resistor bypass",c.wires+[(supply,node)])]:
        try:
            c.verify(roles,mapping,wires=wires)
        except AssertionError:
            print(f"[OK] topology negative: {name}")
        else:
            raise AssertionError("负例未显形")
    ax=axes[0,1]
    t=np.linspace(0,1.1e-6,700)
    v=3.3*(1-np.exp(-t/(1500*200e-12)))
    ax.plot(t*1e9,v,label="R1.5k, C200pF, zero initial")
    for value,label in [(.99,"30%"),(2.31,"70%"),(2.0,"VIH=2V")]:
        ax.axhline(value,ls="--",lw=.8,label=label)
    ax.set(title="Released open-drain line charges gradually",xlabel="time (ns)",ylabel="voltage (V)")
    ax.legend(fontsize=8,loc="lower right")
    r=np.linspace(500,4000,400)
    ax=axes[1,0]
    for cap,label in [(200e-12,"C200pF"),(800e-12,"C800pF")]:
        ax.plot(r/1000,math.log(.7/.3)*r*cap*1e9,label=label)
    ax.axhline(300,color="C3",ls="--",label="rise limit300ns assumed")
    ax.axvline(1.1,color="0.5",ls=":",label="current Rmin1.1k")
    ax.set(title="Speed sets an upper resistance",xlabel="pullup resistance (kohm)",ylabel="30-70 rise time (ns)")
    ax.legend(fontsize=8,loc="upper left")
    ax=axes[1,1]
    ax.plot(r/1000,3.3/r*1000,label="conservative sink upper")
    ax.axhline(3,color="C3",ls="--",label="3mA budget assumed")
    ax.axvspan(1.1,1.770333752,alpha=.15,color="C2",label="nominal feasible C200pF interval")
    ax.set(title="Current sets a lower resistance",xlabel="pullup resistance (kohm)",ylabel="current upper bound (mA)")
    ax.legend(fontsize=8,loc="upper right")
    for ax in [axes[0,1],axes[1,0],axes[1,1]]:
        ax.grid(alpha=.23)
    save(fig,STEMS[2])


def translation_timing():
    fig,axes=plt.subplots(1,3,figsize=(13,4.6),gridspec_kw={"width_ratios":[1.1,1,1.25]})
    ax=axes[0];setup(ax,"Unidirectional divider model")
    c=Circuit(ax)
    source,node,ref=(2.0,3.6),(2.0,2.0),(2.0,0)
    c.component("Rt12k",source,(2.0,2.5))
    c.wire((2.0,2.5),node)
    c.component("Rb18k",node,ref)
    c.wire(node,(4.0,2.0));c.dot(node);c.ref(ref)
    ax.text(2.0,3.98,"5 V source",ha="center",fontsize=9)
    ax.text(3.05,2.3,"3.0 V nominal",fontsize=8)
    ax.text(-.5,.55,"Input C100pF assumed\nRth=7.2kohm\nNot a two-way translator",fontsize=8)
    c.verify({"SOURCE":source,"INPUT":node,"REF":ref},
             {"Rt12k":("SOURCE","INPUT"),"Rb18k":("INPUT","REF")})
    ax=axes[1]
    scales=np.array([1,.1,.01])
    rises=7200*scales*100e-12*math.log(9)*1e9
    currents=5/(30000*scales)*1000
    ax.bar([0,1,2],rises,color=["C0","C2","C3"],width=.55)
    for pos,rise,current in zip([0,1,2],rises,currents):
        ax.annotate(f"{rise:.1f}ns\n{current:.2f}mA",(pos,rise),xytext=(0,7),
                    textcoords="offset points",ha="center",fontsize=8,
                    bbox={"facecolor":"white","edgecolor":"none","alpha":.95,"pad":1.5})
    ax.axhline(200,color="C3",ls="--",label="200ns limit assumed")
    ax.set_xticks([0,1,2],["12k/18k","1.2k/1.8k","120/180"])
    ax.set(title="Faster divider also loads the source",ylabel="10-90 rise time (ns)",ylim=(0,1900))
    ax.legend(fontsize=8)
    ax=axes[2]
    ax.axvspan(42,50,color="C2",alpha=.16,label="setup need8ns")
    ax.axvspan(50,55,color="C3",alpha=.16,label="hold need5ns")
    ax.axvline(50,color="0.2",ls="--",label="sampling edge50ns")
    ax.plot([0,25,25,54,54,62],[0,0,1,1,0,0],color="C0",lw=1.8,label="one possible data transition")
    ax.text(26,1.10,"latest stable25ns",fontsize=8)
    ax.text(35,-.33,"next change54ns:\nhold window not finished",fontsize=8)
    ax.set(title="Setup passes, hold can still fail",xlabel="time (ns)",yticks=[0,1],ylim=(-.5,1.35),xlim=(0,62))
    ax.legend(fontsize=7,loc="lower left")
    ax.grid(alpha=.23)
    fig.suptitle("Separate teaching assumptions: static level, load, speed and timing",fontsize=10)
    save(fig,STEMS[3])


def main():
    global REPLACE_DRAFT
    parser=argparse.ArgumentParser()
    parser.add_argument("--figure",type=int,choices=[1,2,3,4],action="append",help="仅生成指定图，可重复指定")
    parser.add_argument("--replace-draft",action="store_true",help="仅修本轮尚未交付工作图；交付后覆盖仍须用户同意")
    args=parser.parse_args()
    if args.replace_draft and not args.figure:
        parser.error("工作图修复必须指定图号，禁止默认覆盖全组")
    REPLACE_DRAFT=args.replace_draft
    selected=[i-1 for i in dict.fromkeys(args.figure)] if args.figure else list(range(4))
    start=time.perf_counter();OUT.mkdir(exist_ok=True)
    for index in selected:
        for suffix in ["svg","png"]:
            if (OUT/f"{STEMS[index]}.{suffix}").exists() and not REPLACE_DRAFT:
                raise FileExistsError("本讲图片已存在，未经同意不覆盖")
    functions=[levels,output_modes,pulls_rise,translation_timing]
    for index in selected:
        functions[index]()
    print(f"runtime_seconds={time.perf_counter()-start:.3f}")
    print("LIMIT: hypothetical functional topology and waveforms, no GPIO or protocol hardware test")


if __name__=="__main__":
    main()
