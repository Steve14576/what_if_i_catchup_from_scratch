"""lec10-01_make_figures.py — 10 讲配图。

规模纪律：一张静态图，目标 < 5 秒。
运行：uv run --offline --with matplotlib python scripts/lec10-01_make_figures.py
输出：figures/lec10_fig1_apt_layers.svg / .png
"""

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

FIG_DIR = "figures"


def box(ax, x, y, w, h, text, fc, fs=10.5, bold=False):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.006,rounding_size=0.012",
        facecolor=fc, edgecolor="#3a3a3a", linewidth=1.2,
    ))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, fontweight="bold" if bold else "normal")


def make_fig1():
    """包从仓库到文件系统的路径，以及 apt / dpkg 各自负责哪一段。"""
    fig, ax = plt.subplots(figsize=(11.5, 7.6))
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 9.0)
    ax.axis("off")

    ax.text(5.75, 8.6, "一个包从仓库到文件系统：apt 管上半段，dpkg 管下半段",
            ha="center", fontsize=14, fontweight="bold")

    layers = [
        (7.35, "仓库服务器  archive.ubuntu.com / security.ubuntu.com\n.deb 包 + Packages 索引 + GPG 签名", "#dbe6f5"),
        (5.55, "本地索引  /var/lib/apt/lists/\n（只存“有哪些包、哪个版本、依赖谁”）", "#e2ecdb"),
        (3.75, ".deb 缓存  /var/cache/apt/archives/\n（下载下来的包文件）", "#f5e6d2"),
        (1.95, "文件系统  /usr /etc /lib ...\n+ 状态库  /var/lib/dpkg/status", "#ece0f0"),
    ]

    for y, text, fc in layers:
        box(ax, 3.0, y, 7.2, 1.1, text, fc, fs=9.8)

    steps = [
        (7.2, "apt update", "只下载索引，不下载包"),
        (5.4, "apt install", "算依赖、下包、逐个交给 dpkg"),
        (3.6, "dpkg -i", "解包、跑维护脚本、记账"),
    ]
    for y, cmd, note in steps:
        ax.add_patch(FancyArrowPatch((6.6, y), (6.6, y - 0.62),
                                     arrowstyle="-|>", mutation_scale=14, lw=1.6, color="#555"))
        ax.text(7.0, y - 0.31, cmd, ha="left", va="center", fontsize=9.5,
                fontweight="bold", color="#1f3a63")
        ax.text(8.35, y - 0.31, note, ha="left", va="center", fontsize=8.8, color="#444")

    # 左侧分层标尺
    ax.add_patch(FancyBboxPatch((0.9, 5.25), 1.5, 3.2,
                                boxstyle="round,pad=0.01,rounding_size=0.03",
                                facecolor="#f0f4fa", edgecolor="#9db3d0", linewidth=1.0))
    ax.text(1.65, 6.85, "apt\n（上层）", ha="center", va="center",
            fontsize=10.5, fontweight="bold", color="#1f3a63")

    ax.add_patch(FancyBboxPatch((0.9, 1.95), 1.5, 1.1,
                                boxstyle="round,pad=0.01,rounding_size=0.03",
                                facecolor="#f4eef8", edgecolor="#b79bd0", linewidth=1.0))
    ax.text(1.65, 2.5, "dpkg\n（底层）", ha="center", va="center",
            fontsize=10.5, fontweight="bold", color="#4a2f6b")

    ax.text(5.75, 0.75,
            "分界线的意义：dpkg 只认单个 .deb 文件，不替你算依赖、不去下载；\n"
            "apt 负责“该装哪些、从哪下、按什么顺序”，最后一步才逐个调用 dpkg。\n"
            "所以“apt 报依赖问题”时，真正的安装动作其实一次都还没发生。",
            ha="center", fontsize=9.3, color="#333", va="center",
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#f7f7f2", edgecolor="#bbb"))

    fig.savefig(f"{FIG_DIR}/lec10_fig1_apt_layers.svg", bbox_inches="tight")
    fig.savefig(f"{FIG_DIR}/lec10_fig1_apt_layers.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    print("wrote figures/lec10_fig1_apt_layers.{svg,png}")
