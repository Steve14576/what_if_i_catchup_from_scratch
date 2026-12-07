"""Lecture 21 figures: part-number decoding, series comparison,
board type comparison, selection decision flow.
Facts cross-checked against st.com and ST community pages (2026-11).
Agg backend; refuses to overwrite existing targets."""
from __future__ import annotations
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
FIG = COURSE / "figures"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "svg.fonttype": "path", "axes.unicode_minus": False})
BLUE, RED, GREEN, GRAY, ORANGE = "#1f4e79", "#a24d31", "#2a7a44", "#777777", "#8e5831"


def save(fig, name):
    target = FIG / name
    if target.exists():
        raise FileExistsError(target)
    fig.savefig(target.with_suffix(".svg"), bbox_inches="tight")
    fig.savefig(target.with_suffix(".png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def naming():
    fig, ax = plt.subplots(figsize=(11.6, 3.6))
    ax.set_xlim(0, 24); ax.set_ylim(0, 4.6); ax.axis("off")
    parts = [("STM32", "family:\n32-bit MCU", BLUE),
             ("F", "mainstream /\nlowpower / highperf", GREEN),
             ("103", "M3 baseline\nsub-family", RED),
             ("C", "48 pins\n(LQFP48)", ORANGE),
             ("8", "flash code:\n8 = 64 KB", BLUE),
             ("T", "LQFP\npackage", GREEN),
             ("6", "-40..85 C\ntemp range", RED)]
    x = 0.3
    for code, note, color in parts:
        ax.text(x + 1.5, 2.9, code, ha="center", fontsize=17, color=color,
                weight="bold", family="DejaVu Sans Mono")
        ax.annotate("", xy=(x + 1.5, 2.3), xytext=(x + 1.5, 2.0),
                    arrowprops={"arrowstyle": "->", "color": GRAY, "lw": 1.1})
        ax.text(x + 1.5, 1.0, note, ha="center", fontsize=8.3, color=GRAY)
        x += 3.35
    ax.text(12, 3.9, "one part number, seven decisions: STM32F103C8T6 decoded (ST naming convention)",
            ha="center", fontsize=10.5, color=BLUE)
    ax.text(12, 0.2, "change any field -> different chip: C8 vs CB doubles flash; R vs C changes pin count; T6 vs H6 changes package",
            ha="center", fontsize=9, color=ORANGE)
    save(fig, "lec21_fig1_naming")


def series():
    fig, ax = plt.subplots(figsize=(10.4, 4.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.6); ax.axis("off")
    cols = [0.4, 3.6, 6.8, 10.0]
    heads = ["", "F103 (2007 era)", "F407 (M4+FPU)", "H743 (top M7)"]
    rows = [
        ("core", "Cortex-M3", "Cortex-M4 +FPU/DSP", "Cortex-M7 DCache"),
        ("max clock", "72 MHz", "168 MHz", "480 MHz"),
        ("flash / RAM", "64-1024 KB / 20-96 KB", "up to 1 MB / 192 KB", "2 MB / ~1 MB"),
        ("typical use", "learning, basic control", "DSP, motor, USB FS", "graphics, edge AI"),
    ]
    for j, h in enumerate(heads):
        if h:
            ax.text(cols[j] + 0.9, 5.1, h, fontsize=10, color=BLUE, weight="bold", ha="center")
    y = 4.35
    for name, a, b, c in rows:
        ax.text(0.4, y, name, fontsize=9.5, color=RED)
        ax.text(cols[1] + 0.9, y, a, fontsize=8.8, ha="center")
        ax.text(cols[2] + 0.9, y, b, fontsize=8.8, ha="center")
        ax.text(cols[3] + 0.9, y, c, fontsize=8.8, ha="center")
        y -= 0.72
    ax.plot([0.3, 11.7], [4.75, 4.75], color=GRAY, lw=1.0)
    ax.text(6, 0.4, "same vendor, same peripheral philosophy -- three performance generations;\n"
                    "register layouts differ per family: code does not move freely between them",
            ha="center", fontsize=9, color=GREEN)
    save(fig, "lec21_fig2_series")


def boards():
    fig, ax = plt.subplots(figsize=(10.0, 4.4))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.8); ax.axis("off")
    panels = [
        ("Nucleo (official ST)", "onboard ST-Link debug/flash\nMorpho headers + Arduino slots\nMOOC-friendly, price mid", BLUE, 0.4),
        ("Discovery (official ST)", "peripheral showcase board\nonboard debug + extras\n(accel, audio, display per model)", GREEN, 4.3),
        ("Blue Pill (3rd party)", "minimal system: MCU + regulator\n+ crystal + USB\ncheap; clone-chip risk,\nfamous USB pull-up erratum", RED, 8.2),
    ]
    for title, body, color, x in panels:
        ax.add_patch(plt.Rectangle((x, 1.6), 3.4, 3.2, fill=False, lw=1.4, ec=color))
        ax.text(x + 1.7, 4.4, title, ha="center", fontsize=10, color=color, weight="bold")
        ax.text(x + 1.7, 2.9, body, ha="center", fontsize=8.8, color=GRAY)
    ax.text(6, 0.9, "same chip can live on very different boards: what you buy decides debug access,\npin availability and errata exposure -- the board is part of the platform decision",
            ha="center", fontsize=9, color=BLUE)
    ax.text(6, 0.3, "onboard LED differs even between boards for the same chip: Nucleo-F103RB PA5 vs Blue Pill PC13",
            ha="center", fontsize=8.5, color=ORANGE)
    save(fig, "lec21_fig3_boards")


def flow():
    fig, ax = plt.subplots(figsize=(9.4, 4.8))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6.2); ax.axis("off")
    steps = [
        ("1. list task constraints", "interfaces, ADC rate, memory, power, budget", 5.4),
        ("2. pick family by core/perf", "M0+ basics / M3-M4 mainstream / M7 heavy", 4.3),
        ("3. size flash & RAM with margin", "code + stack + DMA buffers, x2 headroom", 3.2),
        ("4. count pins & peripherals", "every signal needs a reachable pin", 2.1),
        ("5. choose board & debugger", "onboard ST-Link vs external probe; check errata", 1.0),
    ]
    for i, (title, sub, y) in enumerate(steps):
        ax.add_patch(plt.Rectangle((0.8, y - 0.35), 8.6, 0.85, fill=True,
                                   fc="#f2f5f9", ec=BLUE, lw=1.3))
        ax.text(1.0, y + 0.18, title, fontsize=10, color=BLUE, weight="bold")
        ax.text(1.0, y - 0.14, sub, fontsize=8.8, color=GRAY)
        if i < 4:
            ax.annotate("", xy=(5.1, y - 0.42), xytext=(5.1, y - 0.35),
                        arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.text(10.3, 3.2, "checks are ordered:\na later failure\nsends you back\none step, not\nback to zero",
            fontsize=9, color=RED, va="center")
    save(fig, "lec21_fig4_flow")


def main():
    FIG.mkdir(exist_ok=True)
    naming(); series(); boards(); flow()
    print("[OK] four figures generated")


if __name__ == "__main__":
    main()
