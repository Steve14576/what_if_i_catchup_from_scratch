"""lec06-02_make_figures.py — 06 讲配图。

规模纪律：两张静态图，目标 < 5 秒。
运行：uv run --with matplotlib python scripts/lec06-02_make_figures.py
输出：figures/lec06_fig1_disk_layers.svg / .png
      figures/lec06_fig2_partition_plans.svg / .png
字体：Microsoft YaHei（本机实测缺字 0）；负号用 ASCII，避免 U+2212 缺字形。
"""

from matplotlib.patches import FancyBboxPatch, Rectangle
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

FIG_DIR = "figures"


def box(ax, x, y, w, h, text, fc, ec="#3a3a3a", fs=11, bold=False, radius=0.02):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.006,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=1.2,
    ))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, fontweight="bold" if bold else "normal", wrap=True)


def make_fig1():
    """一块盘从裸盘到挂载点的四层关系。"""
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.955, "一块盘是怎样长到文件树上的：四层，每层只认下一层",
            ha="center", fontsize=14, fontweight="bold")

    # 第 1 层：物理盘
    box(ax, 0.03, 0.60, 0.94, 0.28, "", "#e8eef7")
    ax.text(0.5, 0.855, "第 1 层  物理盘 /dev/sda（一整块设备）",
            ha="center", fontsize=11, fontweight="bold", color="#1f3a63")

    # 盘内：分区表 + 两个分区
    box(ax, 0.06, 0.635, 0.16, 0.17,
        "分区表\nGPT / MBR\n（盘首几 MB）", "#cfd9e8", fs=9.5)
    box(ax, 0.25, 0.635, 0.34, 0.17,
        "分区 1  /dev/sda1\next4 文件系统\nUUID 129e...b37bd", "#d6ead8", fs=9.5)
    box(ax, 0.62, 0.635, 0.32, 0.17,
        "分区 2  /dev/sda2\nswap（没有文件）", "#f0dfc8", fs=9.5)

    # 箭头
    for x in (0.42, 0.78):
        ax.annotate("", xy=(x, 0.545), xytext=(x, 0.625),
                    arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#555"))

    # 第 2 层：文件系统
    box(ax, 0.25, 0.415, 0.34, 0.13, "第 2 层  文件系统\n在分区上组织文件与目录", "#d6ead8")
    box(ax, 0.62, 0.415, 0.32, 0.13, "第 2 层  swap 不是文件系统\n是内存的后备区域", "#f0dfc8", fs=10)

    # 箭头
    ax.annotate("", xy=(0.42, 0.315), xytext=(0.42, 0.405),
                arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#555"))

    # 第 3 层：挂载
    box(ax, 0.25, 0.19, 0.34, 0.12, "第 3 层  挂载点\n挂到 / 上（findmnt 可见）", "#cfe0f5")
    box(ax, 0.62, 0.19, 0.32, 0.12, "第 4 层  使用\n[SWAP] 标在 lsblk 里", "#efe2d0", fs=10)

    # 底部说明
    ax.text(0.5, 0.085,
            "分区表只记“第几个扇区到第几个扇区”；文件系统负责把扇区组织成文件；\n"
            "挂载点决定它出现在文件树的哪个位置；swap 不经过文件系统这一层。",
            ha="center", fontsize=10, color="#333",
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#f7f7f2", edgecolor="#bbb"))

    fig.savefig(f"{FIG_DIR}/lec06_fig1_disk_layers.svg", bbox_inches="tight")
    fig.savefig(f"{FIG_DIR}/lec06_fig1_disk_layers.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


def make_fig2():
    """三种分区方案的空间分配对比。"""
    fig, ax = plt.subplots(figsize=(11, 5.4))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 11.6)
    ax.axis("off")

    ax.text(50, 10.9, "三种分区方案：同一块盘，切法不同，代价不同",
            ha="center", fontsize=14, fontweight="bold")

    plans = [
        ("方案 A\n只有 /", [(0, 100, "/（整块盘）", "#cfe0f5")]),
        ("方案 B\n/ + /home", [(0, 40, "/", "#cfe0f5"), (40, 100, "/home", "#d6ead8")]),
        ("方案 C\n/ + /var + /home",
         [(0, 25, "/", "#cfe0f5"), (25, 45, "/var", "#f0dfc8"), (45, 100, "/home", "#d6ead8")]),
    ]

    for i, (label, segs) in enumerate(plans):
        y = 7.4 - i * 2.3
        ax.text(2, y + 1.25, label, ha="left", fontsize=10.5, fontweight="bold")
        for x0, x1, name, color in segs:
            ax.add_patch(Rectangle((2 + x0 * 0.96, y), (x1 - x0) * 0.96, 1.0,
                                   facecolor=color, edgecolor="#3a3a3a", linewidth=1.1))
            ax.text(2 + (x0 + x1) / 2 * 0.96, y + 0.5, name, ha="center", va="center", fontsize=10)

    ax.text(50, 0.35,
            "A：简单，但 /var 写爆会拖垮整个系统，重装系统时数据与应用混在一起。\n"
            "B：重装不丢用户数据；代价是两块空间都要预估。\n"
            "C：日志和数据库写爆只影响 /var；代价是三块空间都要预估，/var 给少了会在半夜爆。",
            ha="center", fontsize=9.5, color="#333", va="bottom",
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#f7f7f2", edgecolor="#bbb"))

    fig.savefig(f"{FIG_DIR}/lec06_fig2_partition_plans.svg", bbox_inches="tight")
    fig.savefig(f"{FIG_DIR}/lec06_fig2_partition_plans.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    print("wrote figures/lec06_fig1_disk_layers.{svg,png}")
    print("wrote figures/lec06_fig2_partition_plans.{svg,png}")
