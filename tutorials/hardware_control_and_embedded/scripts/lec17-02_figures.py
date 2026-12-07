"""Lecture 17 figures: storage durations, lost-update interleaving,
critical-section serialization, static-buffer reentry overwrite.
Agg backend; SVG text as paths; refuses to overwrite existing targets."""
from __future__ import annotations
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
FIG = COURSE / "figures"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "svg.fonttype": "path", "axes.unicode_minus": False})
BLUE, RED, GREEN, GRAY = "#1f4e79", "#a24d31", "#2a7a44", "#777777"


def save(fig, name):
    target = FIG / name
    if target.exists():
        raise FileExistsError(target)
    fig.savefig(target.with_suffix(".svg"), bbox_inches="tight")
    fig.savefig(target.with_suffix(".png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def storage():
    fig, ax = plt.subplots(figsize=(9.2, 3.4))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5); ax.axis("off")
    zones = [("Static duration\n(data segment)", 0.4,
              "global counter\nstatic saved\nstring literals"),
             ("Automatic duration\n(stack)", 4.4,
              "local variables\nparameter copies\nfresh on every call"),
             ("Allocated (heap)", 8.4,
              "blocks from malloc\nvalid until free\nwho frees is a contract")]
    for title, x, body in zones:
        ax.add_patch(plt.Rectangle((x, 1.0), 3.4, 2.2, fill=False, lw=1.4, ec=BLUE))
        ax.text(x + 1.7, 2.85, title, ha="center", va="center", fontsize=10.5,
                weight="bold", color=BLUE)
        ax.text(x + 1.7, 2.1, body, ha="center", va="center", fontsize=9.5)
    ax.text(6, 0.35, "lifetime: whole program run  |  one function call  |  malloc ... free",
            ha="center", fontsize=10, color=RED)
    save(fig, "lec17_fig1_storage")


def interleaving():
    fig, ax = plt.subplots(figsize=(8.6, 3.8))
    ax.set_xlim(0, 12); ax.set_ylim(-0.6, 4.6); ax.axis("off")
    steps = [
        ("A", "read counter=17", 0.6, BLUE),
        ("A", "(descheduled)", 2.9, GRAY),
        ("B", "read counter=17", 4.6, RED),
        ("B", "write counter=18", 6.4, RED),
        ("A", "write counter=18", 8.4, BLUE),
        ("=", "two additions, one effect: 18 != 19", 10.0, GREEN),
    ]
    y = 4.0
    for label, text, x, color in steps:
        ax.text(x, y, f"{label}: {text}", fontsize=10.5, color=color,
                family="DejaVu Sans Mono")
        y -= 0.72
    ax.annotate("counter += 1 is read-modify-write: three steps, interruptible in between",
                xy=(6, -0.4), ha="center", fontsize=10, color=RED)
    save(fig, "lec17_fig2_race")


def critical():
    fig, ax = plt.subplots(figsize=(9.0, 3.6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5); ax.axis("off")
    ax.text(3, 4.4, "unprotected: arbitrary interleaving", fontsize=11,
            color=RED, ha="center", weight="bold")
    for i, (start, color) in enumerate([(0.4, BLUE), (1.8, RED)]):
        ax.add_patch(plt.Rectangle((start, 1.2 + 0.5 * (1 - i)), 2.9, 1.6,
                                   fill=False, lw=1.3, ec=color))
        ax.text(start + 0.25, 1.2 + 0.5 * (1 - i) + 1.25,
                f"thread {'AB'[i]}\nreads/writes any time",
                ha="left", fontsize=9.5, color=color)
    ax.annotate("", xy=(5.6, 2.3), xytext=(4.9, 2.3), arrowprops=dict(arrowstyle="->", color=GRAY))
    ax.text(9, 4.4, "locked: one at a time", fontsize=11, color=GREEN,
            ha="center", weight="bold")
    ax.add_patch(plt.Rectangle((6.6, 2.0), 2.2, 1.4, fill=True, fc="#dff0e0", ec=GREEN, lw=1.3))
    ax.text(7.7, 2.7, "A holds lock", ha="center", fontsize=10, color=GREEN)
    ax.add_patch(plt.Rectangle((9.2, 0.7), 2.2, 1.4, fill=True, fc="#dff0e0", ec=GREEN, lw=1.3))
    ax.text(10.3, 1.4, "B enters after", ha="center", fontsize=10, color=GREEN)
    ax.text(6, 0.12, "atomic op: single indivisible step; mutex: whole section exclusive.\n"
                     "Both guarantee nobody sees the middle state.", ha="center",
            fontsize=9.5, color=BLUE)
    save(fig, "lec17_fig3_sync")


def reentry():
    fig, ax = plt.subplots(figsize=(9.0, 3.4))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5); ax.axis("off")
    ax.add_patch(plt.Rectangle((0.4, 1.2), 10.8, 3.0, fill=False, lw=1.3, ec=BLUE))
    ax.text(5.8, 3.75, 'same function format(), internal static char buf[16]',
            ha="center", fontsize=10.5, color=BLUE)
    ax.text(2.2, 2.6, 'first call\nwrites "CH2=3.000"', ha="center", fontsize=10, color=BLUE)
    ax.annotate("", xy=(4.6, 2.6), xytext=(3.6, 2.6), arrowprops=dict(arrowstyle="->", color=BLUE))
    ax.text(7.6, 2.6, 'second call (e.g. from ISR)\nsame buf now "CH0=1.500"',
            ha="center", fontsize=10, color=RED)
    ax.text(5.8, 1.6, "the first call's return value still points at buf -- which has new content",
            ha="center", fontsize=10, color=RED)
    ax.text(5.8, 0.5, "one static local object exists: reentrant or concurrent calls stomp each other",
            ha="center", fontsize=10, color=GRAY)
    save(fig, "lec17_fig4_reentry")


def main():
    FIG.mkdir(exist_ok=True)
    storage(); interleaving(); critical(); reentry()
    print("[OK] four figures generated")


if __name__ == "__main__":
    main()
