"""第14讲两张解释图：Agg无头、ASCII图中文字、SVG转路径，目标<8秒。

图1：ADS1115 config寄存器0x8583与目标0xC183的位字段布局。
图2：同一16位串按有符号/无符号解释，以及加1越界的位置。
默认拒绝覆盖已存在图；字段掩码和数值由脚本独立复算后再画。
"""
from __future__ import annotations

import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "svg.fonttype": "path", "axes.unicode_minus": False})
OUT = Path(__file__).resolve().parents[1] / "figures"
COUNT = 0

# (name, high bit, low bit, colour)
FIELDS = [
    ("OS", 15, 15, "#c9d7e3"),
    ("MUX", 14, 12, "#f0c98a"),
    ("PGA", 11, 9, "#a9c8b4"),
    ("MODE", 8, 8, "#d4b6c9"),
    ("DR", 7, 5, "#b9c4e0"),
    ("CM", 4, 4, "#e2d3b0"),
    ("CP", 3, 3, "#e2d3b0"),
    ("CL", 2, 2, "#e2d3b0"),
    ("CQ", 1, 0, "#e2d3b0"),
]


def check(condition, label):
    global COUNT
    COUNT += 1
    if not condition:
        raise AssertionError(label)


def mask_of(hi, lo):
    return ((1 << (hi - lo + 1)) - 1) << lo


def audit_fields():
    covered = 0
    width = 0
    for name, hi, lo, _ in FIELDS:
        width += hi - lo + 1
        m = mask_of(hi, lo)
        check(covered & m == 0, f"field {name} overlaps another")
        covered |= m
    check(width == 16, "field widths sum to 16 bits")
    check(covered == 0xFFFF, "fields cover all 16 bits")
    # 原文数值：复位0x8583，目标0xC183。
    decode = {name: (0x8583 & mask_of(hi, lo)) >> lo for name, hi, lo, _ in FIELDS}
    check(decode["OS"] == 1 and decode["MUX"] == 0 and decode["PGA"] == 2
          and decode["MODE"] == 1 and decode["DR"] == 4 and decode["CQ"] == 3,
          "reset value decodes to datasheet defaults")
    decode2 = {name: (0xC183 & mask_of(hi, lo)) >> lo for name, hi, lo, _ in FIELDS}
    check(decode2["MUX"] == 4 and decode2["PGA"] == 0 and decode2["DR"] == 4
          and decode2["MODE"] == 1, "target value decodes to task settings")


def save(fig, name, overwrite=False):
    paths = [OUT / f"{name}.{suffix}" for suffix in ("svg", "png")]
    if any(path.exists() for path in paths) and not overwrite:
        raise FileExistsError("解释图已存在，拒绝覆盖")
    OUT.mkdir(exist_ok=True)
    fig.tight_layout()
    for path in paths:
        fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"FIGURE {name}: SVG/PNG created")


def figure_bits(overwrite=False):
    audit_fields()
    fig, ax = plt.subplots(figsize=(13, 4.6))
    ax.set(xlim=(0, 16), ylim=(0, 5.6))
    ax.axis("off")
    ax.text(0, 5.35, "ADS1115 config register: one 16-bit word, nine fields", fontsize=12, weight="bold")
    ax.text(0, 0.15, "Read a field: (word & mask) >> shift.   Write a field: word = (word & ~mask) | (value << shift).",
            fontsize=9)

    for name, hi, lo, colour in FIELDS:
        x = 15 - hi
        w = hi - lo + 1
        ax.add_patch(Rectangle((x + 0.03, 2.0), w - 0.06, 1.0, facecolor=colour,
                               edgecolor="#253e50", lw=1.0))
        ax.text(x + w / 2, 2.5, name, ha="center", va="center", fontsize=9)
        m = mask_of(hi, lo)
        if name in ("MUX", "PGA", "DR"):
            ax.text(x + w / 2, 1.72, f"0x{m:04X} >> {lo}", ha="center", va="center", fontsize=7.5)
        if name in ("OS", "MODE"):
            ax.text(x + w / 2, 1.72, f"0x{m:04X}", ha="center", va="center", fontsize=7.5)
    for bit in range(16):
        x = 15 - bit + 0.5
        ax.text(x, 3.35, str(bit), ha="center", va="bottom", fontsize=7, color="#555555")
        for value, y, colour in ((0x8583, 4.15, "#315f93"), (0xC183, 4.75, "#b4542a")):
            ax.text(x, y, str((value >> bit) & 1), ha="center", va="center",
                    fontsize=9, color=colour, family="DejaVu Sans Mono")
    ax.text(-0.1, 4.15, "reset\n0x8583", ha="right", va="center", fontsize=8, color="#315f93")
    ax.text(-0.1, 4.75, "target\n0xC183", ha="right", va="center", fontsize=8, color="#b4542a")
    ax.text(16.05, 4.75, "bit15 ... bit0", rotation=90, va="center", fontsize=7.5, color="#555555")
    changed = 0x8583 ^ 0xC183
    for bit in range(16):
        ax.text(15 - bit + 0.5, 1.15, "1" if (changed >> bit) & 1 else "0",
                ha="center", va="center", fontsize=6.5, color="#999999")
    ax.text(7.5, 0.78, f"bottom row: bits that differ (0x{changed:04X} = bit14 in MUX, bit10 in PGA)",
            ha="center", fontsize=7.5, color="#777777")
    save(fig, "lec14_fig2_config_bits", overwrite)


def figure_ring(overwrite=False):
    samples = [0, 0x4000, 0x8000, 0xC000, 0xFFFF]

    def signed(value):
        return value if value < 0x8000 else value - 0x10000

    check(signed(0) == 0 and signed(0x7FFF) == 32767, "positive half of 16-bit two's complement")
    check(signed(0x8000) == -32768 and signed(0xFFFF) == -1, "negative half of 16-bit two's complement")
    check(signed(0x7FFF) == 32767 and signed(0x7FFF) + 1 == 32768,
          "one past signed max leaves the int16_t range")
    check(signed(0x8000) == -32768, "same code 0x8000 reads as -32768")

    fig, ax = plt.subplots(figsize=(12, 3.4))
    ax.set(xlim=(-3400, 69000), ylim=(-1.05, 0.95))
    ax.axis("off")
    ax.text(-3400, 0.82, "Same 16-bit code, two readings", fontsize=13, weight="bold")
    ax.text(-3400, 0.52, "upper: unsigned value      lower: signed int16_t value",
            fontsize=8.5, color="#444444")
    ax.add_patch(Rectangle((0, -0.09), 32768, 0.18, facecolor="#dce9e0", edgecolor="none"))
    ax.add_patch(Rectangle((32768, -0.09), 32768, 0.18, facecolor="#f6e0cf", edgecolor="none"))
    ax.plot([0, 65536], [0, 0], color="#253e50", lw=1.4)
    ax.axvline(32768, color="#8a2f2f", ls="--", lw=1.0)
    for value in samples:
        ax.plot([value, value], [-0.12, 0.12], color="#253e50", lw=1.0)
        if value == 32768:
            # 标签避开边界虚线，避免数字被红线穿过。
            ax.text(value + 1300, 0.28, f"{value}", ha="left", fontsize=8.5)
            ax.text(value - 1300, -0.32, f"{signed(value):+d}", ha="right",
                    fontsize=8.5, color="#315f93")
        else:
            align = "left" if value == 0 else ("right" if value == 0xFFFF else "center")
            ax.text(value, 0.28, f"{value}", ha=align, fontsize=8.5)
            ax.text(value, -0.32, f"{signed(value):+d}" if signed(value) else "0",
                    ha=align, fontsize=8.5, color="#315f93")
    ax.text(32768, 0.62, "signed boundary", ha="center", fontsize=8, color="#8a2f2f")
    ax.text(32768, -0.78, "+1 past 0x7FFF: unsigned gives 32768, signed overflow is undefined",
            ha="center", fontsize=8.5, color="#8a2f2f")
    ax.text(-3400, -0.78, "The bit pattern is fixed;\nthe meaning comes from the type", fontsize=8.5)
    save(fig, "lec14_fig1_signed_ring", overwrite)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", type=int, choices=[1, 2], help="只补画指定图")
    parser.add_argument("--redraw", action="store_true", help="允许覆盖工作图，仅制作期使用")
    args = parser.parse_args()
    start = time.perf_counter()
    if args.only in (None, 1):
        figure_bits(args.redraw)
    if args.only in (None, 2):
        figure_ring(args.redraw)
    print(f"[OK] drawing_checks={COUNT}; seconds={time.perf_counter()-start:.3f}")


if __name__ == "__main__":
    main()
