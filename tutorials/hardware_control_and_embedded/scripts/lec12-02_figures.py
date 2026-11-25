"""第12讲四组SVG/PNG，目标 < 8秒；默认拒绝覆盖已有图。

对应 ../12_接地、回流、隔离与抗干扰.md 第3、5、6、8节。
真实绘图端子和金属线核共同参考、耦合电容和串联去耦；缺返回/旁路/错参考负例。
隔离图为功能图，红虚线为潜在旁路，不是建议接线或高压测试图。
所有数值是教学假设，无实物测量、EMC/绝缘认证或三维PCB仿真。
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
STEMS=["lec12_fig1_return","lec12_fig2_coupling","lec12_fig3_decoupling","lec12_fig4_isolation"]
INK="#273747"
REPLACE_DRAFT=False


class Circuit:
    def __init__(self,ax):
        self.ax=ax;self.wires=[];self.parts={}

    def wire(self,a,b):
        a=tuple(float(v) for v in a);b=tuple(float(v) for v in b)
        self.wires.append((a,b))
        self.ax.plot([a[0],b[0]],[a[1],b[1]],color=INK,lw=1.4)

    def dot(self,p):
        self.ax.plot(*p,"o",color=INK,ms=3.8)

    def reference(self,p,label="GR"):
        x,y=p
        self.ax.plot([x,x],[y,y-.1],color=INK,lw=1.4)
        for i,width in enumerate([.2,.13,.06]):
            yy=y-.1-i*.06
            self.ax.plot([x-width,x+width],[yy,yy],color=INK,lw=1.4)
        self.ax.text(x,y-.45,label,ha="center",fontsize=8)

    def component(self,name,a,b,kind="R",label_offset=.5):
        a=np.array(a,dtype=float);b=np.array(b,dtype=float)
        u=(b-a)/np.linalg.norm(b-a);n=np.array([-u[1],u[0]])
        middle=(a+b)/2
        half={"R":.28,"C":.13,"V":.35,"L":.36}[kind]
        first=middle-half*u;second=middle+half*u
        self.parts[name]=(tuple(first),tuple(second))
        self.wire(a,first);self.wire(second,b)
        if kind=="R":
            corners=[first-.14*n,first+.14*n,second+.14*n,second-.14*n]
            self.ax.add_patch(Polygon(corners,closed=True,fill=False,edgecolor=INK,lw=1.4))
        elif kind=="C":
            for center in [first,second]:
                p=center-.25*n;q=center+.25*n
                self.ax.plot([p[0],q[0]],[p[1],q[1]],color=INK,lw=1.6)
        elif kind=="V":
            self.ax.add_patch(Circle(middle,half,fill=False,edgecolor=INK,lw=1.4))
            self.ax.text(*(middle-.13*u),"+",ha="center",va="center",fontsize=11)
            self.ax.text(*(middle+.13*u),"-",ha="center",va="center",fontsize=11)
        else:
            t=np.linspace(-half,half,150)
            points=middle[:,None]+u[:,None]*t+n[:,None]*.10*np.sin(6*math.pi*(t+half)/(2*half))
            self.ax.plot(points[0],points[1],color=INK,lw=1.4)
        self.ax.text(*(middle+label_offset*n),name,ha="center",va="center",fontsize=8)
        return self.wires[-1]

    def verify(self,roles,expected,wires=None,parts=None):
        wires=self.wires if wires is None else wires
        parts=self.parts if parts is None else parts
        points=set(roles.values())
        for a,b in wires:
            points.update([a,b])
        for a,b in parts.values():
            points.update([a,b])
        parents={p:p for p in points}
        def root(p):
            while parents[p]!=p:
                parents[p]=parents[parents[p]];p=parents[p]
            return p
        for a,b in wires:
            dx,dy=b[0]-a[0],b[1]-a[1]
            for p in points:
                cross=(p[0]-a[0])*dy-(p[1]-a[1])*dx
                on=abs(cross)<1e-8 and min(a[0],b[0])-1e-8<=p[0]<=max(a[0],b[0])+1e-8 and min(a[1],b[1])-1e-8<=p[1]<=max(a[1],b[1])+1e-8
                if on:
                    parents[root(p)]=root(a)
        assert len({root(p) for p in roles.values()})==len(roles),"命名节点被金属线短接"
        for name,(first,second) in expected.items():
            a,b=parts[name]
            assert root(a)==root(roles[first]) and root(b)==root(roles[second]),f"{name}端子缺线或错参考"
            assert root(a)!=root(b),f"{name}被金属旁路"


def negative(circuit,roles,expected,label,wires=None,parts=None):
    try:
        circuit.verify(roles,expected,wires=wires,parts=parts)
    except AssertionError:
        print(f"[OK] topology negative: {label}")
    else:
        raise AssertionError("缺陷负例未显形")


def save(fig,stem):
    fig.tight_layout()
    for suffix in ["svg","png"]:
        path=OUT/f"{stem}.{suffix}"
        if path.exists() and not REPLACE_DRAFT:
            raise FileExistsError("本讲图片已存在，默认不覆盖")
        fig.savefig(path,dpi=150,bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] {stem}: SVG/PNG")


def arrow(ax,a,b,color=INK,style="-",label=None):
    ax.annotate("",xy=b,xytext=a,arrowprops={"arrowstyle":"->","lw":1.4,"color":color,"linestyle":style})
    if label:
        x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
        ax.text(x,y+.12,label,color=color,ha="center",fontsize=8)


def block(ax,xy,width,height,text):
    ax.add_patch(Rectangle(xy,width,height,facecolor="#f0f5f8",edgecolor=INK,lw=1.3))
    ax.text(xy[0]+width/2,xy[1]+height/2,text,ha="center",va="center",fontsize=8)


def return_figure():
    fig=plt.figure(figsize=(12,7.4))
    grid=fig.add_gridspec(2,2,width_ratios=[1.35,1],height_ratios=[1.5,.8])
    axes=[fig.add_subplot(grid[0,0]),fig.add_subplot(grid[0,1])]
    plane_ax=fig.add_subplot(grid[1,:])
    ax=axes[0];ax.set(xlim=(-1,9.5),ylim=(-.9,5.4),title="Shared return: sensor reference moves with motor current")
    ax.set_aspect("equal");ax.axis("off")
    c=Circuit(ax)
    vin,ga,gr,signal=(0.,4.5),(2.,2.),(0.,0.),(7.,3.5)
    c.component("Supply",vin,gr,"V",label_offset=-.7)
    c.wire(vin,(5,4.5))
    c.component("Sensor",(2,4.5),ga,"R",label_offset=-.6)
    c.component("Motor branch",(5,4.5),(5,2),"R",label_offset=.85)
    c.wire(ga,(7,2));c.wire(gr,(2,0))
    missing=c.component("Rshared",ga,(2,0),"R",label_offset=-.6)
    c.component("Vs200mV",signal,(7,2),"V",label_offset=.75)
    c.wire(signal,(8.8,3.5))
    for p in [vin,ga,(5,2),(2,0),(7,2)]:
        c.dot(p)
    c.reference(gr)
    ax.text(8.7,3.78,"S",ha="center",fontsize=8)
    ax.text(2.4,2.15,"GA",fontsize=8)
    ax.text(3.7,.65,"Read S relative to GR.\nGA = (Imotor + Isensor)*Rshared",fontsize=8)
    ax.text(2.7,5.02,"Sensor10mA; motor1A; Rshared50mohm",fontsize=8)
    roles={"VIN":vin,"GA":ga,"GR":gr,"S":signal}
    expected={"Supply":("VIN","GR"),"Sensor":("VIN","GA"),"Motor branch":("VIN","GA"),
              "Rshared":("GA","GR"),"Vs200mV":("S","GA")}
    c.verify(roles,expected)
    negative(c,roles,expected,"missing shared return",wires=[w for w in c.wires if w!=missing])
    negative(c,roles,expected,"metal bypasses shared resistance",wires=c.wires+[(ga,(2.,0.))])
    ax=axes[1]
    f=np.logspace(2,8,700);w=2*np.pi*f
    z1=.05+1j*w*200e-9;z2=.20+1j*w*20e-9
    ax.semilogx(f,np.abs(z2/(z1+z2)),label="absI1:0.05ohm,200nH")
    ax.semilogx(f,np.abs(z1/(z1+z2)),label="absI2:0.20ohm,20nH")
    ax.set(title="Independent parallel-return model",xlabel="frequency (Hz)",ylabel="current magnitude for1A total (A)",ylim=(0,1.08))
    ax.text(160,.46,"No branch mutual inductance.\nPhasors sum, not magnitudes.",fontsize=8)
    ax.legend(fontsize=8,loc="lower right");ax.grid(alpha=.23)
    ax=plane_ax;ax.set(xlim=(0,16),ylim=(-.5,3.7),title="Geometric return sketches, not a plane-current field solution")
    ax.axis("off")
    for left,label in [(0.5,"Compatible continuous reference"),(9.0,"Signal crossing a reference slot")]:
        ax.add_patch(Rectangle((left,.4),6.0,2.5,facecolor="#eaf1f8",edgecolor=INK,lw=1))
        ax.text(left+3,3.12,label,ha="center",fontsize=9)
        arrow(ax,(left+.3,2.4),(left+5.7,2.4),color="C0",label="signal direction")
        ax.text(left+.3,2.68,"source",ha="left",fontsize=7)
        ax.text(left+5.7,2.68,"receiver",ha="right",fontsize=7)
    arrow(ax,(6.2,1.9),(.8,1.9),color="C1",label="nearby high-f return")
    ax.add_patch(Rectangle((11.7,1.1),.6,1.8,facecolor="white",edgecolor="0.7",lw=1))
    ax.plot([14.7,12.7,12.7,11.3,11.3,9.3],[1.9,1.9,.7,.7,1.9,1.9],color="C1",lw=1.5)
    arrow(ax,(10.7,1.9),(9.3,1.9),color="C1")
    ax.text(12,.12,"possible detour around slot",ha="center",fontsize=8,color="C1")
    save(fig,STEMS[0])


def coupling_figure():
    fig,axes=plt.subplots(2,2,figsize=(11.7,7.9))
    ax=axes[0,0]
    t=np.linspace(0,2,500)
    shift=np.where(t<1,0,.5)
    ax.plot(t,1.6+shift,label="v1")
    ax.plot(t,1.4+shift,label="v2")
    ax.plot(t,.2+np.zeros_like(t),ls="--",label="Vdiff remains0.2V")
    ax.plot(t,1.5+shift,ls=":",label="Vcommon")
    ax.set(title="Both inputs move, their difference need not",xlabel="illustrative time",ylabel="voltage relative to receiver reference (V)")
    ax.legend(fontsize=8);ax.grid(alpha=.23)
    ax=axes[0,1]
    time_ns=np.concatenate((np.linspace(0,20,160),np.linspace(20,200,700)[1:]))
    edge=20e-9;cc,cv=10e-12,100e-12;slope=5/edge
    for resistance in [10000,1000,100]:
        seconds=time_ns*1e-9;tau=resistance*(cv+cc)
        peak=resistance*cc*slope*(1-np.exp(-edge/tau))
        voltage=np.where(seconds<=edge,resistance*cc*slope*(1-np.exp(-seconds/tau)),peak*np.exp(-np.maximum(seconds-edge,0)/tau))
        ax.plot(time_ns,voltage,label=f"R={resistance:g}ohm")
    ax.set(title="5V/20ns ramp via10pF; victim Cv100pF",xlabel="time (ns)",ylabel="victim voltage (V)")
    ax.legend(fontsize=8);ax.grid(alpha=.23)
    ax=axes[1,0];ax.set(xlim=(-.8,6.8),ylim=(-.7,4.2),title="Coupling capacitance has two actual endpoints")
    ax.set_aspect("equal");ax.axis("off")
    c=Circuit(ax);a,node,ref=(0.,3.),(3.,3.),(0.,0.)
    c.component("va ramp",a,ref,"V",label_offset=-.65)
    c.component("Cc10pF",a,node,"C")
    c.component("R",node,(3,0),"R",label_offset=-.5)
    c.wire(node,(5.5,3));c.component("Cv100pF",(5.5,3),(5.5,0),"C",label_offset=.65)
    c.wire(ref,(5.5,0));c.reference(ref);c.dot(node)
    ax.text(3,3.85,"v",fontsize=9,ha="center")
    expected={"va ramp":("A","REF"),"Cc10pF":("A","V"),"R":("V","REF"),"Cv100pF":("V","REF")}
    roles={"A":a,"V":node,"REF":ref};c.verify(roles,expected)
    wrong=dict(c.parts);wrong["Cc10pF"]=(c.parts["Cc10pF"][0],ref)
    negative(c,roles,expected,"coupling capacitor changed to reference",parts=wrong)
    ax=axes[1,1];ax.set(xlim=(0,8),ylim=(0,4),title="Mutual inductance couples separate loops")
    ax.axis("off")
    for x in [1,5]:
        ax.add_patch(Rectangle((x,.9),2,2,fill=False,edgecolor=INK,lw=1.5))
        arrow(ax,(x+.3,2.9),(x+1.6,2.9),color="C1")
    ax.text(2,.35,"source loop\n1A change in100ns",ha="center",fontsize=8)
    ax.text(6,.35,"victim loop\nM20nH ->0.2V magnitude",ha="center",fontsize=8)
    arrow(ax,(3.2,2),(4.8,2),color="C0",style="--",label="M, not a wire")
    save(fig,STEMS[1])


def decoupling_figure():
    fig,axes=plt.subplots(2,2,figsize=(11.7,8.0))
    ax=axes[0,0];ax.set(xlim=(-.8,7.2),ylim=(-.7,4.9),title="C, ESR and loop L are one series branch")
    ax.set_aspect("equal");ax.axis("off")
    c=Circuit(ax)
    source,node,ref,l_end,r_end=(0.,4.),(3.,4.),(0.,0.),(3.,3.),(3.,2.)
    c.component("Source",source,ref,"V",label_offset=-.65)
    c.component("Feed L",source,node,"L")
    c.component("Loop L",node,l_end,"L")
    c.component("ESR",l_end,r_end,"R")
    cut=c.component("Ceff",r_end,(3,0),"C")
    c.wire(node,(6,4));c.component("IC load",(6,4),(6,0),"R",label_offset=.6)
    c.wire(ref,(6,0));c.reference(ref)
    for p in [node,(3,0),(6,0)]:
        c.dot(p)
    ax.text(4.8,4.2,"VDD",fontsize=8)
    ax.text(3.75,1.1,"Short-time loop:\nC ->IC ->C return",fontsize=8)
    roles={"SRC":source,"VDD":node,"REF":ref,"LEND":l_end,"REND":r_end}
    mapping={"Source":("SRC","REF"),"Feed L":("SRC","VDD"),"Loop L":("VDD","LEND"),
             "ESR":("LEND","REND"),"Ceff":("REND","REF"),"IC load":("VDD","REF")}
    c.verify(roles,mapping)
    negative(c,roles,mapping,"missing capacitor return",wires=[wire for wire in c.wires if wire!=cut])
    ax=axes[0,1]
    f=np.logspace(5,9,1000);w=2*np.pi*f
    for inductance in [1e-9,10e-9]:
        z=.05+1j*(w*inductance-1/(w*100e-9))
        ax.loglog(f,np.abs(z),label=f"complete L={inductance*1e9:g}nH")
    ax.axhline(.5,ls="--",color="C3",label="target0.5ohm scale")
    ax.set(title="C100nF and ESR0.05ohm do not fix high-f Z",xlabel="frequency (Hz)",ylabel="series impedance magnitude (ohm)")
    ax.legend(fontsize=8);ax.grid(alpha=.23,which="both")
    ax=axes[1,0]
    z1=.02+1j*(w*1e-9-1/(w*100e-9));z2=.03+1j*(w*10e-9-1/(w*1e-6))
    parallel=1/(1/z1+1/z2)
    ax.loglog(f,np.abs(z1),label="100nF,1nH,ESR.02")
    ax.loglog(f,np.abs(z2),label="1uF,10nH,ESR.03")
    ax.loglog(f,np.abs(parallel),label="parallel total",lw=2)
    ax.set(title="Parallel antiresonance can raise impedance",xlabel="frequency (Hz)",ylabel="magnitude (ohm)",xlim=(1e5,1e8))
    ax.legend(fontsize=8);ax.grid(alpha=.23,which="both")
    ax=axes[1,1]
    time_ns=np.linspace(0,20,500)
    storage=.1*time_ns*1e-9/100e-9
    ax.plot(time_ns,storage*1000,label="capacitor drop, fixed100mA deficit")
    ax.axhline(5,ls="--",color="C1",label="ESR step5mV separately")
    ax.text(1,14,"Inductive edge term is separate;\nnot a complete voltage minimum.",fontsize=8)
    ax.set(title="Independent20ns charge-deficit model",xlabel="time (ns)",ylabel="voltage term (mV)")
    ax.legend(fontsize=8);ax.grid(alpha=.23)
    save(fig,STEMS[2])


def isolation_figure():
    fig,axes=plt.subplots(1,2,figsize=(12,5.4),gridspec_kw={"width_ratios":[1,1.6]})
    ax=axes[0]
    f=np.logspace(3,8,500)
    for inductance in [80e-9,2e-9]:
        ax.loglog(f,2*np.pi*f*inductance,label=f"bond L={inductance*1e9:g}nH")
    ax.set(title="Shield connection: DC continuity is not high-f Z",xlabel="frequency (Hz)",ylabel="inductive reactance magnitude (ohm)")
    ax.legend(fontsize=8);ax.grid(alpha=.23,which="both")
    ax=axes[1];ax.set(xlim=(-.2,9.9),ylim=(-.5,7.3),title="Isolation boundary: signal, power and external paths")
    ax.axis("off")
    ax.axvspan(4.3,5.0,color="0.85",alpha=.55)
    ax.text(4.65,7.05,"barrier",ha="center",fontsize=9)
    block(ax,(.1,4.2),1.7,1.0,"Logic A\nreference GA")
    block(ax,(3.55,4.2),2.2,1.0,"Signal isolator\nno DC metal path")
    block(ax,(7.25,4.2),2.1,1.0,"Logic B\nreference GB")
    arrow(ax,(1.8,4.7),(3.55,4.7),label="signal")
    arrow(ax,(5.75,4.7),(7.25,4.7),label="signal")
    block(ax,(.1,6.05),1.7,.7,"Power A")
    block(ax,(3.55,6.05),2.2,.7,"Isolated power")
    arrow(ax,(1.8,6.4),(3.55,6.4));arrow(ax,(5.75,6.4),(8.25,6.4),label="power B")
    arrow(ax,(8.25,6.3),(8.25,5.2))
    ax.plot([.95,.95],[4.2,3.3],color=INK,lw=1.4)
    ax.plot([8.25,8.25],[4.2,3.3],color=INK,lw=1.4)
    ax.text(.95,3.05,"GA",ha="center",fontsize=9);ax.text(8.25,3.05,"GB",ha="center",fontsize=9)
    # 两侧电容是电场耦合，不是红色潜在金属旁路。
    c=Circuit(ax);c.component("Cbarrier",(.95,2.45),(8.25,2.45),"C")
    ax.plot([.95,.95],[3.3,2.45],color=INK,lw=1.3)
    ax.plot([8.25,8.25],[3.3,2.45],color=INK,lw=1.3)
    arrow(ax,(.95,1.4),(8.25,1.4),color="C3",style="--",label="Potential shared supply-/USB/measurement bypass")
    ax.text(.15,.2,"Red dashed path, if connected, defeats galvanic separation.\nCbarrier5pF at1kV/us ->5mA displacement-current scale.\nNo safety or working-voltage rating is implied.",fontsize=8)
    save(fig,STEMS[3])


def main():
    global REPLACE_DRAFT
    parser=argparse.ArgumentParser()
    parser.add_argument("--figure",type=int,choices=[1,2,3,4],action="append",help="仅生成所选图，可重复")
    parser.add_argument("--replace-draft",action="store_true",help="仅本轮未交付工作图局部修复；交付后覆盖须用户同意")
    args=parser.parse_args()
    if args.replace_draft and not args.figure:
        parser.error("工作图修复必须指定图号，不可默认整组覆盖")
    REPLACE_DRAFT=args.replace_draft
    selected=[x-1 for x in dict.fromkeys(args.figure)] if args.figure else list(range(4))
    start=time.perf_counter();OUT.mkdir(exist_ok=True)
    for index in selected:
        for suffix in ["svg","png"]:
            if (OUT/f"{STEMS[index]}.{suffix}").exists() and not REPLACE_DRAFT:
                raise FileExistsError("本讲图片已存在，默认不覆盖")
    functions=[return_figure,coupling_figure,decoupling_figure,isolation_figure]
    for index in selected:
        functions[index]()
    print(f"runtime_seconds={time.perf_counter()-start:.3f}")
    print("LIMIT: analytic/function models only, no grounding or isolation hardware certification")


if __name__=="__main__":
    main()
