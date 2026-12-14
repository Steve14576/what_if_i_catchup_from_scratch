"""lec04-02_make_figures.py — 04 讲配图。

规模纪律：一张静态图，目标 < 5 秒。
运行：uv run --offline --with matplotlib python scripts/lec04-02_make_figures.py
输出：figures/lec04_fig1_three_phases.svg / .png
"""

from matplotlib.patches import Rectangle
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

FIG_DIR = "figures"

# (东西, 开机时, 运行时, 重启后, 重启后那一格的性质)
ROWS = [
    ("内核", "装进内存", "一直在跑", "重新装一次", "rebuild"),
    ("文件系统", "被挂载到 /", "有文件读写", "挂载重建；磁盘数据还在", "keep"),
    ("服务", "systemd 按依赖拉起", "一直在跑", "重新拉起", "rebuild"),
    ("/run", "启动早期创建（tmpfs）", "放 PID 文件、socket", "清空", "gone"),
    ("/tmp", "tmpfs", "放临时文件", "可能清空", "gone"),
    ("内存里的进程", "—", "全在内存", "全没了", "gone"),
    ("/etc 里的配置", "被程序读一次", "不会自动变", "重新读一次", "rebuild"),
]

KIND_COLOR = {
    "keep": "#d6ead8",     # 数据还在
    "rebuild": "#f5e6d2",  # 重新生成
    "gone": "#fbeeee",     # 清空
}


def make_fig1():
    fig, ax = plt.subplots(figsize=(12.5, 6.2))
    ax.set_xlim(0, 12.5)
    ax.set_ylim(0, 9.2)
    ax.axis("off")

    ax.text(6.25, 8.8, "同一件东西，在三个阶段里处境不同",
            ha="center", fontsize=14, fontweight="bold")

    col_x = [0.3, 2.9, 5.9, 8.9]
    col_w = [2.5, 2.9, 2.9, 3.3]
    headers = ["东西", "开机时", "运行时", "重启后"]

    y = 7.6
    for i, h in enumerate(headers):
        ax.add_patch(Rectangle((col_x[i], y), col_w[i], 0.7,
                               facecolor="#e4e4dc", edgecolor="#3a3a3a", linewidth=1.1))
        ax.text(col_x[i] + col_w[i] / 2, y + 0.35, h, ha="center", va="center",
                fontsize=10.5, fontweight="bold")

    for r, (thing, boot, run, after, kind) in enumerate(ROWS):
        y = 6.75 - r * 0.78
        cells = [thing, boot, run, after]
        for i, text in enumerate(cells):
            fc = "#fbfbf7" if i < 3 else KIND_COLOR[kind]
            ax.add_patch(Rectangle((col_x[i], y), col_w[i], 0.7,
                                   facecolor=fc, edgecolor="#3a3a3a", linewidth=0.9))
            ax.text(col_x[i] + col_w[i] / 2, y + 0.35, text, ha="center", va="center",
                    fontsize=9.2, fontweight="bold" if i == 0 else "normal")

    ax.text(6.25, 0.75,
            "最后一列的颜色就是这一讲的全部内容：绿=数据还在，黄=重新生成，红=清空。\n"
            "红色那三行是“重启就没了”的根源：它们不在磁盘上，而在内存里。",
            ha="center", fontsize=9.5, color="#333", va="center",
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#f7f7f2", edgecolor="#bbb"))

    fig.savefig(f"{FIG_DIR}/lec04_fig1_three_phases.svg", bbox_inches="tight")
    fig.savefig(f"{FIG_DIR}/lec04_fig1_three_phases.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    print("wrote figures/lec04_fig1_three_phases.{svg,png}")
