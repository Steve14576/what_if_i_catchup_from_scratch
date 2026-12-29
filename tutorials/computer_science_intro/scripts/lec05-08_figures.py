# 规模纪律：四张示意图，目标 < 10 秒。无头 Agg，GBK 控制台只打印 ASCII。
# 第 05–08 讲的补图（这四讲写于出图环节建立之前，本次统一补）：
#   lec05_fig1_venn        布尔运算与集合的对应：AND 交集、OR 并集、XOR 对称差
#   lec06_fig1_half_adder  半加器结构：一个异或门算和，一个与门算进位
#   lec07_fig1_disk        磁盘盘片俯视：磁道、扇区、读写头
#   lec08_fig1_bitdepth    位深与可表示颜色数（对数轴）
import os
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Wedge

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
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                                linewidth=1.4, edgecolor="#33475b", facecolor=fc))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def arrow(ax, p1, p2, color="#33475b"):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=13,
                                 linewidth=1.3, color=color))


# ---------- 05 韦恩图 ----------
fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.6))
titles = ["与门 AND：交集\n两个都为 1 才为 1",
          "或门 OR：并集\n至少一个为 1 就为 1",
          "异或门 XOR：对称差\n两个不同才为 1"]
colors = ["#1f5fa8", "#2f73c0", "#c0392b"]
for ax, title, color in zip(axes, titles, colors):
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.15, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")
    c1 = Circle((-0.42, 0), 0.72, fill=False, edgecolor="#33475b", linewidth=1.6)
    c2 = Circle((0.42, 0), 0.72, fill=False, edgecolor="#33475b", linewidth=1.6)
    ax.add_patch(c1)
    ax.add_patch(c2)
    if title.startswith("与门"):
        inter = Circle((-0.42, 0), 0.72, facecolor=color, alpha=0.55, edgecolor="none")
        inter.set_clip_path(c2)
        ax.add_patch(inter)
    elif title.startswith("或门"):
        ax.add_patch(Circle((-0.42, 0), 0.72, facecolor=color, alpha=0.45, edgecolor="none"))
        ax.add_patch(Circle((0.42, 0), 0.72, facecolor=color, alpha=0.45, edgecolor="none"))
    else:
        # 对称差：先涂两个完整圆，再用白色盖掉交集（交集用多边形精确构造，不依赖 clip_path）
        ax.add_patch(Circle((-0.42, 0), 0.72, facecolor=color, alpha=0.45, edgecolor="none"))
        ax.add_patch(Circle((0.42, 0), 0.72, facecolor=color, alpha=0.45, edgecolor="none"))
        r, d = 0.72, 0.42
        half = np.arccos(d / r)                      # 交点相对圆 A 的半张角
        a = np.linspace(-half, half, 200)            # 圆 A 上落在圆 B 内的弧
        px = -d + r * np.cos(a)
        py = r * np.sin(a)
        b = np.linspace(np.pi - half, np.pi + half, 200)  # 圆 B 上落在圆 A 内的弧
        qx = d + r * np.cos(b)
        qy = r * np.sin(b)
        ax.fill(np.concatenate([px, qx]), np.concatenate([py, qy]),
                facecolor="white", edgecolor="none", zorder=5)
    ax.text(-0.95, 0.85, "A", fontsize=12)
    ax.text(0.85, 0.85, "B", fontsize=12)
    ax.set_title(title, fontsize=10)
save(fig, "lec05_fig1_venn")

# ---------- 06 半加器 ----------
fig, ax = plt.subplots(figsize=(7.6, 4.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
box(ax, 0.4, 3.6, 1.5, 0.9, "A", fc="#fff3dc")
box(ax, 0.4, 1.5, 1.5, 0.9, "B", fc="#fff3dc")
box(ax, 3.6, 3.5, 2.2, 1.1, "异或门 XOR", fc="#e6f4ea")
box(ax, 3.6, 1.4, 2.2, 1.1, "与门 AND", fc="#e6f4ea")
box(ax, 7.0, 3.5, 2.4, 1.1, "和 Sum\n$A \\oplus B$", fc="#eef4fb")
box(ax, 7.0, 1.4, 2.4, 1.1, "进位 Carry\n$A \\cdot B$", fc="#eef4fb")
arrow(ax, (1.9, 4.05), (3.6, 4.05))
arrow(ax, (1.9, 1.95), (3.6, 4.35))
arrow(ax, (1.9, 4.05), (3.6, 2.25))
arrow(ax, (1.9, 1.95), (3.6, 1.95))
arrow(ax, (5.8, 4.05), (7.0, 4.05))
arrow(ax, (5.8, 1.95), (7.0, 1.95))
ax.text(5.0, 5.5, "半加器：两个输入位相加，得到和与进位",
        ha="center", fontsize=12)
save(fig, "lec06_fig1_half_adder")

# ---------- 07 磁盘盘片 ----------
fig, ax = plt.subplots(figsize=(6.4, 6.0))
ax.set_xlim(-1.35, 1.35)
ax.set_ylim(-1.35, 1.45)
ax.set_aspect("equal")
ax.axis("off")
radii = [0.35, 0.55, 0.75, 0.95, 1.12]
for r in radii:
    ax.add_patch(Circle((0, 0), r, fill=False, edgecolor="#33475b", linewidth=1.2))
ax.add_patch(Circle((0, 0), 0.12, facecolor="#33475b"))
for k in range(8):
    ang = k * np.pi / 4
    ax.plot([0.35 * np.cos(ang), 1.12 * np.cos(ang)],
            [0.35 * np.sin(ang), 1.12 * np.sin(ang)],
            color="#9aa7b4", linewidth=0.9)
# 高亮一条磁道上的一个扇区（环形扇面）
th1, th2 = 0.0, np.pi / 4
ax.add_patch(Wedge((0, 0), 1.12, np.degrees(th1), np.degrees(th2),
                   width=1.12 - 0.95, facecolor="#c0392b", alpha=0.55,
                   edgecolor="#c0392b", linewidth=1.5))
ax.add_patch(FancyBboxPatch((0.20, 1.00), 0.62, 0.16, boxstyle="round,pad=0.02",
                            linewidth=1.3, edgecolor="#33475b", facecolor="#fff3dc"))
ax.text(0.51, 1.08, "读写头", ha="center", va="center", fontsize=10)
ax.annotate("磁道：同心圆", xy=(-0.95, 0.15), xytext=(-1.3, 0.55), fontsize=9,
            arrowprops=dict(arrowstyle="->", linewidth=1.0))
ax.annotate("扇区：磁道被切成的一段", xy=(0.80, 0.55), xytext=(0.30, 1.32), fontsize=9,
            arrowprops=dict(arrowstyle="->", linewidth=1.0))
ax.set_title("磁盘盘片俯视：磁道、扇区与读写头", fontsize=12)
save(fig, "lec07_fig1_disk")

# ---------- 08 位深与颜色数 ----------
fig, ax = plt.subplots(figsize=(7.0, 4.2))
depths = [1, 2, 4, 8, 16, 24, 32]
counts = [2 ** d for d in depths]
labels = ["1 位\n黑白", "2 位", "4 位", "8 位\n灰度", "16 位", "24 位\n真彩色", "32 位"]
bars = ax.bar(labels, counts, color=["#c5dcef", "#9ec5e8", "#6fa8dc", "#4b8bd0",
                                     "#2f73c0", "#1f5fa8", "#17457a"])
ax.set_yscale("log")
ax.set_ylabel("可表示的颜色数（对数轴）")
ax.set_xlabel("位深")
ax.set_title("位深每加 1 位，可表示的颜色数翻一倍")
ax.grid(axis="y", alpha=0.25)
for b, v, d in zip(bars, counts, depths):
    ax.text(b.get_x() + b.get_width() / 2, v * 1.4, f"2^{d}", ha="center",
            va="bottom", fontsize=9)
save(fig, "lec08_fig1_bitdepth")

print(f"runtime={time.perf_counter() - T0:.2f}s")
