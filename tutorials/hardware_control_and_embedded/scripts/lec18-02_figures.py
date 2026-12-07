"""Lecture 18 figures: four-stage pipeline, sections vs memory,
MCU boot flow vs host _start, firmware format comparison.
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
BLUE, RED, GREEN, GRAY = "#1f4e79", "#a24d31", "#2a7a44", "#777777"


def save(fig, name):
    target = FIG / name
    if target.exists():
        raise FileExistsError(target)
    fig.savefig(target.with_suffix(".svg"), bbox_inches="tight")
    fig.savefig(target.with_suffix(".png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def box(ax, x, y, text, color=BLUE, w=2.2, h=1.0):
    ax.add_patch(plt.Rectangle((x, y), w, h, fill=True, fc="#eef3f8",
                               ec=color, lw=1.3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9.5)


def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops={"arrowstyle": "->", "color": GRAY, "lw": 1.3})


def pipeline():
    fig, ax = plt.subplots(figsize=(14.0, 3.2))
    ax.set_xlim(0, 33.5); ax.set_ylim(0, 4); ax.axis("off")
    stages = [
        ("main.c", "preprocessor\ngcc -E", "main.i"),
        ("main.i", "compiler\ngcc -S", "main.s"),
        ("main.s", "assembler\ngcc -c", "main.o"),
        ("main.o + libc", "linker\n(no -c)", "final ELF\na.out"),
    ]
    x = 0.3
    for i, (inp, tool, out) in enumerate(stages):
        box(ax, x, 1.4, inp, BLUE, w=3.0, h=1.3)
        arrow(ax, x + 3.0, 2.05, x + 3.6, 2.05)
        box(ax, x + 3.6, 1.4, tool, GREEN, w=3.0, h=1.3)
        if i < 3:
            arrow(ax, x + 6.6, 2.05, x + 7.2, 2.05)
        else:
            arrow(ax, x + 6.6, 2.05, x + 7.2, 2.05)
            box(ax, x + 7.2, 1.4, out, RED, w=3.0, h=1.3)
            break
        x += 7.2
    # labels for intermediates under arrows
    notes = [("expanded\nsource", 3.6), ("assembly\ntext", 10.8), ("relocatable\nELF", 18.0)]
    for text, x0 in notes:
        ax.text(x0 + 0.3, 0.85, text, ha="center", fontsize=8.5, color=GRAY)
    ax.text(0.3, 3.5, "one command  gcc main.c  runs all four; each stage can also be run and inspected separately",
            fontsize=9.5, color=GRAY)
    save(fig, "lec18_fig1_pipeline")


def sections():
    fig, ax = plt.subplots(figsize=(9.6, 4.6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6); ax.axis("off")
    ax.add_patch(plt.Rectangle((0.6, 0.8), 4.8, 4.6, fill=False, lw=1.4, ec=BLUE))
    ax.text(3.0, 5.05, "FLASH (nonvolatile)", ha="center", fontsize=10.5,
            color=BLUE, weight="bold")
    ax.text(3.0, 4.6, "holds the image bytes", ha="center", fontsize=8.5, color=GRAY)
    for name, note, y in [(".text", "code", 3.35), (".rodata", "const, string literals", 2.15),
                          (".data init values", "copied to RAM at boot", 0.95)]:
        ax.add_patch(plt.Rectangle((0.95, y), 4.1, 0.9, fill=True, fc="#e2eaf2", ec=BLUE))
        ax.text(3.0, y + 0.58, name, fontsize=9.5, va="center", ha="center")
        ax.text(3.0, y + 0.24, note, fontsize=8, color=GRAY, va="center", ha="center")
    ax.add_patch(plt.Rectangle((6.6, 0.8), 4.8, 4.6, fill=False, lw=1.4, ec=GREEN))
    ax.text(9.0, 5.05, "RAM (volatile)", ha="center", fontsize=10.5,
            color=GREEN, weight="bold")
    ax.text(9.0, 4.6, "built at boot", ha="center", fontsize=8.5, color=GRAY)
    for name, note, y in [(".data working copy", "initialized from FLASH", 3.35),
                          (".bss", "zero-filled, no image bytes", 2.15),
                          ("heap up / stack down", "malloc arena / call frames", 0.95)]:
        ax.add_patch(plt.Rectangle((6.95, y), 4.1, 0.9, fill=True, fc="#e2f0e6", ec=GREEN))
        ax.text(9.0, y + 0.58, name, fontsize=9.5, va="center", ha="center")
        ax.text(9.0, y + 0.24, note, fontsize=8, color=GRAY, va="center", ha="center")
    ax.text(6, 0.25, "nm symbol types: T=text  D=data  B=bss  R=rodata",
            ha="center", fontsize=9.5, color=RED)
    save(fig, "lec18_fig2_sections")


def boot():
    fig, ax = plt.subplots(figsize=(9.4, 4.4))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6); ax.axis("off")
    ax.text(3, 5.6, "MCU (concepts, not run this lecture)", fontsize=11, color=RED,
            ha="center", weight="bold")
    chain = [("reset", 4.6), ("vector table\nentry address", 3.6),
             ("startup code (crt0)\nset stack, copy .data,\nzero .bss", 2.4),
             ("main()", 1.2)]
    for text, y in chain:
        box(ax, 0.8, y, text, RED, w=4.2, h=0.85 if y != 2.4 else 1.05)
    arrow(ax, 2.9, 4.6, 2.9, 4.45)
    arrow(ax, 2.9, 3.6, 2.9, 3.45)
    arrow(ax, 2.9, 2.4, 2.9, 2.05)
    ax.text(3.0, 0.55, "startup code is real code in your image; deleting it removes\n"
                       ".data copy and .bss zeroing -- globals arrive broken",
            fontsize=8.5, color=GRAY)
    ax.annotate("", xy=(6.6, 2.9), xytext=(5.4, 2.9), arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.text(9.2, 5.6, "host Linux (measured)", fontsize=11, color=BLUE, ha="center", weight="bold")
    chain = [("process start", 4.6), ("ELF entry _start\n(glibc crt1)", 3.6),
             ("runtime init, then\ncalls main()", 2.4),
             ("main()", 1.2)]
    for text, y in chain:
        box(ax, 7.0, y, text, BLUE, w=4.2, h=0.85 if y != 2.4 else 1.05)
    arrow(ax, 9.1, 4.6, 9.1, 4.45)
    arrow(ax, 9.1, 3.6, 9.1, 3.45)
    arrow(ax, 9.1, 2.4, 9.1, 2.05)
    ax.text(9.2, 0.55, "linking without main fails inside Scrt1.o's _start:\n"
                       "\"undefined reference to main\" -- recorded in run_results.txt",
            fontsize=8.5, color=GRAY)
    save(fig, "lec18_fig3_boot")


def formats():
    fig, ax = plt.subplots(figsize=(9.4, 3.8))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5); ax.axis("off")
    cols = [("ELF", "full metadata:\nsections, symbols,\nentry, debug info\nfor tools & debugger",
             0.5, BLUE),
            ("HEX (Intel HEX)", "text records:\n:LLAAAATTDD...CC\ncarries load address\nper line; ends :00000001FF",
             4.4, GREEN),
            ("BIN", "bare bytes only,\nno addresses;\nflashing tool must be\ntold where it goes",
             8.3, RED)]
    for name, body, x, color in cols:
        box(ax, x, 3.4, name, color, w=3.2, h=0.8)
        ax.text(x + 1.6, 1.9, body, ha="center", va="center", fontsize=9.5)
    ax.text(6, 0.3, "measured: stage ELF 16112 B -> stage.bin 15556 B; first HEX record :10 0350 00 ...",
            ha="center", fontsize=9, color=GRAY, family="DejaVu Sans Mono")
    save(fig, "lec18_fig4_formats")


def main():
    FIG.mkdir(exist_ok=True)
    pipeline(); sections(); boot(); formats()
    print("[OK] four figures generated")


if __name__ == "__main__":
    main()
