# 规模纪律：三张示意图，目标 < 10 秒。无头 Agg，GBK 控制台只打印 ASCII。
# 第 03 讲（存储层次与外设）的配图，输出到 figures/，命名 lec03_fig{M}_{描述}：
#   fig1 存储金字塔（越往上越快越小越贵）
#   fig2 各级存储访问延迟（对数轴）
#   fig3 缓存命中率与平均访问时间
import os
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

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


# ---------- fig1 存储金字塔 ----------
fig, ax = plt.subplots(figsize=(7.4, 5.0))
levels = ["寄存器", "L1 缓存", "L2 缓存", "L3 缓存", "主存", "SSD / 硬盘", "云存储"]
widths = [0.18, 0.26, 0.36, 0.48, 0.62, 0.80, 1.00]
colors = ["#1f5fa8", "#2f73c0", "#4b8bd0", "#6fa8dc", "#9ec5e8", "#c5dcef", "#e3eef8"]
ys = [6.4 - i * 0.95 for i in range(len(levels))]
for y, name, w, c in zip(ys, levels, widths, colors):
    ax.barh(y, w, height=0.72, left=-w / 2, color=c, edgecolor="#33475b", linewidth=1.2)
    ax.text(0, y, name, ha="center", va="center", fontsize=11)
ax.set_xlim(-0.62, 0.62)
ax.set_ylim(-0.3, 7.1)
ax.set_yticks([])
ax.set_xticks([])
ax.set_title("存储金字塔：越往上越快、越小、越贵；越往下越慢、越大、越便宜")
ax.text(0, 7.0, "快 / 小 / 贵", ha="center", fontsize=10, color="#1f5fa8")
ax.text(0, -0.2, "慢 / 大 / 便宜", ha="center", fontsize=10, color="#33475b")
for side in ("left", "right", "top", "bottom"):
    ax.spines[side].set_visible(False)
save(fig, "lec03_fig1_pyramid")

# ---------- fig2 各级存储访问延迟（对数轴） ----------
fig, ax = plt.subplots(figsize=(8.0, 4.4))
names = ["寄存器", "L1", "L2", "L3", "主存", "NVMe\nSSD", "SATA\nSSD", "机械\n硬盘"]
lat = [0.5, 1.0, 4.0, 20.0, 100.0, 60_000.0, 150_000.0, 8_000_000.0]
bars = ax.bar(names, lat, color=["#1f5fa8", "#2f73c0", "#4b8bd0", "#6fa8dc",
                                 "#9ec5e8", "#c5dcef", "#d8e6f3", "#e3eef8"])
ax.set_yscale("log")
ax.set_ylabel("访问延迟（纳秒，对数轴）")
ax.set_title("各级存储的访问延迟：每往下一层，量级就跳一次")
ax.grid(axis="y", alpha=0.25)
for b, v in zip(bars, lat):
    label = f"{v:,.0f}" if v >= 10 else f"{v:g}"
    ax.text(b.get_x() + b.get_width() / 2, v * 1.4, label, ha="center",
            va="bottom", fontsize=9)
save(fig, "lec03_fig2_latency")

# ---------- fig3 命中率与平均访问时间 ----------
fig, ax = plt.subplots(figsize=(7.2, 4.2))
hit = [i / 100 for i in range(0, 101)]
t_cache, t_mem = 1.0, 100.0
avg = [h * t_cache + (1 - h) * t_mem for h in hit]
ax.plot(hit, avg, linewidth=2.2, color="#1f5fa8")
ax.axhline(t_mem, linestyle="--", color="#888888", linewidth=1.2)
ax.text(0.02, t_mem * 1.06, "只访问主存：100 ns", fontsize=9, color="#666666")
ax.set_xlabel("缓存命中率")
ax.set_ylabel("平均访问时间（ns）")
ax.set_title("命中率越高，平均访问时间越接近缓存速度")
ax.grid(alpha=0.25)
for h in (0.9, 0.99):
    v = h * t_cache + (1 - h) * t_mem
    ax.plot([h], [v], "o", color="#c0392b")
    ax.text(h, v * 1.25, f"{h:.0%} -> {v:.1f} ns", fontsize=9, color="#c0392b")
save(fig, "lec03_fig3_hit_rate")

print(f"runtime={time.perf_counter() - T0:.2f}s")
