"""lec02-02_make_figures.py — 02 讲配图。

规模纪律：一张静态图，目标 < 5 秒。
运行：uv run --offline --with matplotlib python scripts/lec02-02_make_figures.py
输出：figures/lec02_fig1_six_classes.svg / .png
"""

import math

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

FIG_DIR = "figures"

# 六类的环绕顺序（顺时针，从正上方开始）
CLASSES = ["进程", "服务", "网络", "存储", "文件", "用户与权限"]
COLORS = ["#dbe6f5", "#e2ecdb", "#f5e6d2", "#ece0f0", "#f5ead8", "#d9e8ea"]

# 咬合关系：(类A, 类B, 线上写的话, 标签在线上的位置 0-1)
# 长斜线穿过中心，标签往两端放，让中心区空出来
EDGES = [
    ("进程", "用户与权限", "每个进程带一个运行身份", 0.55),
    ("进程", "文件", "进程打开着文件", 0.78),
    ("进程", "网络", "监听端口的都是进程", 0.78),
    ("服务", "进程", "服务是被托管的进程", 0.5),
    ("服务", "用户与权限", "服务用专用账号跑", 0.36),
    ("文件", "存储", "文件住在文件系统里", 0.5),
]


def pos(name, cx=5.0, cy=4.7, r=2.4):
    i = CLASSES.index(name)
    ang = math.pi / 2 - i * (2 * math.pi / 6)
    return cx + r * math.cos(ang), cy + r * math.sin(ang)


def make_fig1():
    fig, ax = plt.subplots(figsize=(11.5, 7.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0.3, 8.9)
    ax.axis("off")

    ax.text(5, 8.6, "六类东西怎么互相咬合：没有哪一类是孤立的",
            ha="center", fontsize=14, fontweight="bold")

    # 连线
    for a, b, label, t in EDGES:
        x1, y1 = pos(a)
        x2, y2 = pos(b)
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-",
                                     lw=1.5, color="#888", shrinkA=34, shrinkB=34))
        mx = x1 + (x2 - x1) * t
        my = y1 + (y2 - y1) * t
        ax.text(mx, my, label, ha="center", va="center", fontsize=8.2, color="#333",
                bbox=dict(boxstyle="round,pad=0.22", facecolor="#fffdf2",
                          edgecolor="#bbb", linewidth=0.7))

    # 六个类
    for name, color in zip(CLASSES, COLORS):
        x, y = pos(name)
        ax.add_patch(FancyBboxPatch(
            (x - 0.72, y - 0.32), 1.44, 0.64,
            boxstyle="round,pad=0.01,rounding_size=0.03",
            facecolor=color, edgecolor="#3a3a3a", linewidth=1.3))
        ax.text(x, y, name, ha="center", va="center", fontsize=10.5, fontweight="bold")

    ax.text(5, 0.95,
            "六条连线是六条真实的依赖：改动其中一类，往往牵动另一类。\n"
            "最典型的是进程——它同时咬住权限、文件、网络、服务四类，所以排障时先问“哪个进程”。",
            ha="center", fontsize=9.3, color="#333", va="center",
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#f7f7f2", edgecolor="#bbb"))

    fig.savefig(f"{FIG_DIR}/lec02_fig1_six_classes.svg", bbox_inches="tight")
    fig.savefig(f"{FIG_DIR}/lec02_fig1_six_classes.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    print("wrote figures/lec02_fig1_six_classes.{svg,png}")
