"""Lecture 19 figures: tool responsibility chain, probe connection topology,
version pinning record card, PATH resolution with coexisting tools.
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


def box(ax, x, y, w, h, title, sub, color):
    ax.add_patch(plt.Rectangle((x, y), w, h, fill=True, fc="#f2f5f9", ec=color, lw=1.4))
    ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center",
            fontsize=10, color=color, weight="bold")
    ax.text(x + w / 2, y + h * 0.3, sub, ha="center", va="center", fontsize=8.5, color=GRAY)


def chain():
    fig, ax = plt.subplots(figsize=(12.4, 3.6))
    ax.set_xlim(0, 24.8); ax.set_ylim(0, 4.4); ax.axis("off")
    roles = [
        ("editor", "edit .c/.h\n(VS Code, nvim)", BLUE),
        ("configurator", "generate init\n(CubeMX)", ORANGE),
        ("compiler", ".c -> .o\n(gcc ...)", GREEN),
        ("builder", "drive steps\n(make, CMake)", BLUE),
        ("flasher", "write image\n(openocd ...)", RED),
        ("debugger", "run/inspect\n(gdb + probe)", GREEN),
    ]
    x = 0.3
    for i, (name, sub, color) in enumerate(roles):
        box(ax, x, 1.6, 3.6, 1.5, name, sub, color)
        if i < 5:
            ax.annotate("", xy=(x + 4.1, 2.35), xytext=(x + 3.6, 2.35),
                        arrowprops={"arrowstyle": "->", "color": GRAY, "lw": 1.3})
        x += 4.1
    ax.text(0.3, 3.6, "one product may bundle several roles (CubeIDE = editor+builder+flash+debug);\n"
                      "the roles stay distinct even when one program fills several",
            fontsize=9.5, color=GRAY)
    ax.text(0.3, 0.7, "this course so far: editor (any) + WSL gcc (compiler+builder) ... lecture 14 w64devkit (cross compiler)\n"
                      "flasher/debugger rows are concepts until a physical probe appears",
            fontsize=9, color=BLUE)
    save(fig, "lec19_fig1_chain")


def probe():
    fig, ax = plt.subplots(figsize=(9.4, 4.6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6); ax.axis("off")
    box(ax, 0.6, 4.0, 3.0, 1.3, "PC", "IDE / openocd / gdb\n+ USB driver", BLUE)
    box(ax, 5.0, 4.0, 2.6, 1.3, "probe", "ST-Link / J-Link / DAPLink", RED)
    box(ax, 9.0, 4.0, 2.6, 1.3, "target board", "MCU: SWD/JTAG pins\n+ UART pins", GREEN)
    ax.annotate("", xy=(5.0, 4.65), xytext=(3.6, 4.65),
                arrowprops={"arrowstyle": "->", "color": GRAY, "lw": 1.5})
    ax.text(4.3, 4.85, "USB", ha="center", fontsize=9, color=GRAY)
    ax.annotate("", xy=(9.0, 4.65), xytext=(7.6, 4.65),
                arrowprops={"arrowstyle": "->", "color": GRAY, "lw": 1.5})
    ax.text(8.3, 4.85, "SWD 4 wires", ha="center", fontsize=9, color=GRAY)
    ax.text(10.3, 3.5, "SWD: SWDIO/SWCLK,\nGND, (NRST)", fontsize=8.5, color=GRAY, ha="center")
    box(ax, 2.4, 1.0, 7.2, 1.2, "UART path (separate)", "target TX -> USB-serial adapter -> PC terminal\nprint-based debugging; no target control", ORANGE)
    ax.annotate("", xy=(6.0, 2.2), xytext=(6.0, 4.0),
                arrowprops={"arrowstyle": "-", "color": GRAY, "lw": 1.0, "linestyle": ":"})
    ax.text(6, 0.4, "probe: flash + breakpoints + memory read; UART: text in/out only -- neither replaces the other",
            ha="center", fontsize=9, color=BLUE)
    ax.text(6, 5.7, "physical connection -- concepts this lecture, no probe was attached",
            ha="center", fontsize=9.5, color=RED)
    save(fig, "lec19_fig2_probe")


def card():
    fig, ax = plt.subplots(figsize=(9.0, 4.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.4); ax.axis("off")
    ax.add_patch(plt.Rectangle((0.6, 0.5), 10.8, 4.4, fill=False, lw=1.5, ec=BLUE))
    ax.text(6, 4.5, "one version-pinning record: what it must contain", ha="center",
            fontsize=11, color=BLUE, weight="bold")
    rows = [
        ("tool name + exact version string", "gcc (Ubuntu 15.2.0-16ubuntu1) 15.2.0"),
        ("target triple / machine", "x86_64-linux-gnu  vs  x86_64-w64-mingw32"),
        ("origin + integrity", "download URL + SHA-256 of the exact package"),
        ("how it is invoked", "explicit path / PATH / WSL --distribution ... --exec"),
        ("the actual command lines", "-std=c11 -O2 -fsanitize=address,undefined ..."),
        ("date + what was actually run", "outputs archived raw, first save, no overwrite"),
    ]
    y = 3.7
    for field, example in rows:
        ax.text(0.9, y, field, fontsize=9.5, color=GREEN, va="center")
        ax.text(6.4, y, example, fontsize=8.8, color=GRAY, va="center",
                family="DejaVu Sans Mono")
        y -= 0.62
    ax.text(6, 0.15, "this course's TOOLCHAIN.txt and per-lecture run_results.txt follow exactly this shape",
            ha="center", fontsize=9, color=BLUE)
    save(fig, "lec19_fig3_card")


def path():
    fig, ax = plt.subplots(figsize=(9.4, 4.4))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.6); ax.axis("off")
    ax.text(6, 5.2, "typing  gcc  ->  where does the shell look first?", ha="center",
            fontsize=11, color=BLUE, weight="bold")
    dirs = [("C:\\Windows\\System32", "-", GRAY),
            ("C:\\Program Files\\...", "-", GRAY),
            ("%USERPROFILE%\\...\\tools (if added)", "gcc found -> THAT one runs", RED),
            ("not found in any entry", "\"command not recognized\"", BLUE)]
    y = 4.2
    ax.text(0.8, y, "PATH entries, searched in order:", fontsize=9.5, color=GRAY)
    y -= 0.55
    for name, note, color in dirs:
        ax.text(1.2, y, name, fontsize=9.5, color=color, family="DejaVu Sans Mono")
        ax.text(7.6, y, note, fontsize=9, color=color)
        y -= 0.55
    ax.text(6, 1.35, "measured this machine: where.exe gcc finds NOTHING on Windows PATH --\n"
                     "w64devkit gcc is called by full path, WSL gcc lives inside Ubuntu only",
            ha="center", fontsize=9, color=GREEN)
    ax.text(6, 0.5, "two compilers coexisting is fine; ambiguity comes from PATH order, not from existence",
            ha="center", fontsize=9, color=ORANGE)
    save(fig, "lec19_fig4_path")


def main():
    FIG.mkdir(exist_ok=True)
    chain(); probe(); card(); path()
    print("[OK] four figures generated")


if __name__ == "__main__":
    main()
