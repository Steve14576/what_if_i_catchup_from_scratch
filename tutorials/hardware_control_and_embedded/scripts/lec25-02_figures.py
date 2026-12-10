"""Lecture 25 figures: interrupt response timeline, priority and nesting,
pending/enable/clear state machine, ISR-main shared data.
Facts from ARM Cortex-M architecture reference (2026-12). Agg; refuses overwrite."""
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


def timeline():
    fig, ax = plt.subplots(figsize=(10.4, 4.0))
    ax.set_xlim(0, 24); ax.set_ylim(0, 5); ax.axis("off")
    # main loop bar
    ax.add_patch(plt.Rectangle((0.5, 2.8), 22, 1.0, fill=True, fc="#e8eef5", ec=BLUE, lw=1.4))
    ax.text(11.5, 3.3, "main loop: executing your code", ha="center", fontsize=10, color=BLUE)
    # interrupt event
    ax.annotate("", xy=(8.0, 2.8), xytext=(8.0, 2.0),
                arrowprops={"arrowstyle": "->", "color": RED, "lw": 2})
    ax.text(8.0, 1.6, "event arrives\n(hardware sets pending)", ha="center", fontsize=9, color=RED)
    # ISR bar
    ax.add_patch(plt.Rectangle((8.5, 0.6), 6.0, 1.0, fill=True, fc="#f5e8e2", ec=RED, lw=1.4))
    ax.text(11.5, 1.1, "ISR: your handler runs", ha="center", fontsize=10, color=RED)
    # return arrow
    ax.annotate("", xy=(15.0, 2.8), xytext=(15.0, 1.6),
                arrowprops={"arrowstyle": "->", "color": GREEN, "lw": 1.5})
    ax.text(15.5, 2.1, "return: main resumes\nwhere it left off", fontsize=9, color=GREEN)
    # latency annotation
    ax.annotate("", xy=(8.5, 3.9), xytext=(8.0, 3.9),
                arrowprops={"arrowstyle": "<->", "color": ORANGE, "lw": 1.2})
    ax.text(9.5, 4.2, "response latency\n(measured: ~1ms on host)", fontsize=8.5, color=ORANGE)
    ax.text(12, 0.15, "the CPU saves context, jumps to the vector table entry, runs your ISR,\n"
                     "then restores context and continues -- all automatic, in hardware",
            ha="center", fontsize=9, color=GRAY)
    save(fig, "lec25_fig1_timeline")


def priority():
    fig, ax = plt.subplots(figsize=(9.8, 4.4))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.6); ax.axis("off")
    ax.text(6, 5.2, "higher priority preempts lower", ha="center", fontsize=11,
            color=BLUE, weight="bold")
    # three ISR bars at different y levels
    bars = [("ISR-A (prio 1, lowest)", 0.8, 1.0, 8.0, GRAY),
            ("ISR-B (prio 2)", 2.2, 3.0, 5.5, ORANGE),
            ("ISR-C (prio 3, highest)", 3.8, 4.2, 5.0, RED)]
    for name, y, x0, x1, color in bars:
        ax.add_patch(plt.Rectangle((x0, y), x1 - x0, 0.7, fill=True,
                                   fc="#f2f5f9", ec=color, lw=1.4))
        ax.text((x0 + x1) / 2, y + 0.35, name, ha="center", fontsize=9.5, color=color)
    ax.annotate("", xy=(3.0, 2.2), xytext=(3.0, 1.5),
                arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 1.3})
    ax.text(3.2, 1.8, "B preempts A", fontsize=8.5, color=ORANGE)
    ax.annotate("", xy=(4.2, 3.8), xytext=(4.2, 2.9),
                arrowprops={"arrowstyle": "->", "color": RED, "lw": 1.3})
    ax.text(4.4, 3.3, "C preempts B", fontsize=8.5, color=RED)
    ax.text(6, 0.15, "same priority: first-come-first-served, no preemption between them;\n"
                     "lower priority waits until higher finishes", ha="center", fontsize=9, color=GRAY)
    save(fig, "lec25_fig2_priority")


def pending():
    fig, ax = plt.subplots(figsize=(9.6, 4.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.4); ax.axis("off")
    ax.text(6, 5.0, "one event source: three control bits", ha="center",
            fontsize=11, color=BLUE, weight="bold")
    box(ax, 0.8, 3.4, 3.0, 1.0, "event occurs", "hardware sets\nPENDING=1", RED)
    box(ax, 4.6, 3.4, 3.0, 1.0, "PENDING", "waiting for CPU;\ncleared by hardware\nwhen ISR starts", ORANGE)
    box(ax, 8.4, 3.4, 3.0, 1.0, "ENABLED?", "if 0: event ignored\nif 1: CPU responds", GREEN)
    ax.annotate("", xy=(4.6, 3.9), xytext=(3.8, 3.9),
                arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.annotate("", xy=(8.4, 3.9), xytext=(7.6, 3.9),
                arrowprops={"arrowstyle": "->", "color": GRAY})
    box(ax, 4.6, 1.2, 3.0, 1.0, "ISR runs", "your code;\nclears PENDING\non exit", BLUE)
    ax.annotate("", xy=(6.1, 2.2), xytext=(6.1, 3.4),
                arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.text(6, 0.4, "if a new event arrives while PENDING=1: it is merged (no queue);\n"
                    "if it arrives while ENABLED=0: it is lost", ha="center", fontsize=9, color=RED)
    save(fig, "lec25_fig3_pending")


def shared():
    fig, ax = plt.subplots(figsize=(9.4, 4.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.4); ax.axis("off")
    ax.text(6, 5.0, "ISR and main loop share data", ha="center", fontsize=11,
            color=BLUE, weight="bold")
    box(ax, 0.8, 3.4, 4.2, 1.0, "main loop", "reads flag, processes data", BLUE)
    box(ax, 6.8, 3.4, 4.2, 1.0, "ISR", "writes flag, fills buffer", RED)
    box(ax, 3.8, 1.4, 4.2, 1.0, "shared variables", "volatile + atomic or\nsingle-writer pattern", GREEN)
    ax.annotate("", xy=(4.5, 2.4), xytext=(3.5, 3.4),
                arrowprops={"arrowstyle": "<->", "color": GRAY})
    ax.annotate("", xy=(7.5, 2.4), xytext=(6.5, 3.4),
                arrowprops={"arrowstyle": "<->", "color": GRAY})
    ax.text(6, 0.4, "rules from lecture 17 apply here: volatile for flags,\n"
                    "no blocking calls in ISR, keep it short", ha="center", fontsize=9, color=ORANGE)
    save(fig, "lec25_fig4_shared")


def main():
    FIG.mkdir(exist_ok=True)
    timeline(); priority(); pending(); shared()
    print("[OK] four figures generated")


if __name__ == "__main__":
    main()
