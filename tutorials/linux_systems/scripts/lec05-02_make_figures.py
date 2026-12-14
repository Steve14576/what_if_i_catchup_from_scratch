"""lec05-02_make_figures.py — 05 讲配图。

规模纪律：一张静态图，目标 < 5 秒。
运行：uv run --offline --with matplotlib python scripts/lec05-02_make_figures.py
输出：figures/lec05_fig1_three_questions.svg / .png
"""

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

FIG_DIR = "figures"


def box(ax, x, y, w, h, text, fc, fs=10.5, bold=False, ec="#3a3a3a"):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.006,rounding_size=0.012",
        facecolor=fc, edgecolor=ec, linewidth=1.2,
    ))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, fontweight="bold" if bold else "normal")


def arrow(ax, x1, y1, x2, y2, label=None, lx=None, ly=None):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=14, lw=1.6, color="#555"))
    if label:
        ax.text(lx, ly, label, ha="center", va="center", fontsize=9, color="#333",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#fffdf2",
                          edgecolor="#bbb", linewidth=0.7))


def make_fig1():
    fig, ax = plt.subplots(figsize=(11.5, 7.4))
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 8.6)
    ax.axis("off")

    ax.text(5.75, 8.25, "三问的顺序：每一问决定下一问能用什么",
            ha="center", fontsize=14, fontweight="bold")

    box(ax, 3.3, 7.05, 4.9, 0.75, "一个现象：某服务起不来", "#e4e4dc", bold=True)

    arrow(ax, 5.75, 7.0, 5.75, 6.55)

    box(ax, 1.0, 5.45, 5.0, 1.05, "第一问  属于六类里的哪一类？", "#dbe6f5", bold=True)
    box(ax, 6.5, 5.45, 4.0, 1.05, "决定：敲哪条命令\n（类是命令的入口）", "#fbfbf7", fs=9.2)

    arrow(ax, 5.75, 5.4, 5.75, 4.95, "常给出两个候选", 7.9, 5.15)

    box(ax, 1.0, 3.85, 5.0, 1.05, "第二问  在四层里的哪一层？", "#e2ecdb", bold=True)
    box(ax, 6.5, 3.85, 4.0, 1.05, "决定：看哪份证据\n（层是证据的入口）", "#fbfbf7", fs=9.2)

    arrow(ax, 5.75, 3.8, 5.75, 3.35, "候选收敛成一个", 7.9, 3.55)

    box(ax, 1.0, 2.25, 5.0, 1.05, "第三问  用哪条命令验证？", "#f5e6d2", bold=True)
    box(ax, 6.5, 2.25, 4.0, 1.05, "命令 + 期望值\n（没有期望值就不算验证）", "#fbfbf7", fs=9.2)

    arrow(ax, 5.75, 2.2, 5.75, 1.75)

    box(ax, 3.3, 0.95, 4.9, 0.75, "判决：确认 / 排除 / 换下一个候选", "#d6ead8", bold=True)

    ax.text(5.75, 0.35,
            "顺序不能调换：不知道是哪一类，就不知道敲哪条命令；不知道在哪一层，就不知道该看哪份证据。",
            ha="center", fontsize=9.3, color="#333", va="center",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#f7f7f2", edgecolor="#bbb"))

    fig.savefig(f"{FIG_DIR}/lec05_fig1_three_questions.svg", bbox_inches="tight")
    fig.savefig(f"{FIG_DIR}/lec05_fig1_three_questions.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    print("wrote figures/lec05_fig1_three_questions.{svg,png}")
