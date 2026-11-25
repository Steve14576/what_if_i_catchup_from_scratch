"""第15讲三张图：循环跳转、传值与返回、多文件构建，目标<5秒。
Agg无头、DejaVu完整ASCII、SVG字转路径；默认拒绝覆盖任何已有目标。
解释与证据边界见15_C控制流、函数与代码组织.md；不运行旧绘图脚本。
"""
from pathlib import Path
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parents[1] / "figures"
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":10,
                     "svg.fonttype":"path", "axes.unicode_minus":False})
NAMES=["lec15_fig1_loop","lec15_fig2_calls","lec15_fig3_modules"]


def box(ax, x, y, text, width=3.1, height=.85, color="#e5edf3"):
    ax.add_patch(FancyBboxPatch((x-width/2,y-height/2),width,height,
                 boxstyle="round,pad=0.06,rounding_size=0.10",facecolor=color,
                 edgecolor="#304d64",lw=1.25))
    ax.text(x,y,text,ha="center",va="center",fontsize=10)


def arrow(ax,a,b):
    ax.annotate("",xy=b,xytext=a,arrowprops={"arrowstyle":"->","color":"#304d64","lw":1.4})


def save(fig,name):
    paths=[OUT/f"{name}.{ext}" for ext in ["svg","png"]]
    if any(p.exists() for p in paths):
        raise FileExistsError("本讲图已存在，拒绝覆盖")
    fig.tight_layout()
    for path in paths:
        fig.savefig(path,dpi=145,bbox_inches="tight")
    plt.close(fig)
    print("FIGURE "+name)


def loop():
    fig,ax=plt.subplots(figsize=(10,6))
    ax.set(xlim=(0,10),ylim=(.5,9));ax.axis("off")
    ax.set_title("for: condition, body, update; continue and break have different targets",fontsize=12)
    box(ax,3.5,8,"initialize: channel = 0")
    box(ax,3.5,6.4,"test: channel < 4?")
    box(ax,3.5,4.6,"body: read / process")
    box(ax,3.5,2.8,"update: channel += 1")
    box(ax,8,6.4,"after the loop",width=2.7,color="#d9eadf")
    arrow(ax,(3.5,7.55),(3.5,6.85));arrow(ax,(3.5,5.95),(3.5,5.05))
    ax.text(3.8,5.5,"true",fontsize=9)
    arrow(ax,(5.1,6.4),(6.6,6.4));ax.text(5.8,6.65,"false",ha="center",fontsize=9)
    arrow(ax,(3.5,4.15),(3.5,3.25))
    ax.text(3.8,3.65,"normal end\nor continue",fontsize=9,va="center")
    # 更新后沿左边返回条件，不会重新初始化。
    ax.plot([1.9,1,1],[2.8,2.8,6.4],color="#304d64",lw=1.4)
    arrow(ax,(1,6.4),(1.9,6.4));ax.text(.8,4.3,"repeat",rotation=90,ha="center",fontsize=9)
    ax.plot([5.1,8],[4.6,4.6],color="#af5432",lw=1.5)
    ax.annotate("",xy=(8,5.95),xytext=(8,4.6),arrowprops={"arrowstyle":"->","color":"#af5432","lw":1.4})
    ax.text(6.4,4.85,"break: no update",color="#af5432",ha="center",fontsize=9)
    ax.text(3.5,1.2,"while continue -> condition\ndo continue -> final condition",ha="center",fontsize=10)
    ax.text(8,2.5,"Only the closest loop / switch\nis ended by break.",ha="center",fontsize=9)
    save(fig,NAMES[0])


def calls():
    fig,axes=plt.subplots(1,2,figsize=(12,4.8))
    for ax in axes:
        ax.set(xlim=(0,6),ylim=(0,6.5));ax.axis("off")
    ax=axes[0];ax.set_title("change_copy(count): only the parameter changes",fontsize=11)
    box(ax,1.45,5.5,"caller count = 4",width=2.6)
    box(ax,4.5,4.25,"parameter = 4\nthen parameter = 5",width=2.6,height=1.0,color="#f4dfc7")
    arrow(ax,(2.5,5.1),(3.4,4.65));ax.text(3.15,5.2,"copy value",ha="center",fontsize=9)
    box(ax,1.45,2.6,"caller count still 4",width=2.6,color="#d9eadf")
    arrow(ax,(3.4,3.85),(2.5,3.05));ax.text(3.3,3.35,"return (void)",ha="center",fontsize=9)
    ax.text(3,1.15,"Same name does not mean same object.\nNo assignment to the caller occurred.",ha="center",fontsize=9)
    ax=axes[1];ax.set_title("count = increment(count): caller uses the result",fontsize=11)
    box(ax,1.45,5.5,"caller count = 4",width=2.6)
    box(ax,4.5,4.25,"parameter = 4\nreturn 4 + 1",width=2.6,height=1.0,color="#f4dfc7")
    arrow(ax,(2.5,5.1),(3.4,4.65));ax.text(3.15,5.2,"copy value",ha="center",fontsize=9)
    box(ax,1.45,2.6,"assign returned 5\ncaller count = 5",width=2.6,height=1.0,color="#d9eadf")
    arrow(ax,(3.4,3.85),(2.5,3.05));ax.text(3.3,3.35,"result = 5",ha="center",fontsize=9)
    ax.text(3,1.15,"Without count = ..., the result is discarded\nand caller count stays 4.",ha="center",fontsize=9)
    save(fig,NAMES[1])


def modules():
    fig,ax=plt.subplots(figsize=(11,6.2))
    ax.set(xlim=(0,10),ylim=(0,10));ax.axis("off")
    ax.set_title("File inclusion / build dependencies are not execution order",fontsize=12)
    box(ax,5,9,"sample.h: shared declarations",width=4)
    box(ax,2,7.2,"main.c + sample.h",width=3)
    box(ax,8,7.2,"sample.c + sample.h",width=3)
    arrow(ax,(3.9,8.55),(2.5,7.65));arrow(ax,(6.1,8.55),(7.5,7.65))
    box(ax,2,5.6,"compile -> main.o",width=3)
    box(ax,8,5.6,"compile -> sample.o",width=3)
    arrow(ax,(2,6.75),(2,6.05));arrow(ax,(8,6.75),(8,6.05))
    box(ax,5,3.9,"link both objects -> task",width=4,color="#d9eadf")
    arrow(ax,(2.6,5.15),(3.8,4.35));arrow(ax,(7.4,5.15),(6.2,4.35))
    ax.text(5,2.85,"At runtime:",ha="center",fontsize=10)
    box(ax,1.5,1.8,"main",width=2)
    box(ax,6.5,2.15,"sample_read",width=3)
    box(ax,6.5,1.05,"sample_volts",width=3)
    arrow(ax,(2.55,1.95),(4.9,2.15));ax.text(3.6,2.3,"1: call / return",ha="center",fontsize=9)
    arrow(ax,(2.55,1.6),(4.9,1.05));ax.text(3.6,1.25,"2: call / return",ha="center",fontsize=9)
    ax.text(5,.30,"Call order is written in main, not determined by the filename or link order.",ha="center",fontsize=9)
    save(fig,NAMES[2])


def main():
    if any((OUT/f"{name}.{ext}").exists() for name in NAMES for ext in ["svg","png"]):
        raise FileExistsError("目标中有现存图，拒绝覆盖")
    start=time.perf_counter()
    OUT.mkdir(exist_ok=True)
    loop();calls();modules()
    print(f"[OK] three figures; seconds={time.perf_counter()-start:.3f}; inspect PNG before delivery")


if __name__=="__main__":
    main()
