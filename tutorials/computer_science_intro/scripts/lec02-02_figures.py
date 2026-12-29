# 规模纪律：四张示意图，目标 < 10 秒。无头 Agg，GBK 控制台只打印 ASCII。
# 第 02 讲（一台计算机长什么样）的配图，输出到 figures/，命名 lec02_fig{M}_{描述}：
#   fig1 冯·诺依曼四部件与数据流
#   fig2 时钟信号与时钟周期
#   fig3 开机引导六步
#   fig4 地址位数与地址空间（对数轴）
import os
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

T0 = time.perf_counter()
os.makedirs("figures", exist_ok=True)


def save(fig, name):
    fig.savefig(f"figures/{name}.svg", bbox_inches="tight")
    fig.savefig(f"figures/{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("[OK] figures/" + name + ".svg / .png")


def box(ax, x, y, w, h, text, fc="#eef4fb", fs=11):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08",
                                linewidth=1.4, edgecolor="#33475b", facecolor=fc))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def arrow(ax, p1, p2, style="-|>", color="#33475b"):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=14,
                                 linewidth=1.4, color=color))


# ---------- fig1 冯·诺依曼四部件与数据流 ----------
fig, ax = plt.subplots(figsize=(8.4, 5.0))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.4)
ax.axis("off")

box(ax, 0.5, 4.3, 2.4, 1.2, "输入设备")
box(ax, 3.8, 4.3, 2.4, 1.2, "内存\n（指令 + 数据）", fc="#fff3dc")
box(ax, 7.1, 4.3, 2.4, 1.2, "CPU\n（运算 + 控制）", fc="#e6f4ea")
box(ax, 0.5, 0.5, 2.4, 1.2, "输出设备")

ax.add_patch(FancyBboxPatch((3.2, 2.3), 3.6, 0.8, boxstyle="round,pad=0.05",
                            linewidth=1.4, edgecolor="#33475b", facecolor="#e9e9e9"))
ax.text(5.0, 2.7, "总线（地址 / 数据 / 控制）", ha="center", va="center", fontsize=11)

arrow(ax, (2.9, 4.9), (3.8, 4.9))
ax.text(3.35, 5.05, "写入", ha="center", fontsize=9)
arrow(ax, (6.2, 5.1), (7.1, 5.1))
ax.text(6.65, 5.25, "取指令", ha="center", fontsize=9)
arrow(ax, (7.1, 4.6), (6.2, 4.6))
ax.text(6.65, 4.42, "写回", ha="center", fontsize=9)
arrow(ax, (3.8, 4.5), (2.9, 4.5))
ax.text(3.35, 4.18, "取结果", ha="center", fontsize=9)

arrow(ax, (3.9, 4.35), (2.1, 1.75), style="-|>", color="#888888")
ax.text(2.5, 3.05, "结果送出", fontsize=9, color="#666666")
arrow(ax, (5.0, 3.1), (5.0, 4.3), style="<|-|>", color="#888888")

ax.text(5.0, 6.05, "冯·诺依曼模型：四类部件 + 总线，指令与数据同存内存",
        ha="center", fontsize=12)
save(fig, "lec02_fig1_von_neumann")

# ---------- fig2 时钟信号与时钟周期 ----------
fig, ax = plt.subplots(figsize=(8.0, 3.2))
t = np.linspace(0, 6, 1500)
clk = (np.floor(t) % 2 == 0).astype(float)
ax.plot(t, clk, linewidth=2.2, color="#1f5fa8")
ax.set_ylim(-0.35, 1.6)
ax.set_yticks([0, 1])
ax.set_yticklabels(["低电平", "高电平"])
ax.set_xlabel("时间")
ax.set_title("时钟信号：方波每翻转一次推进半个周期")
ax.annotate("", xy=(2, 1.3), xytext=(4, 1.3),
            arrowprops=dict(arrowstyle="<->", linewidth=1.3))
ax.text(3, 1.38, "一个时钟周期", ha="center", fontsize=10)
ax.annotate("上升沿：电路在此刻更新状态", xy=(4, 1.0), xytext=(4.2, 1.42),
            arrowprops=dict(arrowstyle="->", linewidth=1.2), fontsize=10)
ax.grid(axis="x", alpha=0.25)
save(fig, "lec02_fig2_clock")

# ---------- fig3 开机引导六步 ----------
fig, ax = plt.subplots(figsize=(6.0, 7.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 13.2)
ax.axis("off")
steps = ["1. 上电：电源与时钟开始工作",
         "2. 固件自检（POST）：查内存、显卡、键盘",
         "3. 固件按启动顺序读取引导设备",
         "4. 引导加载器接管（GRUB / Windows Boot Manager）",
         "5. 操作系统内核启动：初始化 CPU、内存、驱动",
         "6. 系统服务启动，出现登录界面"]
ys = [10.6 - i * 1.95 for i in range(6)]
for y, s in zip(ys, steps):
    box(ax, 0.6, y, 8.8, 1.3, s, fs=9.5)
for i in range(5):
    arrow(ax, (5.0, ys[i]), (5.0, ys[i + 1] + 1.3))
ax.text(5.0, 12.7, "开机引导六步", ha="center", fontsize=12)
save(fig, "lec02_fig3_boot")

# ---------- fig4 地址位数与地址空间 ----------
fig, ax = plt.subplots(figsize=(7.0, 4.2))
bits = [8, 16, 32, 64]
addrs = [float(2 ** b) for b in bits]
bars = ax.bar([f"{b} 位" for b in bits], addrs, color=["#9ec5e8", "#6fa8dc", "#3d7ec0", "#1f5fa8"])
ax.set_yscale("log")
ax.set_ylabel("可区分的地址个数（对数轴）")
ax.set_xlabel("地址位数")
ax.set_title("地址位数与地址空间：每多 1 位，地址空间翻倍")
for b, v, n in zip(bars, addrs, bits):
    ax.text(b.get_x() + b.get_width() / 2, v * 1.3, f"2^{n}",
            ha="center", va="bottom", fontsize=10)
ax.text(2, 2 ** 32 * 0.12, "32 位 ≈ 4 GiB", ha="center", fontsize=10, color="#1f5fa8")
ax.grid(axis="y", alpha=0.25)
save(fig, "lec02_fig4_address_space")

print(f"runtime={time.perf_counter() - T0:.2f}s")
