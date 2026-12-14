"""lec01-02_make_figures.py — 01 讲配图。

规模纪律：一张静态图，目标 < 5 秒。
运行：uv run --offline --with matplotlib python scripts/lec01-02_make_figures.py
输出：figures/lec01_fig1_command_journey.svg / .png
"""

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

FIG_DIR = "figures"


def box(ax, x, y, w, h, text, fc, fs=10, bold=False):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.006,rounding_size=0.012",
        facecolor=fc, edgecolor="#3a3a3a", linewidth=1.2,
    ))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, fontweight="bold" if bold else "normal")


def make_fig1():
    """一条命令从敲下去到跑完的六个环节。"""
    fig, ax = plt.subplots(figsize=(13, 5.2))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 6.4)
    ax.axis("off")

    ax.text(6.5, 6.0, "一条命令的旅程：六个环节，缺一个就跑不起来",
            ha="center", fontsize=14, fontweight="bold")

    stages = [
        ("① 提示符", "#dbe6f5", "你在哪台机器、\n哪个目录、是不是 root"),
        ("② 命令三段", "#e2ecdb", "命令 + 选项 + 参数\n各管一件事"),
        ("③ shell 找命令", "#f5e6d2", "按 PATH 逐个目录找\n找不到就报\ncommand not found"),
        ("④ 内核与发行版", "#ece0f0", "程序凭什么能读磁盘：\n内核代办，发行版提供工具"),
        ("⑤ 路径", "#f5ead8", "程序按路径找文件：\n绝对 / 相对 / . / .. / ~"),
        ("⑥ man", "#d9e8ea", "不知道用法时\n查手册"),
    ]

    w, gap = 1.85, 0.22
    for i, (title, fc, note) in enumerate(stages):
        x = 0.25 + i * (w + gap)
        box(ax, x, 3.55, w, 0.85, title, fc, fs=10, bold=True)
        box(ax, x, 1.75, w, 1.55, note, "#fbfbf7", fs=8.4)
        if i < 5:
            ax.add_patch(FancyArrowPatch(
                (x + w + 0.03, 3.97), (x + w + gap - 0.03, 3.97),
                arrowstyle="-|>", mutation_scale=13, lw=1.5, color="#555"))

    ax.text(6.5, 0.85,
            "①②是“你怎么敲”，③是“shell 怎么找到它”，④是“它凭什么能干活”，⑤⑥是“它去哪找东西、不会用怎么办”。\n"
            "第 ③ 环断：command not found；第 ④ 环断：权限不够或 I/O error；第 ⑤ 环错：No such file or directory。",
            ha="center", fontsize=9.3, color="#333", va="center",
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#f7f7f2", edgecolor="#bbb"))

    fig.savefig(f"{FIG_DIR}/lec01_fig1_command_journey.svg", bbox_inches="tight")
    fig.savefig(f"{FIG_DIR}/lec01_fig1_command_journey.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    print("wrote figures/lec01_fig1_command_journey.{svg,png}")
