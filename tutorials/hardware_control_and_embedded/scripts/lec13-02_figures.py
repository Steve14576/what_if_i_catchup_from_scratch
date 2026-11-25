"""第13讲三张解释图：Agg无头、ASCII图中文字、SVG转路径，目标<8秒。

--only 1/2/3用于首次单图制作；每张目标已存在即拒绝覆盖。
原理图是教学简图，实际板级电路见sources/lec13保存的Adafruit原文。
读者解释、参数与证据边界：13_数据手册、原理图与元件选型.md。
"""
from __future__ import annotations

import argparse
import math
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from matplotlib.ticker import FuncFormatter

plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,
                     "svg.fonttype":"path","axes.unicode_minus":False})
OUT=Path(__file__).resolve().parents[1]/"figures"
COLOR="#253e50"
COUNT=0


def check(condition,label):
    global COUNT
    COUNT+=1
    if not condition:
        raise AssertionError(label)


def connected(wires,points):
    points=set(points)
    for a,b in wires:
        points.update([a,b])
    parent={p:p for p in points}
    def root(p):
        while parent[p]!=p:
            parent[p]=parent[parent[p]]
            p=parent[p]
        return p
    for a,b in wires:
        for p in points:
            cross=(p[0]-a[0])*(b[1]-a[1])-(p[1]-a[1])*(b[0]-a[0])
            if abs(cross)<1e-9 and min(a[0],b[0])-1e-9<=p[0]<=max(a[0],b[0])+1e-9 and min(a[1],b[1])-1e-9<=p[1]<=max(a[1],b[1])+1e-9:
                parent[root(p)]=root(a)
    return {p:root(p) for p in points}


def save(fig,name):
    paths=[OUT/f"{name}.{suffix}" for suffix in ["svg","png"]]
    if any(p.exists() for p in paths):
        raise FileExistsError("解释图已存在，拒绝覆盖")
    OUT.mkdir(exist_ok=True)
    fig.tight_layout()
    for p in paths:
        fig.savefig(p,dpi=145,bbox_inches="tight")
    plt.close(fig)
    print(f"FIGURE {name}: SVG/PNG created")


def pins():
    fig,axes=plt.subplots(1,2,figsize=(13,5.5),gridspec_kw={"width_ratios":[1,2]})
    ax=axes[0]
    ax.set(xlim=(0,5),ylim=(0,6.5),title="DGS / VSSOP10: TOP VIEW")
    ax.axis("off")
    ax.add_patch(Rectangle((1.5,1.5),2,4,fill=False,lw=1.8,edgecolor=COLOR))
    ax.add_patch(Circle((1.8,5.15),.09,color=COLOR))
    left=["1 ADDR","2 ALERT/RDY","3 GND","4 AIN0","5 AIN1"]
    right=["10 SCL","9 SDA","8 VDD","7 AIN3","6 AIN2"]
    for i,(a,b) in enumerate(zip(left,right)):
        y=5-i*.7
        ax.plot([1.15,1.5],[y,y],color=COLOR,lw=2)
        ax.plot([3.5,3.85],[y,y],color=COLOR,lw=2)
        ax.text(1.08,y,a,ha="right",va="center",fontsize=9)
        ax.text(3.92,y,b,va="center",fontsize=9)
    ax.text(2.5,.85,"Pin number follows the package,\nnot the symbol drawing position.",ha="center",fontsize=9)
    ax=axes[1]
    ax.set(xlim=(-.2,11.8),ylim=(0,7),title="Task wiring: one10k pot, ADS1115 QT board")
    ax.axis("off")
    ax.add_patch(Rectangle((.2,1.6),2.2,4.6,fill=False,lw=1.5,edgecolor=COLOR))
    ax.add_patch(Rectangle((4.5,1.6),2.6,4.6,fill=False,lw=1.5,edgecolor=COLOR))
    ax.text(1.3,5.9,"UNO R3",ha="center")
    ax.text(5.8,5.9,"QT module",ha="center")
    wires=[];parts={}
    def wire(a,b):
        wires.append((a,b));ax.plot([a[0],b[0]],[a[1],b[1]],color=COLOR,lw=1.6)
    # 四条平行信号：不以同名模拟口误连UNO与ADC。
    labels=[("5V","VIN",5.2),("GND","GND",4.3),("SCL=A5","SCL",3.4),("SDA=A4","SDA",2.5)]
    for l,r,y in labels:
        wire((2.4,y),(4.5,y))
        ax.text(2.25,y,l,ha="right",va="center",fontsize=8)
        ax.text(4.65,y,r,va="center",fontsize=8)
    ap,am,ain=(7.1,5.2),(7.1,2.5),(7.1,3.9)
    top,bottom,w=(10.,6.),(10.,.8),(10.,3.9)
    wire(ap,(8.4,5.2));wire((8.4,5.2),(8.4,6.));wire((8.4,6.),top)
    wire(am,(8.4,2.5));wire((8.4,2.5),(8.4,.8));wire((8.4,.8),bottom)
    wire(ain,w)
    for name,a,b in [("upper",top,w),("lower",w,bottom)]:
        cy=(a[1]+b[1])/2
        upper=(10.,cy+.4);lower=(10.,cy-.4)
        wire(a,upper);wire(lower,b)
        parts[name]=(upper,lower)
        ax.add_patch(Rectangle((9.83,cy-.4),.34,.8,fill=False,lw=1.4,edgecolor=COLOR))
        ax.text(10.35,cy,"5k at midpoint",va="center",fontsize=8)
    ax.text(6.9,5.2,"A+",ha="right",va="center",fontsize=8)
    ax.text(6.9,3.9,"A0",ha="right",va="center",fontsize=8)
    ax.text(6.9,2.5,"A-",ha="right",va="center",fontsize=8)
    ax.text(5.8,.85,"Module boundary, not IC footprint.\nA1..A3 -> A- for the first one-pot test.",ha="center",fontsize=9)
    for p in [top,bottom,w]:
        ax.plot(*p,"o",color=COLOR,ms=4)
    required=[ap,am,ain,top,bottom,w]+[p for pair in parts.values() for p in pair]
    nets=connected(wires,required)
    check(nets[ap]==nets[top],"pot excitation from A+")
    check(nets[am]==nets[bottom],"pot return to A-")
    check(nets[ain]==nets[w],"wiper to ADC A0")
    for name,(a,b) in parts.items():
        check(nets[a]!=nets[b],"pot section not metal bypassed")
    check(len({nets[ap],nets[am],nets[ain]})==3,"three distinct pot terminal nets")
    no_return=[pair for pair in wires if pair!=(am,(8.4,2.5))]
    bad=connected(no_return,required)
    check(bad[am]!=bad[bottom],"missing return negative example detected")
    bad=connected(wires+[(ap,am)],required)
    check(bad[ap]==bad[am],"supply-reference short negative example detected")
    # 上下段端子与滑动端连接，独立于设计标签检查。
    check(nets[parts["upper"][1]]==nets[w],"upper terminal joins wiper")
    check(nets[parts["lower"][0]]==nets[w],"lower terminal joins wiper")
    save(fig,"lec13_fig1_pins")


def ranges():
    fig,axes=plt.subplots(1,2,figsize=(12,4.8))
    ax=axes[0]
    ax.set(title="3.3V supply, +/-4.096V full scale",xlim=(-4.7,4.7),ylim=(0,3.4),xlabel="Voltage (V)")
    ax.set_yticks([1,2,3],["Usable single-ended","Allowed per pin","ADC scale"])
    ax.plot([-4.096,4.096],[3,3],lw=12,color="#e7b675",solid_capstyle="butt")
    ax.plot([0,3.3],[2,2],lw=12,color="#5f94b8",solid_capstyle="butt")
    ax.plot([0,3.3],[1,1],lw=12,color="#5c9e79",solid_capstyle="butt")
    ax.axvline(0,color=COLOR,lw=.8);ax.axvline(3.3,color=COLOR,lw=.8,ls="--")
    ax.text(-4.1,3.2,"-4.096",fontsize=8);ax.text(3.3,3.2,"+4.096",fontsize=8)
    ax.text(3.3,.35,"3.3V",ha="center")
    ax.text(-4.3,.35,"The unused scale does not\nraise analog-pin voltage limits.",fontsize=9)
    ax=axes[1]
    ax.set(title="Ideal code spacing around2.5V",xlabel="Input voltage (V)",ylabel="Reconstructed voltage (V)")
    v=[2.493+i*.00003 for i in range(467)]
    for bits,label,color in [(12,"ADS1015:3mV", "#c27437"),(16,"ADS1115:0.1875mV","#315f93")]:
        q=12.288/(2**bits)
        ys=[round(x/q)*q for x in v]
        ax.plot(v,ys,label=label,color=color,lw=1.4)
    ax.plot(v,v,ls="--",lw=.8,color="#777777",label="ideal voltage")
    ax.legend(fontsize=9);ax.grid(alpha=.25)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x:.3f}"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x:.3f}"))
    check(math.isclose(12.288/65536,.0001875),"drawn16bit spacing")
    check(math.isclose(12.288/4096,.003),"drawn12bit spacing")
    save(fig,"lec13_fig2_ranges")


def timing():
    fig,axes=plt.subplots(2,1,figsize=(11,6.3))
    ax=axes[0]
    ax.set(title="One data bit:100ns required setup, sample at t=0",xlim=(-240,180),ylim=(-.25,2.7),xlabel="Time (ns)")
    ax.plot([-240,-100,-100,180],[0,0,1,1],color="#315f93",lw=1.8,label="SDA")
    ax.plot([-240,0,0,180],[1.45,1.45,2.45,2.45],color="#5c9e79",lw=1.8,label="SCL")
    ax.axvspan(-100,0,color="#e7b675",alpha=.35)
    ax.axvline(0,color=COLOR,ls="--",lw=1)
    ax.text(-55,.4,"stable",ha="center")
    ax.text(8,1.8,"sample edge")
    ax.set_yticks([.5,1.95],["SDA","SCL"]);ax.legend(loc="upper left",fontsize=8)
    ax=axes[1]
    ax.set(title="Four channels:128SPS,-10% rate,81clocks at100kHz per channel",xlim=(0,51),ylim=(-.5,1.8),xlabel="Round time (ms)")
    ax.set_yticks([])
    conversion=1000/(.9*128);bus=.81;wake=.025
    cursor=0.
    for i in range(4):
        ax.broken_barh([(cursor,bus+wake)],(.25,.6),facecolors="#c27437")
        cursor+=bus+wake
        ax.broken_barh([(cursor,conversion)],(.25,.6),facecolors="#315f93")
        ax.text(cursor+conversion/2,.55,f"CH{i}",color="white",ha="center",va="center",fontsize=10)
        cursor+=conversion
    ax.broken_barh([(cursor,50-cursor)],(.25,.6),facecolors="#b9d9c3")
    ax.text(cursor+(50-cursor)/2,.55,"remaining",ha="center",fontsize=8)
    ax.axvline(50,color=COLOR,ls="--")
    ax.text(1,1.2,"Orange: minimum bus+wake model. Blue: conversion.\nActual polling, prints and scheduling need extra time.",fontsize=9)
    ax.text(cursor,-.1,f"{cursor:.3f}ms",ha="center",fontsize=9)
    check(math.isclose(cursor,38.062222222222225),"drawn timeline matches model")
    check(0<cursor<50,"positive remaining interval")
    save(fig,"lec13_fig3_timing")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--only",type=int,choices=[1,2,3])
    args=parser.parse_args();start=time.perf_counter()
    for i,func in enumerate([pins,ranges,timing],1):
        if args.only is None or args.only==i:
            func()
    print(f"[OK] drawing_checks={COUNT}; seconds={time.perf_counter()-start:.3f}; source figures untouched")


if __name__=="__main__":
    main()
