"""第 04 讲图形：万用表接法、探头地夹、CV/CC 特性。目标 < 8 秒。

对应讲义：../04_仪器测量与通电安全.md
输出：../figures/lec04_fig1_meter.svg / .png
      ../figures/lec04_fig2_probe_ground.svg / .png
      ../figures/lec04_fig3_cvcc.svg / .png
图为拓扑示意图，不是标准电气符号图；图内文字只用 ASCII。
"""

from __future__ import annotations

import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

matplotlib.rcParams["svg.fonttype"] = "path"
matplotlib.rcParams["font.family"] = "DejaVu Sans"

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figures"
OUT.mkdir(exist_ok=True)


def wire(ax, x1, y1, x2, y2, lw=1.8, color="0.15", style="-"):
    ax.plot([x1, x2], [y1, y2], color=color, lw=lw, linestyle=style, solid_capstyle="round")


def source(ax, x, y_bottom, y_top):
    y_mid = (y_bottom + y_top) / 2
    long_y, short_y = y_mid + 0.1, y_mid - 0.1
    wire(ax, x, y_bottom, x, short_y)
    wire(ax, x, long_y, x, y_top)
    ax.plot([x - 0.24, x + 0.24], [long_y, long_y], color="0.15", lw=2.2)
    ax.plot([x - 0.14, x + 0.14], [short_y, short_y], color="0.15", lw=2.2)


def meter(ax, cx, cy, label, color="C0"):
    ax.add_patch(Circle((cx, cy), 0.32, fill=False, edgecolor=color, lw=1.8))
    ax.text(cx, cy, label, fontsize=12, ha="center", va="center", color=color)


def panel_voltmeter(ax) -> None:
    # loop with resistor on top, voltmeter in parallel
    wire(ax, 0, 0, 4, 0)
    wire(ax, 4, 0, 4, 3)
    wire(ax, 4, 3, 2.35, 3)
    ax.add_patch(Rectangle((1.65, 2.74), 0.7, 0.52, fill=False, edgecolor="0.15", lw=1.8))
    wire(ax, 1.65, 3, 0, 3)
    wire(ax, 0, 3, 0, 1.9)
    source(ax, 0, 1.9, 1.1)
    wire(ax, 0, 1.1, 0, 0)
    # voltmeter branch
    wire(ax, 1.65, 2.74, 1.65, 1.55, color="C0")
    wire(ax, 2.35, 2.74, 2.35, 1.55, color="C0")
    wire(ax, 1.65, 1.55, 1.68, 1.55, color="C0")
    meter(ax, 2.0, 1.55, "V", "C0")
    wire(ax, 2.32, 1.55, 2.35, 1.55, color="C0")
    ax.set_title("Voltmeter: in parallel", fontsize=9)


def panel_ammeter(ax) -> None:
    wire(ax, 0, 0, 4, 0)
    wire(ax, 4, 0, 4, 0.8)
    ax.add_patch(Rectangle((3.75, 0.8), 0.5, 0.55, fill=False, edgecolor="0.15", lw=1.8))
    wire(ax, 4, 1.35, 4, 3)
    wire(ax, 4, 3, 2.35, 3)
    meter(ax, 2.0, 3.0, "A", "C3")
    wire(ax, 1.65, 3, 1.68, 3)
    wire(ax, 1.65, 3, 0, 3)
    wire(ax, 0, 3, 0, 1.9)
    source(ax, 0, 1.9, 1.1)
    wire(ax, 0, 1.1, 0, 0)
    ax.set_title("Ammeter: in series", fontsize=9)


def fig1() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.6))
    for ax in axes:
        ax.set_xlim(-0.6, 4.6)
        ax.set_ylim(-0.4, 3.6)
        ax.set_aspect("equal")
        ax.axis("off")
    panel_voltmeter(axes[0])
    panel_ammeter(axes[1])
    fig.suptitle("Two connections, two different meters", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "lec04_fig1_meter.svg")
    fig.savefig(OUT / "lec04_fig1_meter.png", dpi=150)
    plt.close(fig)


def circuit(ax) -> None:
    wire(ax, 0, 0, 2.4, 0)
    wire(ax, 2.4, 0, 2.4, 2.6)
    wire(ax, 2.4, 2.6, 0, 2.6)
    wire(ax, 0, 2.6, 0, 1.85)
    source(ax, 0, 1.85, 1.15)
    wire(ax, 0, 1.15, 0, 0)
    ax.add_patch(Rectangle((2.15, 0.75), 0.5, 0.6, fill=False, edgecolor="0.15", lw=1.8))
    ax.text(2.75, 2.62, "V+", fontsize=9)
    ax.text(2.52, -0.1, "GND", fontsize=8)
    ax.text(-0.35, 1.5, "5 V", fontsize=8, rotation=90, ha="center")


def scope(ax, x0, y0) -> None:
    ax.add_patch(Rectangle((x0, y0), 1.5, 1.2, fill=False, edgecolor="0.15", lw=1.6))
    ax.text(x0 + 0.75, y0 + 0.95, "Scope", fontsize=9, ha="center")
    ax.text(x0 + 0.75, y0 + 0.55, "BNC", fontsize=8, ha="center", color="0.3")
    # internal tie: BNC shell to protective earth
    wire(ax, x0 + 0.75, y0 + 0.42, x0 + 0.75, y0, lw=1.0, color="0.4", style=":")


def pe_symbol(ax, x, y) -> None:
    wire(ax, x, y, x, y - 0.12)
    for i, half in enumerate([0.18, 0.12, 0.06]):
        yy = y - 0.12 - i * 0.06
        ax.plot([x - half, x + half], [yy, yy], color="0.15", lw=1.4)
    ax.text(x, y - 0.38, "PE", fontsize=7, ha="center")


def panel_probe_ok(ax) -> None:
    circuit(ax)
    scope(ax, 3.2, 1.0)
    # probe tip to V+
    wire(ax, 3.2, 1.75, 2.4, 2.6, color="C1")
    # ground clip to GND
    wire(ax, 3.2, 1.35, 2.4, 0.0, color="0.15")
    ax.text(2.52, 1.95, "tip", fontsize=7, color="C1")
    ax.text(3.05, 0.55, "clip", fontsize=7)
    pe_symbol(ax, 3.95, 1.0)
    ax.set_title("Clip on GND: normal", fontsize=9)


def panel_probe_bad(ax) -> None:
    circuit(ax)
    scope(ax, 3.2, 1.0)
    wire(ax, 3.2, 1.75, 2.4, 2.6, color="C1")
    # ground clip wrongly on V+
    wire(ax, 3.2, 1.35, 2.4, 2.6, color="C3", style="--")
    pe_symbol(ax, 3.95, 1.0)
    # short path arrow
    ax.annotate("", xy=(3.78, 0.72), xytext=(2.45, 2.45),
                arrowprops=dict(arrowstyle="->", color="C3", lw=1.6, ls="--"))
    ax.set_title("Clip on V+: short path", fontsize=9)


def fig2() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.6))
    for ax in axes:
        ax.set_xlim(-0.6, 5.0)
        ax.set_ylim(-0.8, 3.2)
        ax.set_aspect("equal")
        ax.axis("off")
    panel_probe_ok(axes[0])
    panel_probe_bad(axes[1])
    fig.suptitle("Oscilloscope ground clip is tied to protective earth", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "lec04_fig2_probe_ground.svg")
    fig.savefig(OUT / "lec04_fig2_probe_ground.png", dpi=150)
    plt.close(fig)


def fig3() -> None:
    v_set, i_lim = 5.0, 0.5
    fig, ax = plt.subplots(figsize=(6.0, 3.8))
    ax.plot([0, i_lim], [v_set, v_set], color="C0", lw=2.2, label="CV: V fixed")
    ax.plot([i_lim, i_lim], [v_set, 0], color="C3", lw=2.2, label="CC: I limited")
    ax.plot(0.5, 2.5, "o", color="0.2", ms=6)
    ax.annotate("5 ohm load\nwants 1 A, gets 0.5 A\nV drops to 2.5 V",
                xy=(0.5, 2.5), xytext=(0.58, 3.55), fontsize=8,
                arrowprops=dict(arrowstyle="-", lw=0.8))
    ax.set_xlabel("load current I (A)")
    ax.set_ylabel("output voltage (V)")
    ax.set_title("CV/CC crossover: voltage limit 5 V, current limit 0.5 A", fontsize=9)
    ax.set_xlim(0, 0.9)
    ax.set_ylim(0, 5.6)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "lec04_fig3_cvcc.svg")
    fig.savefig(OUT / "lec04_fig3_cvcc.png", dpi=150)
    plt.close(fig)


def main() -> int:
    start = time.perf_counter()
    fig1()
    fig2()
    fig3()
    for name in ["lec04_fig1_meter", "lec04_fig2_probe_ground", "lec04_fig3_cvcc"]:
        path = OUT / f"{name}.svg"
        print(f"[OK] {name}.svg: {path.stat().st_size} bytes")
    print("expect fig3: CV to 0.5 A at 5 V, then CC at 0.5 A; 5 ohm point at (0.5 A, 2.5 V)")
    print("runtime_seconds:", round(time.perf_counter() - start, 3))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
