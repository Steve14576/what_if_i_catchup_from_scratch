"""Lecture 20 figures: MCU internal blocks, Cortex-M memory map,
register side-effect sequence, CPU vs DMA bus sharing.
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


def box(ax, x, y, w, h, title, sub="", color=BLUE, fs=10):
    ax.add_patch(plt.Rectangle((x, y), w, h, fill=True, fc="#f2f5f9", ec=color, lw=1.4))
    if sub:
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center",
                fontsize=fs, color=color, weight="bold")
        ax.text(x + w / 2, y + h * 0.3, sub, ha="center", va="center", fontsize=8.5, color=GRAY)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=fs, color=color, weight="bold")


def blocks():
    fig, ax = plt.subplots(figsize=(9.8, 4.6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6); ax.axis("off")
    ax.text(6, 5.6, "generic Cortex-M class MCU (block diagram, not a specific part)",
            ha="center", fontsize=10, color=GRAY)
    box(ax, 0.6, 3.4, 2.8, 1.4, "CPU core", "registers, ALU,\ninterrupt controller", RED)
    box(ax, 0.6, 1.2, 2.8, 1.4, "bus matrix", "arbitrates all\naccesses", ORANGE)
    box(ax, 4.2, 3.4, 3.0, 1.4, "Flash", "code + constants\n(.text/.rodata/.data init)", BLUE)
    box(ax, 4.2, 1.2, 3.0, 1.4, "RAM", ".data .bss stack heap", BLUE)
    for i, name in enumerate(["GPIO", "timer", "ADC", "UART", "DMA", "SPI"]):
        box(ax, 8.0 + (i % 2) * 1.9, 3.4 - (i // 2) * 1.15, 1.7, 0.95, name, "", GREEN, fs=9)
    ax.text(8.95, 0.65, "peripherals (each = register group)", ha="center",
            fontsize=9, color=GREEN)
    ax.annotate("", xy=(2.0, 2.6), xytext=(2.0, 3.4),
                arrowprops={"arrowstyle": "<->", "color": GRAY, "lw": 1.3})
    ax.annotate("", xy=(5.7, 2.6), xytext=(5.7, 3.4),
                arrowprops={"arrowstyle": "<->", "color": GRAY, "lw": 1.3})
    ax.annotate("", xy=(3.4, 4.1), xytext=(4.2, 4.1),
                arrowprops={"arrowstyle": "<->", "color": GRAY, "lw": 1.3})
    ax.annotate("", xy=(3.4, 1.9), xytext=(4.2, 1.9),
                arrowprops={"arrowstyle": "<->", "color": GRAY, "lw": 1.3})
    ax.annotate("", xy=(7.2, 3.9), xytext=(8.0, 3.9),
                arrowprops={"arrowstyle": "<->", "color": GRAY, "lw": 1.3})
    ax.annotate("", xy=(7.2, 1.9), xytext=(8.0, 1.9),
                arrowprops={"arrowstyle": "<->", "color": GRAY, "lw": 1.3})
    ax.text(6, 0.15, "every box hangs off the same bus; every peripheral is reached through addresses",
            ha="center", fontsize=9, color=BLUE)
    save(fig, "lec20_fig1_blocks")


def memmap():
    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6); ax.axis("off")
    regions = [
        ("0x0000_0000", "code region\n(flash aliased / bootloader)", BLUE),
        ("0x2000_0000", "SRAM\n(.data .bss stack heap)", GREEN),
        ("0x4000_0000", "peripherals\n(GPIO/timer/ADC/UART register groups)", RED),
        ("0xE000_0000", "system / debug\n(NVIC, SysTick)", GRAY),
    ]
    y = 5.0
    for addr, note, color in regions:
        ax.text(0.5, y, addr, fontsize=9.5, color=color, family="DejaVu Sans Mono")
        ax.add_patch(plt.Rectangle((3.0, y - 0.75), 1.7, 0.85, fill=True,
                                   fc="#e8eef5", ec=color, lw=1.3))
        ax.text(3.85, y - 0.32, "region", ha="center", fontsize=9, color=color)
        ax.text(5.1, y - 0.32, note, fontsize=9, color=GRAY, va="center")
        y -= 1.15
    ax.text(6, 0.3, "4 GB address space of a typical Cortex-M: some addresses point to RAM,\nsome point straight at hardware",
            ha="center", fontsize=9, color=BLUE)
    save(fig, "lec20_fig2_memmap")


def sideeffect():
    fig, ax = plt.subplots(figsize=(9.4, 4.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.4); ax.axis("off")
    steps = [
        ("CPU", "write CTRL: START=1", 4.4, BLUE),
        ("hardware", "sees START, starts conversion\n(takes time)", 3.4, RED),
        ("hardware", "conversion done:\nDATA loaded, STATUS.READY=1", 2.2, RED),
        ("CPU", "poll STATUS & READY -> true,\nread DATA, clear READY", 0.9, BLUE),
    ]
    for who, text, y, color in steps:
        ax.text(1.5, y, who, fontsize=10, color=color, weight="bold", va="center")
        ax.text(3.2, y, text, fontsize=9.5, va="center")
    ax.annotate("", xy=(2.9, 4.4), xytext=(2.3, 4.4),
                arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.annotate("", xy=(2.9, 2.6), xytext=(2.3, 3.0),
                arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.annotate("", xy=(2.9, 1.3), xytext=(2.3, 1.9),
                arrowprops={"arrowstyle": "->", "color": GRAY})
    ax.text(8.6, 3.2, "the write did two things:\nstored a bit AND\nstarted a machine action",
            fontsize=9.5, color=ORANGE, va="center")
    ax.text(8.6, 1.2, "reading can also change state\n(fIFO pop, flag clear):\nread = consume", fontsize=9.5,
            color=ORANGE, va="center")
    ax.text(6, 0.15, "measured as code shape in reg_sim.c (host simulation); not real silicon this lecture",
            ha="center", fontsize=8.5, color=GRAY)
    save(fig, "lec20_fig3_sideeffect")


def busshare():
    fig, ax = plt.subplots(figsize=(9.0, 4.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.4); ax.axis("off")
    box(ax, 0.8, 3.6, 3.2, 1.1, "CPU core", "", RED)
    box(ax, 0.8, 1.9, 3.2, 1.1, "DMA controller", "moves data without CPU", GREEN)
    box(ax, 5.4, 2.7, 2.4, 1.2, "bus matrix", "one master at a time\nper slave port", ORANGE)
    box(ax, 9.0, 3.6, 2.4, 1.1, "Flash", "", BLUE)
    box(ax, 9.0, 1.9, 2.4, 1.1, "RAM / peripheral", "", BLUE)
    ax.annotate("", xy=(5.4, 4.15), xytext=(4.0, 4.15),
                arrowprops={"arrowstyle": "->", "color": RED, "lw": 1.4})
    ax.annotate("", xy=(5.4, 2.45), xytext=(4.0, 2.45),
                arrowprops={"arrowstyle": "->", "color": GREEN, "lw": 1.4})
    ax.annotate("", xy=(9.0, 4.15), xytext=(7.8, 4.15),
                arrowprops={"arrowstyle": "->", "color": GRAY, "lw": 1.3})
    ax.annotate("", xy=(9.0, 2.45), xytext=(7.8, 2.45),
                arrowprops={"arrowstyle": "->", "color": GRAY, "lw": 1.3})
    ax.text(6, 1.1, "CPU keeps fetching while DMA fills a buffer: bus slots are time-shared,\n"
                    "DMA usually steals some bandwidth -- that is the trade, not free parallelism",
            ha="center", fontsize=9, color=BLUE)
    save(fig, "lec20_fig4_busshare")


def main():
    FIG.mkdir(exist_ok=True)
    blocks(); memmap(); sideeffect(); busshare()
    print("[OK] four figures generated")


if __name__ == "__main__":
    main()
