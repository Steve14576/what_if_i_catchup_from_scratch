"""lec07-01_make_figures.py — 07 讲配图。

规模纪律：两张静态图，目标 < 5 秒。
运行：uv run --offline --with matplotlib python scripts/lec07-01_make_figures.py
输出：figures/lec07_fig1_boot_chain.svg / .png
      figures/lec07_fig2_disk_map.svg / .png
"""

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

FIG_DIR = "figures"


def box(ax, x, y, w, h, text, fc, ec="#3a3a3a", fs=11, bold=False):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.006,rounding_size=0.01",
        facecolor=fc, edgecolor=ec, linewidth=1.2,
    ))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, fontweight="bold" if bold else "normal")


def make_fig1():
    """引导链四环，每环标出坏了的典型现象。"""
    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(6, 5.9, "开机的四环：串联，前一环不成功，后一环根本不会开始",
            ha="center", fontsize=14, fontweight="bold")

    stages = [
        ("① 固件\nUEFI / BIOS", "#dbe6f5", "进固件设置\nNo bootable device"),
        ("② 引导加载器\nGRUB", "#e2ecdb", "grub>\ngrub rescue>"),
        ("③ 内核 + initramfs", "#f5e6d2", "Kernel panic\nUnable to mount root fs"),
        ("④ systemd\nPID 1", "#ece0f0", "job 超时 90 秒\nemergency mode"),
    ]

    w, gap = 2.55, 0.55
    for i, (title, fc, fail) in enumerate(stages):
        x = 0.35 + i * (w + gap)
        box(ax, x, 3.25, w, 1.0, title, fc, fs=10.5, bold=True)
        if i < 3:
            ax.add_patch(FancyArrowPatch(
                (x + w + 0.06, 3.75), (x + w + gap - 0.06, 3.75),
                arrowstyle="-|>", mutation_scale=16, lw=1.8, color="#555"))
        # 失败现象
        box(ax, x, 1.55, w, 1.05, fail, "#fbeeee", fs=9)

    ax.text(6, 0.5, "上方是四环；下方红框是“坏在这一环”时屏幕上的样子——\n"
                    "按现象对环，比按“开不了机”三个字去猜快得多。",
            ha="center", fontsize=9.5, color="#333", va="center",
            bbox=dict(boxstyle="round,pad=0.4", facecolor="#f7f7f2", edgecolor="#bbb"))

    fig.savefig(f"{FIG_DIR}/lec07_fig1_boot_chain.svg", bbox_inches="tight")
    fig.savefig(f"{FIG_DIR}/lec07_fig1_boot_chain.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


def make_fig2():
    """盘上各部分的物理位置，以及引导路径按什么顺序读它们。"""
    fig, ax = plt.subplots(figsize=(12, 5.0))
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 10.5)
    ax.axis("off")

    ax.text(60, 9.9, "盘上的位置：固件、GRUB、内核各自读哪一块",
            ha="center", fontsize=14, fontweight="bold")

    segs = [
        (2, 20, "分区表\nGPT 或 MBR\n（盘首）", "#cfd9e8"),
        (20, 40, "EFI 分区\nFAT32，512 MB\n\\EFI\\ubuntu\\grubx64.efi", "#dbe6f5"),
        (40, 68, "/boot\nvmlinuz-*（内核）\ninitrd.img-*（initramfs）\ngrub/grub.cfg", "#f5e6d2"),
        (68, 104, "根分区 /\next4\n/etc /var /usr /home", "#e2ecdb"),
        (104, 118, "swap", "#efe0d2"),
    ]
    for x0, x1, label, color in segs:
        ax.add_patch(Rectangle((x0, 4.3), x1 - x0, 2.0, facecolor=color,
                               edgecolor="#3a3a3a", linewidth=1.1))
        ax.text((x0 + x1) / 2, 5.3, label, ha="center", va="center", fontsize=9)

    # 三个读取者
    readers = [
        (30, 7.8, "① 固件读这里\n找 .efi 文件"),
        (54, 8.9, "② GRUB 读这里\n读配置、读内核和 initramfs"),
        (86, 7.8, "③ 内核挂这里\n根文件系统"),
    ]
    for x, y, label in readers:
        ax.text(x, y, label, ha="center", fontsize=9,
                bbox=dict(boxstyle="round,pad=0.3", facecolor="#fffdf2", edgecolor="#999"))
        ax.annotate("", xy=(x, 6.4), xytext=(x, y - 0.35),
                    arrowprops=dict(arrowstyle="-|>", lw=1.4, color="#777"))

    ax.text(60, 3.5,
            "三件事要知道：① EFI 分区被删，固件就找不到 GRUB；② /boot 被格式化，GRUB 找不到配置和内核；\n"
            "③ 根分区的 UUID 变了，内核找不到根。三条路径各自独立，坏在不同段，现象也不同。",
            ha="center", fontsize=9.5, color="#333", va="top",
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#f7f7f2", edgecolor="#bbb"))

    fig.savefig(f"{FIG_DIR}/lec07_fig2_disk_map.svg", bbox_inches="tight")
    fig.savefig(f"{FIG_DIR}/lec07_fig2_disk_map.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    print("wrote figures/lec07_fig1_boot_chain.{svg,png}")
    print("wrote figures/lec07_fig2_disk_map.{svg,png}")
