"""第 03 讲图形：单回路、分压带载、实际电源端电压。目标 < 8 秒。

对应讲义：../03_电压电流功率与基本电路.md
输出：../figures/lec03_fig1_loop.svg / .png
      ../figures/lec03_fig2_divider.svg / .png
      ../figures/lec03_fig3_terminal.svg / .png
图为拓扑示意图，不是标准电气符号图；图内文字只用 ASCII。
"""

from __future__ import annotations

import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

matplotlib.rcParams["svg.fonttype"] = "path"
matplotlib.rcParams["font.family"] = "DejaVu Sans"


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figures"
OUT.mkdir(exist_ok=True)


def wire(ax, x1, y1, x2, y2, lw=1.8, color="0.15"):
    ax.plot([x1, x2], [y1, y2], color=color, lw=lw, solid_capstyle="round")


def source_symbol(ax, x, y_bottom, y_top, gap=0.3):
    """Vertical source between two wire ends: long line = positive (top)."""
    y_mid = (y_bottom + y_top) / 2
    long_y = y_mid + gap * 0.35
    short_y = y_mid - gap * 0.35
    wire(ax, x, y_bottom, x, short_y)
    wire(ax, x, long_y, x, y_top)
    ax.plot([x - 0.28, x + 0.28], [long_y, long_y], color="0.15", lw=2.2)
    ax.plot([x - 0.16, x + 0.16], [short_y, short_y], color="0.15", lw=2.2)
    ax.text(x + 0.22, long_y + 0.06, "+", fontsize=11, ha="center")
    ax.text(x + 0.22, short_y - 0.16, "-", fontsize=11, ha="center")


def resistor_v(ax, x, y_center, w=0.34, h=0.52):
    ax.add_patch(Rectangle((x - w / 2, y_center - h / 2), w, h,
                           fill=False, edgecolor="0.15", lw=1.8))


def ground(ax, x, y):
    """Ground symbol hanging below the bottom rail."""
    wire(ax, x, y, x, y - 0.13)
    for index, half in enumerate([0.22, 0.14, 0.06]):
        yy = y - 0.13 - index * 0.07
        ax.plot([x - half, x + half], [yy, yy], color="0.15", lw=1.8)
    ax.text(x, y - 0.47, "GND", fontsize=8, ha="center")


def fig1() -> None:
    fig, ax = plt.subplots(figsize=(5.6, 4.0))
    # loop
    wire(ax, 0, 3, 4, 3)
    wire(ax, 4, 3, 4, 1.76)
    resistor_v(ax, 4, 1.5)
    wire(ax, 4, 1.24, 4, 0)
    wire(ax, 4, 0, 0, 0)
    wire(ax, 0, 0, 0, 1.35)
    source_symbol(ax, 0, 1.35, 1.75)
    wire(ax, 0, 1.75, 0, 3)
    # current arrow on top wire, pointing right
    ax.annotate("", xy=(2.45, 3.0), xytext=(1.75, 3.0),
                arrowprops=dict(arrowstyle="->", lw=1.8, color="C3"))
    ax.text(2.1, 3.12, "I", color="C3", fontsize=12, ha="center")
    ax.text(-0.95, 1.55, "5 V", fontsize=11, ha="center", rotation=90)
    ax.text(4.55, 1.5, "R = 100 ohm", fontsize=10, va="center")
    ax.text(4.08, 3.05, "A", fontsize=11)
    ax.text(4.08, -0.16, "B", fontsize=11)
    ax.set_xlim(-1.6, 6.0)
    ax.set_ylim(-0.6, 3.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("One loop: source, resistor, current direction", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "lec03_fig1_loop.svg")
    fig.savefig(OUT / "lec03_fig1_loop.png", dpi=150)
    plt.close(fig)


def divider_panel(ax, loaded: bool) -> None:
    # outer loop
    wire(ax, 0, 0, 1.6, 0)
    wire(ax, 1.6, 0, 1.6, 1.09)
    wire(ax, 1.6, 1.61, 1.6, 1.85)
    wire(ax, 1.6, 1.85, 1.6, 2.29)
    wire(ax, 1.6, 2.81, 1.6, 3.0)
    wire(ax, 1.6, 3.0, 0, 3.0)
    wire(ax, 0, 3.0, 0, 1.7)
    wire(ax, 0, 1.3, 0, 0)
    source_symbol(ax, 0, 1.3, 1.7)
    # two resistors on the right branch
    resistor_v(ax, 1.6, 2.55)
    resistor_v(ax, 1.6, 1.35)
    # output node
    ax.plot(1.6, 1.85, "o", color="0.15", ms=5)
    wire(ax, 1.6, 1.85, 2.5, 1.85)
    ax.text(2.57, 1.85, "Uout", fontsize=10, va="center")
    ax.text(1.92, 2.55, "R1", fontsize=10, va="center")
    ax.text(1.92, 1.35, "R2", fontsize=10, va="center")
    ax.text(-0.62, 1.5, "5 V", fontsize=10, ha="center", rotation=90)
    if loaded:
        wire(ax, 2.5, 1.85, 2.5, 1.21)
        resistor_v(ax, 2.5, 0.95)
        wire(ax, 2.5, 0.69, 2.5, 0.0)
        wire(ax, 2.5, 0.0, 1.6, 0.0)
        ax.text(2.85, 0.95, "RL", fontsize=10, va="center")
    ground(ax, 0.8, 0)
    ax.set_xlim(-1.0, 3.8)
    ax.set_ylim(-0.7, 3.4)
    ax.set_aspect("equal")
    ax.axis("off")


def fig2() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.8))
    divider_panel(axes[0], loaded=False)
    axes[0].set_title("Unloaded: Uout = 5*R2/(R1+R2)", fontsize=9)
    divider_panel(axes[1], loaded=True)
    axes[1].set_title("Loaded: RL is in parallel with R2", fontsize=9)
    fig.suptitle("A divider is not a stiff voltage source", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "lec03_fig2_divider.svg")
    fig.savefig(OUT / "lec03_fig2_divider.png", dpi=150)
    plt.close(fig)


def fig3() -> None:
    us, rs = 5.0, 10.0
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    i = [0.0, us / rs]
    u = [us - rs * x for x in i]
    ax.plot(i, u, color="C0", lw=2.0)
    points = [(0.04545, 4.5455, "R = 100 ohm"), (0.25, 2.5, "R = 10 ohm")]
    for cur, volt, label in points:
        ax.plot(cur, volt, "o", color="C3", ms=6)
        ax.annotate(f"{label}\n{volt:.2f} V, {cur*1000:.0f} mA",
                    xy=(cur, volt), xytext=(cur + 0.03, volt + 0.35),
                    fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.8))
    ax.set_xlabel("load current I (A)")
    ax.set_ylabel("terminal voltage (V)")
    ax.set_title("Real source: U = 5 - 10*I", fontsize=10)
    ax.set_xlim(0, 0.52)
    ax.set_ylim(0, 5.4)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "lec03_fig3_terminal.svg")
    fig.savefig(OUT / "lec03_fig3_terminal.png", dpi=150)
    plt.close(fig)


def main() -> int:
    start = time.perf_counter()
    fig1()
    fig2()
    fig3()
    for name in ["lec03_fig1_loop", "lec03_fig2_divider", "lec03_fig3_terminal"]:
        path = OUT / f"{name}.svg"
        print(f"[OK] {name}.svg: {path.stat().st_size} bytes")
    print("expect fig3 points: (0.0455 A, 4.55 V), (0.25 A, 2.50 V)")
    print("runtime_seconds:", round(time.perf_counter() - start, 3))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
