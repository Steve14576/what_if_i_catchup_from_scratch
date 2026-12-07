"""Lecture 22 figures: F103 clock tree, BOOT modes, reset sources,
low-power states. Facts from ST reference manual (2026-11 web-checked).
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


def box(ax, x, y, w, h, title, sub="", color=BLUE, fs=9.5):
    ax.add_patch(plt.Rectangle((x, y), w, h, fill=True, fc="#f2f5f9", ec=color, lw=1.4))
    if sub:
        ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center",
                fontsize=fs, color=color, weight="bold")
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=8, color=GRAY)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=fs, color=color, weight="bold")


def arr(ax, x1, y1, x2, y2, label=""):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops={"arrowstyle": "->", "color": GRAY, "lw": 1.3})
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.15, label, ha="center",
                fontsize=8.5, color=BLUE)


def tree():
    fig, ax = plt.subplots(figsize=(12.4, 5.2))
    ax.set_xlim(0, 26); ax.set_ylim(0, 6.4); ax.axis("off")
    box(ax, 0.3, 4.6, 4.4, 1.1, "HSI 8 MHz RC", "internal, ~1% accuracy", GREEN)
    box(ax, 0.3, 2.6, 4.4, 1.1, "HSE 8 MHz crystal", "board crystal, precise", BLUE)
    box(ax, 6.6, 3.6, 3.6, 1.1, "PLL", "multiply x2..x16", ORANGE)
    box(ax, 12.0, 3.6, 3.4, 1.1, "SYSCLK", "max 72 MHz", RED)
    box(ax, 17.2, 4.6, 5.4, 1.1, "AHB / CPU", "div /1../512", BLUE)
    box(ax, 17.2, 2.6, 5.4, 1.1, "APB1  max 36 MHz", "TIM2-4, USART2-3, I2C", GREEN)
    box(ax, 17.2, 0.6, 5.4, 1.1, "APB2  max 72 MHz", "TIM1, GPIO, ADC, USART1", GREEN)
    arr(ax, 4.7, 4.35, 6.6, 4.3, "or /2")
    arr(ax, 4.7, 3.0, 6.6, 3.9, "direct")
    arr(ax, 10.2, 4.15, 12.0, 4.15, "x9 -> 72")
    arr(ax, 15.4, 4.15, 17.2, 5.0, "/1 = 72")
    arr(ax, 15.4, 3.9, 17.2, 3.15, "/2 -> 36")
    arr(ax, 17.2, 3.15, 17.2, 1.15)
    ax.text(13, 6.1, "F103 clock tree: source -> PLL -> SYSCLK -> three bus branches",
            ha="center", fontsize=10.5, color=BLUE)
    ax.text(13, 0.05, "APB divider not /1 -> timers on that bus run at x2 the bus clock "
                      "(TIM2: 36x2=72) -- verified in clock_calc.c",
            ha="center", fontsize=9, color=RED)
    save(fig, "lec22_fig1_tree")


def boot():
    fig, ax = plt.subplots(figsize=(9.6, 3.8))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5); ax.axis("off")
    heads = [("BOOT0", "BOOT1", "boot from", "typical use")]
    rows = [
        ("0", "x", "Flash 0x0800_0000", "normal run"),
        ("1", "0", "system bootloader", "UART firmware download"),
        ("1", "1", "SRAM 0x2000_0000", "RAM debug (rare)"),
    ]
    xcols = [0.6, 2.4, 4.2, 8.0]
    y = 4.2
    for j, h in enumerate(heads[0]):
        ax.text(xcols[j], y, h, fontsize=10, color=BLUE, weight="bold",
                family="DejaVu Sans Mono" if j < 2 else "DejaVu Sans")
    y -= 0.65
    for r in rows:
        for j, cell in enumerate(r):
            ax.text(xcols[j], y, cell, fontsize=9.5,
                    color=RED if j < 2 else GRAY,
                    family="DejaVu Sans Mono" if j < 2 else "DejaVu Sans")
        y -= 0.62
    ax.text(6, 0.7, "levels are sampled in the few clocks right after reset;\n"
                    "changing BOOT pins later does not move the running code",
            ha="center", fontsize=9, color=GREEN)
    ax.text(6, 0.15, "Boot0=0 selects Flash: vector table aliased from 0x08000000 (ST reference manual)",
            ha="center", fontsize=8.5, color=GRAY)
    save(fig, "lec22_fig2_boot")


def resets():
    fig, ax = plt.subplots(figsize=(9.8, 4.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.4); ax.axis("off")
    srcs = [
        ("power-on reset (POR)", "VDD rising below threshold", 4.3),
        ("NRST pin low", "external push / probe", 3.3),
        ("watchdog (IWDG/WWDG)", "software failed to feed", 2.3),
        ("software reset", "write system control bit", 1.3),
    ]
    for name, note, y in srcs:
        box(ax, 0.8, y - 0.35, 5.6, 0.85, name, note, RED)
        ax.annotate("", xy=(7.3, y), xytext=(6.5, y),
                    arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.add_patch(plt.Rectangle((7.4, 1.3), 4.2, 3.4, fill=True, fc="#f2f5f9",
                               ec=ORANGE, lw=1.4))
    ax.text(9.5, 4.25, "chip reset", fontsize=10, color=ORANGE, weight="bold", ha="center")
    for i, line in enumerate(["registers -> reset values", "CPU -> vector table",
                              "BOOT pins sampled", "RCC -> HSI default"]):
        ax.text(9.5, 3.55 - i * 0.6, line, fontsize=9, color=GRAY, ha="center")
    ax.text(6, 0.35, "all sources converge to the same state: RCC returns to HSI, so the\n"
                     "72 MHz setup code must run again at every boot",
            ha="center", fontsize=9, color=BLUE)
    save(fig, "lec22_fig3_resets")


def power():
    fig, ax = plt.subplots(figsize=(9.6, 4.4))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.6); ax.axis("off")
    states = [
        ("Run", "CPU + clocks on", "~tens of mA; any moment", 4.9, RED),
        ("Sleep", "CPU clock off, peripherals live", "less; any interrupt wakes", 3.9, ORANGE),
        ("Stop", "all clocks off, RAM/regs kept", "uA; EXTI wake, wake = HSI", 2.9, BLUE),
        ("Standby", "powered down, RAM lost", "lowest; wake = cold reset", 1.9, GRAY),
    ]
    for name, sub, note, y, color in states:
        box(ax, 0.7, y - 0.42, 4.6, 0.95, name, sub, color)
        ax.text(5.7, y, note, fontsize=9.5, color=GRAY, va="center")
    ax.text(6, 0.35, "deeper = lower power = slower wake + more state lost; entry via WFI,\n"
                     "wake sources differ per state; concepts from ST reference manual,\n"
                     "no board current measured this lecture",
            ha="center", fontsize=9, color=BLUE)
    save(fig, "lec22_fig4_power")


def main():
    FIG.mkdir(exist_ok=True)
    tree(); boot(); resets(); power()
    print("[OK] four figures generated")


if __name__ == "__main__":
    main()
