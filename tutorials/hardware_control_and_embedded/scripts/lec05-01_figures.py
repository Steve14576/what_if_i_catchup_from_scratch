"""第 05 讲图形：电容/电感实际模型、电阻降额示意。目标 < 8 秒。

对应讲义：../05_电阻电容电感与实际参数.md
输出：../figures/lec05_fig1_cap_model.svg / .png
      ../figures/lec05_fig2_ind_model.svg / .png
      ../figures/lec05_fig3_derating.svg / .png
图为概念示意，不是具体器件数据；图内文字只用 ASCII。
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


def box(ax, x, y, w, h, label, color="0.15"):
    ax.add_patch(Rectangle((x, y), w, h, fill=False, edgecolor=color, lw=1.8))
    ax.text(x + w / 2, y + h / 2, label, fontsize=9, ha="center", va="center")


def wire(ax, x1, y1, x2, y2, color="0.15", lw=1.8):
    ax.plot([x1, x2], [y1, y2], color=color, lw=lw, solid_capstyle="round")


def fig1() -> None:
    fig, ax = plt.subplots(figsize=(7.0, 2.6))
    # terminals
    wire(ax, 0.2, 1.2, 0.8, 1.2)
    box(ax, 0.8, 0.85, 1.5, 0.7, "C (ideal)")
    wire(ax, 2.3, 1.2, 2.7, 1.2)
    box(ax, 2.7, 0.95, 1.0, 0.5, "ESR")
    wire(ax, 3.7, 1.2, 4.1, 1.2)
    box(ax, 4.1, 0.95, 1.0, 0.5, "ESL")
    wire(ax, 5.1, 1.2, 5.7, 1.2)
    ax.text(0.15, 0.75, "1", fontsize=8)
    ax.text(5.75, 0.75, "2", fontsize=8)
    ax.text(1.55, 1.75, "series model", fontsize=9, ha="center", color="0.3")
    ax.text(3.0, 0.45, "ESR: loss and heating", fontsize=8, color="C3")
    ax.text(4.25, 0.45, "ESL: high-frequency limit", fontsize=8, color="C0")
    ax.set_xlim(0, 6.2)
    ax.set_ylim(0.2, 2.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Real capacitor: ideal C plus ESR and ESL", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "lec05_fig1_cap_model.svg")
    fig.savefig(OUT / "lec05_fig1_cap_model.png", dpi=150)
    plt.close(fig)


def fig2() -> None:
    fig, ax = plt.subplots(figsize=(7.0, 2.8))
    wire(ax, 0.2, 1.2, 0.8, 1.2)
    box(ax, 0.8, 0.85, 1.2, 0.7, "DCR")
    wire(ax, 2.0, 1.2, 2.4, 1.2)
    # inductor as coil-ish box
    ax.add_patch(Rectangle((2.4, 0.85), 1.5, 0.7, fill=False, edgecolor="0.15", lw=1.8))
    ax.text(3.15, 1.2, "L (ideal)", fontsize=9, ha="center", va="center")
    wire(ax, 3.9, 1.2, 5.9, 1.2)
    # parasitic capacitance in parallel across L
    wire(ax, 2.2, 1.2, 2.2, 1.9)
    wire(ax, 2.2, 1.9, 2.9, 1.9)
    wire(ax, 2.9, 1.78, 2.9, 2.02)
    wire(ax, 3.1, 1.78, 3.1, 2.02)
    wire(ax, 3.1, 1.9, 4.1, 1.9)
    wire(ax, 4.1, 1.9, 4.1, 1.2)
    ax.text(3.1, 2.18, "parasitic C", fontsize=8, ha="center")
    ax.text(1.4, 0.45, "DCR: DC loss", fontsize=8, color="C3")
    ax.text(4.3, 0.45, "parasitic C: self-resonance", fontsize=8, color="C0")
    ax.set_xlim(0, 6.2)
    ax.set_ylim(0.2, 2.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Real inductor: L plus DCR and parasitic capacitance", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "lec05_fig2_ind_model.svg")
    fig.savefig(OUT / "lec05_fig2_ind_model.png", dpi=150)
    plt.close(fig)


def fig3() -> None:
    temps = [0, 25, 70, 100, 125, 150]
    ratio = [1.0, 1.0, 1.0, 0.67, 0.33, 0.0]
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    ax.plot(temps, ratio, "o-", color="C0", lw=2.0)
    ax.axvline(70, color="0.6", ls="--", lw=1.0)
    ax.text(72, 0.92, "derating starts", fontsize=8, color="0.4")
    ax.set_xlabel("ambient temperature (degC)")
    ax.set_ylabel("allowed power (fraction of rated)")
    ax.set_title("Resistor derating: concept only, not a datasheet curve", fontsize=9)
    ax.set_xlim(0, 160)
    ax.set_ylim(0, 1.1)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "lec05_fig3_derating.svg")
    fig.savefig(OUT / "lec05_fig3_derating.png", dpi=150)
    plt.close(fig)


def main() -> int:
    start = time.perf_counter()
    fig1()
    fig2()
    fig3()
    for name in ["lec05_fig1_cap_model", "lec05_fig2_ind_model", "lec05_fig3_derating"]:
        path = OUT / f"{name}.svg"
        print(f"[OK] {name}.svg: {path.stat().st_size} bytes")
    print("expect: three concept figures; fig3 is illustrative, not device data")
    print("runtime_seconds:", round(time.perf_counter() - start, 3))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
