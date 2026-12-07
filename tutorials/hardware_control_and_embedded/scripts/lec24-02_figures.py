"""Lecture 24 figures: pin config fields, push-pull vs open-drain,
pull-up button circuit, bounce and debouncing timeline.
Facts from RM0008 (2026-11 web-checked). Agg; refuses to overwrite."""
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


def fields():
    fig, ax = plt.subplots(figsize=(10.4, 3.6))
    ax.set_xlim(0, 24); ax.set_ylim(0, 4.6); ax.axis("off")
    # one 32-bit register = 8 nibbles, one per pin
    for i in range(8):
        color = RED if i == 5 else BLUE
        ax.add_patch(plt.Rectangle((1.0 + i * 2.6, 2.6), 2.4, 1.1, fill=True,
                                   fc="#f2e5e0" if i == 5 else "#e8eef5", ec=color, lw=1.4))
        ax.text(2.2 + i * 2.6, 3.35, f"pin {i}", ha="center", fontsize=9.5,
                color=color, weight="bold")
        ax.text(2.2 + i * 2.6, 2.9, "CNF | MODE", ha="center", fontsize=8.5, color=GRAY)
    ax.annotate("", xy=(6.6, 2.2), xytext=(6.6, 2.6),
                arrowprops={"arrowstyle": "->", "color": GRAY})
    box(ax, 3.4, 0.6, 5.4, 1.2, "MODE[1:0]", "00 in; 01/10/11 out speed", BLUE, fs=9.5)
    box(ax, 10.4, 0.6, 5.4, 1.2, "CNF[1:0]", "in: anlg/flt/pull; out: pp/od", GREEN, fs=9.5)
    ax.text(12, 4.25, "CRL covers pins 0-7, CRH covers pins 8-15: one nibble per pin",
            ha="center", fontsize=10.5, color=BLUE)
    ax.text(12, 0.15, "encoding verified in crl_encode.c: PA5 output-pushpull-2MHz = nibble 0x2",
            ha="center", fontsize=9, color=RED)
    save(fig, "lec24_fig1_fields")


def output_types():
    fig, ax = plt.subplots(figsize=(9.8, 4.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.4); ax.axis("off")
    # push-pull
    box(ax, 0.8, 3.6, 4.6, 1.3, "push-pull", "top transistor drives high,\nbottom drives low", BLUE)
    ax.text(3.1, 3.15, "strong both ways; pin can source AND sink current", fontsize=8.5, color=GRAY, ha="center")
    # open-drain
    box(ax, 6.6, 3.6, 4.6, 1.3, "open-drain", "only bottom transistor:\npull low or float", RED)
    ax.text(8.9, 3.15, "needs external pull-up to go high;\nmany outputs can share one line (wired-AND)", fontsize=8.5, color=GRAY, ha="center")
    ax.annotate("", xy=(6.4, 4.25), xytext=(5.6, 4.25), arrowprops={"arrowstyle": "<->", "color": GRAY})
    ax.text(6, 1.9, "when to use open-drain: shared buses (I2C), level shifting, safe-OR of flags;\n"
                    "when push-pull: single LED, fast edges, no bus sharing",
            ha="center", fontsize=9.5, color=BLUE)
    ax.text(6, 0.7, "input side CNF chooses: analog (ADC) / floating (external driver) /\n"
                    "pull-up+pull-down (button with nothing else connected)",
            ha="center", fontsize=9.5, color=GREEN)
    ax.text(6, 0.15, "F103 GPIO structure; no real pin exercised this lecture", ha="center",
            fontsize=8.5, color=GRAY)
    save(fig, "lec24_fig2_types")


def button():
    fig, ax = plt.subplots(figsize=(9.0, 4.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.6); ax.axis("off")
    # circuit sketch: 3.3V -> internal pull-up -> pin; switch to GND
    ax.text(6, 5.2, "button on a pull-up input", ha="center", fontsize=11, color=BLUE, weight="bold")
    box(ax, 4.4, 3.9, 3.2, 0.7, "3.3 V", "", RED)
    ax.annotate("", xy=(6.0, 3.3), xytext=(6.0, 3.9),
                arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.text(6.25, 3.6, "internal pull-up ~30-50k (inside chip)", fontsize=8.5, color=GRAY)
    box(ax, 4.4, 2.5, 3.2, 0.8, "pin = input", "reads 1 when open, 0 when pressed", BLUE)
    ax.annotate("", xy=(6.0, 1.7), xytext=(6.0, 2.5),
                arrowprops={"arrowstyle": "->", "color": GRAY})
    box(ax, 4.4, 0.9, 3.2, 0.8, "switch", "press closes to GND", GREEN)
    ax.text(6, 0.3, "idle = 1 (pulled high), pressed = 0 (pulled to ground); active-low is the norm",
            ha="center", fontsize=9.5, color=ORANGE)
    save(fig, "lec24_fig3_button")


def bounce():
    fig, ax = plt.subplots(figsize=(10.6, 4.4))
    ax.set_xlim(0, 38); ax.set_ylim(-0.8, 2.6); ax.axis("off")
    raw = [1]*10 + [0,1,0,0,1,0,0,0,1,0] + [0]*14
    for i, v in enumerate(raw):
        color = GREEN if v else RED
        ax.plot([i, i+1], [v, v], color=color, lw=2.2)
        if i < len(raw) - 1 and raw[i+1] != v:
            ax.plot([i+1, i+1], [v, raw[i+1]], color=GRAY, lw=1.0)
    ax.axvspan(10, 20, color="#f5e8e2", alpha=0.6)
    ax.text(15, 2.3, "bounce window ~10ms", ha="center", fontsize=9, color=RED)
    ax.text(5, 2.3, "idle", ha="center", fontsize=9, color=GRAY)
    ax.text(27, 2.3, "pressed (stable low)", ha="center", fontsize=9, color=GRAY)
    ax.text(19, -0.6, "raw: 7 level transitions counted -- every bounce looks like a press  |  "
            "both debounce methods: exactly 1 event (measured in debounce.c)",
            ha="center", fontsize=9, color=BLUE)
    ax.set_ylabel("level", fontsize=9)
    ax.text(19, 1.75, "1 = released (pull-up)     0 = pressed", ha="center", fontsize=9, color=GRAY)
    save(fig, "lec24_fig4_bounce")


def main():
    FIG.mkdir(exist_ok=True)
    fields(); output_types(); button(); bounce()
    print("[OK] four figures generated")


if __name__ == "__main__":
    main()
