"""Lecture 23 figures: software layer stack, one HAL call's journey,
init order dependency, callback execution context.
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


def stack():
    fig, ax = plt.subplots(figsize=(9.8, 4.6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6); ax.axis("off")
    layers = [
        ("your application", "business logic; knows the task", 4.6, BLUE),
        ("HAL", "fat wrappers; same calls across families;\nhides register details", 3.5, GREEN),
        ("LL", "thin wrappers; ~1 register write each;\nfamily-specific", 2.4, ORANGE),
        ("CMSIS + registers", "register definitions, core support;\nthe hardware itself", 1.3, RED),
    ]
    for name, sub, y, color in layers:
        box(ax, 1.2, y, 6.4, 0.95, name, sub, color)
    ax.text(8.9, 5.45, "shipped by ST: HAL, LL, CMSIS", fontsize=9, color=GRAY)
    ax.annotate("", xy=(2.0, 1.3), xytext=(2.0, 5.5),
                arrowprops={"arrowstyle": "->", "color": GRAY, "lw": 1.4})
    ax.text(0.35, 3.3, "calls go down", rotation=90, fontsize=9, color=GRAY, va="center")
    ax.text(8.0, 3.3, "same three styles can do the same thing;\nthey differ in portability, size, speed",
            fontsize=9, color=BLUE, va="center")
    ax.text(6, 0.4, "verified in layers_demo.c: all three produce identical register sequences",
            ha="center", fontsize=9, color=GREEN)
    save(fig, "lec23_fig1_stack")


def journey():
    fig, ax = plt.subplots(figsize=(9.6, 4.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.4); ax.axis("off")
    steps = [
        ("you write", "HAL_GPIO_WritePin(GPIOA, PIN_5, 1);", 4.3, BLUE),
        ("HAL internals", "checks pin number, picks BSRR write,\nadds port offset", 3.1, ORANGE),
        ("LL/register level", "BSRR = bit5  (one register write)", 1.9, GREEN),
        ("hardware", "pin 5 voltage changes", 0.8, RED),
    ]
    for who, text, y, color in steps:
        ax.text(0.7, y, who, fontsize=10, color=color, weight="bold", va="center")
        ax.text(3.4, y, text, fontsize=9.5, va="center")
    ax.annotate("", xy=(3.2, 4.3), xytext=(2.6, 4.3), arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.annotate("", xy=(3.2, 3.1), xytext=(2.6, 3.1), arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.annotate("", xy=(3.2, 1.9), xytext=(2.6, 1.9), arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.text(8.4, 2.7, "one line of your code\ntraveled three layers;\neach layer added a little\nwork and a little safety",
            fontsize=9.5, color=BLUE, va="center")
    ax.text(6, 0.15, "traced in layers_demo.c (host simulation): register sequence is identical across layers",
            ha="center", fontsize=8.5, color=GRAY)
    save(fig, "lec23_fig2_journey")


def order():
    fig, ax = plt.subplots(figsize=(9.4, 4.0))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.2); ax.axis("off")
    ax.text(3.0, 4.7, "wrong order", fontsize=11, color=RED, ha="center", weight="bold")
    ax.text(9.0, 4.7, "right order", fontsize=11, color=GREEN, ha="center", weight="bold")
    left = ["write config 0x1234", "then enable clock"]
    right = ["enable clock", "then write config 0x1234"]
    res_l = ["write IGNORED (clock gated)", "config lost -- stays 0x0"]
    res_r = ["write accepted", "config = 0x1234 kept"]
    for i in range(2):
        y0 = 3.4 - i * 1.35
        box(ax, 0.6, y0, 4.4, 0.75, left[i], "", RED, fs=9.5)
        box(ax, 6.8, y0, 4.4, 0.75, right[i], "", GREEN, fs=9.5)
        ax.text(0.6, y0 - 0.32, res_l[i], fontsize=9, color=RED)
        ax.text(6.8, y0 - 0.32, res_r[i], fontsize=9, color=GREEN)
    ax.text(6, 0.5, "the enable gate must open before anything behind it can be configured --\n"
                    "init code has real order dependencies (measured in init_order.c)",
            ha="center", fontsize=9.5, color=BLUE)
    save(fig, "lec23_fig3_order")


def callback():
    fig, ax = plt.subplots(figsize=(9.4, 4.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.4); ax.axis("off")
    box(ax, 0.8, 3.8, 4.6, 0.9, "interrupt fires (UART byte)", "", RED)
    box(ax, 0.8, 2.3, 4.6, 0.9, "HAL_UART_IRQHandler", "library code: figures out cause,\nclears flags, copies data", ORANGE)
    box(ax, 0.8, 0.8, 4.6, 0.9, "HAL_UART_RxCpltCallback", "your code: called by the library", GREEN)
    ax.annotate("", xy=(3.1, 3.2), xytext=(3.1, 3.8), arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.annotate("", xy=(3.1, 1.7), xytext=(3.1, 2.3), arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.text(7.0, 2.6, "your callback runs inside the ISR context:\nkeep it short, no blocking,\n"
                      "shared data needs the lecture-17 rules", fontsize=9.5, color=BLUE, va="center")
    ax.text(6, 0.15, "the library calls YOU -- control flows through code you did not write",
            ha="center", fontsize=9.5, color=RED)
    save(fig, "lec23_fig4_callback")


def main():
    FIG.mkdir(exist_ok=True)
    stack(); journey(); order(); callback()
    print("[OK] four figures generated")


if __name__ == "__main__":
    main()
