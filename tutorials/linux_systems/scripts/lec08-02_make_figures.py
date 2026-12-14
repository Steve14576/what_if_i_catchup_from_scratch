"""lec08-02_make_figures.py — 08 讲配图。

规模纪律：一张静态图，目标 < 5 秒。
运行：uv run --offline --with matplotlib python scripts/lec08-02_make_figures.py
输出：figures/lec08_fig1_sudo_path.svg / .png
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


def arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2),
                                 arrowstyle="-|>", mutation_scale=15, lw=1.6, color="#555"))


def make_fig1():
    """sudo 的执行路径：setuid 让它以 root 身份启动，再查授权。"""
    fig, ax = plt.subplots(figsize=(9.5, 8.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")

    ax.text(5, 9.65, "sudo 到底做了什么：换身份执行，不是“提权开关”",
            ha="center", fontsize=13.5, fontweight="bold")

    box(ax, 1.2, 8.2, 7.6, 0.85,
        "你敲：sudo ls\n身份：administrator1（普通用户，UID 1000）", "#dbe6f5")
    arrow(ax, 5, 8.15, 5, 7.75)

    box(ax, 1.2, 6.35, 7.6, 1.35,
        "/usr/bin/sudo\n属主 root，权限位里带 s（setuid）\n"
        "→ 这个进程一启动，就是以 root 身份在跑", "#f5e6d2", fs=9.8)
    arrow(ax, 5, 6.3, 5, 5.9)

    box(ax, 1.2, 4.55, 7.6, 1.3,
        "sudo 用它这份 root 身份，去读 /etc/sudoers\n"
        "检查：administrator1 在不在授权名单里（Ubuntu 默认看 sudo 组）", "#e2ecdb", fs=9.8)

    # 两个分支
    arrow(ax, 3.6, 4.5, 3.0, 3.5)
    arrow(ax, 6.4, 4.5, 7.0, 3.5)

    box(ax, 0.6, 2.35, 4.4, 1.1, "在名单里\n以 root 身份执行 ls", "#d6ead8", fs=10)
    box(ax, 5.0, 2.35, 4.4, 1.1,
        "不在名单里\n拒绝，并报“not in the sudoers file”", "#fbeeee", fs=9.5)

    ax.text(5, 1.45,
            "两件事各自独立：① 能不能“换身份”——由 setuid 位决定，是文件的属性；\n"
            "② 允不允许换——由 /etc/sudoers 决定，是配置。所以“sudo 报 not in the sudoers file”\n"
            "不是密码错，也不是权限位坏了，是配置里没放行。",
            ha="center", fontsize=9.5, color="#333", va="center",
            bbox=dict(boxstyle="round,pad=0.5", facecolor="#f7f7f2", edgecolor="#bbb"))

    fig.savefig(f"{FIG_DIR}/lec08_fig1_sudo_path.svg", bbox_inches="tight")
    fig.savefig(f"{FIG_DIR}/lec08_fig1_sudo_path.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    print("wrote figures/lec08_fig1_sudo_path.{svg,png}")
