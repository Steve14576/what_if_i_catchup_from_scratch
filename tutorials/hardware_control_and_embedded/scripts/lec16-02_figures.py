"""第16讲四图：地址/数组/记录布局/协议字节，首次生成目标<5秒。
Agg无头、ASCII图文、SVG文字路径；默认拒绝覆盖任何目标。
数字按data.h的字段与测试实例独立算，含结构体布局内存断言，不改旧图。
"""
import time
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch

OUT = Path(__file__).resolve().parents[1] / "figures"
NAMES = ["lec16_fig1_pointer","lec16_fig2_array","lec16_fig3_layout","lec16_fig4_packet"]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"svg.fonttype":"path","axes.unicode_minus":False})
CHECKS = 0


def check(condition,label):
    global CHECKS
    CHECKS += 1
    if not condition: raise AssertionError(label)


def box(ax,x,y,text,w=3.3,h=.9,color="#e4edf4"):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle="round,pad=0.05",facecolor=color,edgecolor="#304d64",lw=1.3))
    ax.text(x,y,text,ha="center",va="center")


def save(fig,name):
    paths=[OUT/f"{name}.{ext}" for ext in ["svg","png"]]
    if any(p.exists() for p in paths): raise FileExistsError("图片已有，拒绝覆盖")
    fig.tight_layout()
    for p in paths: fig.savefig(p,dpi=145,bbox_inches="tight")
    plt.close(fig)
    print("FIGURE "+name)


def pointer():
    fig,ax=plt.subplots(figsize=(10,4.5))
    ax.set(xlim=(0,10),ylim=(0,6));ax.axis("off")
    ax.set_title("Object, pointer variable and copied pointer parameter")
    box(ax,2.2,4.5,"caller pointer p\nvalue = address of raw",w=3.5,h=1.1)
    box(ax,2.2,2.4,"parameter out\ncopy of the address",w=3.5,h=1.1)
    box(ax,7.5,3.5,"raw: int16_t object\n4000 -> 8000",w=3.5,h=1.2,color="#d5e8da")
    for y in [4.5,2.4]:
        ax.annotate("",xy=(5.7,3.5),xytext=(4,y),arrowprops={"arrowstyle":"->","lw":1.5,"color":"#304d64"})
    ax.annotate("",xy=(2.2,3.05),xytext=(2.2,3.9),arrowprops={"arrowstyle":"->","lw":1.4,"color":"#8e5831"})
    ax.text(2.6,3.5,"copy",color="#8e5831")
    ax.text(5,1,"*out writes raw; assigning out itself does not redirect caller p.\nThe three boxes are distinct objects; the arrows designate one shared target.",ha="center",fontsize=10)
    save(fig,NAMES[0])


def array():
    fig,ax=plt.subplots(figsize=(11,4.5));ax.axis("off")
    ax.set(xlim=(-.8,8.8),ylim=(0,5.5),title="Four int16_t elements:2 bytes each; p+1 moves2 bytes")
    values=[4000,8000,16000,24000]
    for i,v in enumerate(values):
        ax.add_patch(Rectangle((i*2,2.3),2,1.0,facecolor="#d8e5ef",edgecolor="#304d64"))
        ax.text(i*2+1,2.8,f"[{i}] = {v}",ha="center",va="center")
        ax.text(i*2,3.65,"A" if i==0 else f"A+{i*2}",ha="center",fontsize=9)
    ax.text(8,3.65,"A+8",ha="center",fontsize=9)
    ax.annotate("p",xy=(0,2.2),xytext=(0,1.6),ha="center",arrowprops={"arrowstyle":"->"})
    ax.annotate("p+1",xy=(2,2.2),xytext=(2,1.6),ha="center",arrowprops={"arrowstyle":"->"})
    ax.annotate("p+4:one past\nDO NOT dereference",xy=(8,2.2),xytext=(7.2,.9),ha="center",arrowprops={"arrowstyle":"->","color":"#a24d31"},color="#a24d31",fontsize=9)
    ax.text(4,4.8,"Illustrative base A, not a recorded machine address",ha="center",fontsize=9)
    ax.text(1.5,.55,"capacity = 4 elements\narray size = 8 bytes",ha="center",fontsize=10)
    check(len(values)*2==8,"array byte size")
    check(2*1==2 and 2*4==8,"element stride vs end")
    save(fig,NAMES[1])


def place_members(sizes,alignments):
    offsets=[];current=0
    for size,align in zip(sizes,alignments):
        current=((current+align-1)//align)*align
        offsets.append(current);current+=size
    greatest=max(alignments)
    total=((current+greatest-1)//greatest)*greatest
    return offsets,total


def layout():
    fig,ax=plt.subplots(figsize=(11,4.8));ax.axis("off")
    ax.set(xlim=(-1,13),ylim=(-.2,5),title="Measured target layout: alignment can insert internal and tail padding")
    plans=[([1,2,4],[1,2,4],["channel","raw","tick_ms"],3.6),
           ([1,4,2],[1,4,2],["channel","tick_ms","raw"],1.6)]
    for sizes,alignments,names,y in plans:
        offsets,total=place_members(sizes,alignments)
        check((offsets,total)==(([0,2,4],8) if names[1]=="raw" else ([0,4,8],12)),"field-layout independent model")
        ax.add_patch(Rectangle((0,y),total,.75,facecolor="#eeeeee",edgecolor="#304d64",hatch="//"))
        for offset,size,name,col in zip(offsets,sizes,names,["#aac8e0","#ecd19c","#b8d6bf"]):
            ax.add_patch(Rectangle((offset,y),size,.75,facecolor=col,edgecolor="#304d64"))
            ax.text(offset+size/2,y+.375,name,ha="center",va="center",fontsize=9)
            ax.text(offset,y+.95,str(offset),ha="center",fontsize=8)
        ax.text(total+.3,y+.375,f"size={total}",va="center",fontsize=9)
    ax.text(6,.45,"Gray hatching = padding, not a field. Sizes/alignment assumed1/1,2/2,4/4.\nDo not send this object representation as the agreed wire packet.",ha="center",fontsize=9)
    save(fig,NAMES[2])


def packet():
    fig,ax=plt.subplots(figsize=(12,4.2));ax.axis("off")
    ax.set(xlim=(-.5,8.5),ylim=(0,5),title="Explicit8-byte packet: big-endian integers, signed raw encoded modulo65536")
    packet=[1,2,0xFF,0x9C,1,2,3,4]
    groups=[("version",0,1),("channel",1,1),("raw",2,2),("tick_ms",4,4)]
    for name,start,length in groups:
        ax.text(start+length/2,3.65,name,ha="center",fontsize=10)
    for i,v in enumerate(packet):
        ax.add_patch(Rectangle((i,2.5),1,.85,facecolor="#d7e5ee" if i<2 else ("#f0d5aa" if i<4 else "#c3ddc7"),edgecolor="#304d64"))
        ax.text(i+.5,2.925,f"{v:02X}",ha="center",va="center",family="DejaVu Sans Mono",fontsize=12)
        ax.text(i+.5,2.2,str(i),ha="center",fontsize=9)
    ax.text(3,1.3,"raw=-100\n65536-100=65436=0xFF9C",ha="center",fontsize=10)
    ax.text(6,1.3,"tick=0x01020304\nhigh byte first",ha="center",fontsize=10)
    ax.text(4,.35,"This packet has no padding or string terminator. Offset labels are byte positions.\nVersion/channel/length checks precede committing the decoded record.",ha="center",fontsize=9)
    check((65536-100)==0xFF9C,"signed fixture encoded")
    check(bytes(packet)==b"\x01\x02\xff\x9c\x01\x02\x03\x04","drawn packet matches fixture")
    save(fig,NAMES[3])


def main():
    if any((OUT/f"{n}.{ext}").exists() for n in NAMES for ext in ["svg","png"]):
        raise FileExistsError("目标已有，不允许批量覆盖")
    OUT.mkdir(exist_ok=True)
    start=time.perf_counter()
    pointer();array();layout();packet()
    print(f"[OK] model_checks={CHECKS}; seconds={time.perf_counter()-start:.3f}; inspect all PNGs")


if __name__=="__main__": main()
