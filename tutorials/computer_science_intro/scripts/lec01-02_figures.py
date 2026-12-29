# 规模纪律：一张示意图，目标 < 5 秒。无头 Agg，GBK 控制台只打印 ASCII。
# 第 01 讲补图：顺序查找与二分查找的比较次数随数据规模的变化（最坏情况）。
import os
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

T0 = time.perf_counter()
os.makedirs("figures", exist_ok=True)

ns = [8, 16, 32, 64, 128, 256, 512, 1024]
seq = [n for n in ns]
binary = [int(np.ceil(np.log2(n))) for n in ns]

fig, ax = plt.subplots(figsize=(7.4, 4.4))
ax.plot(ns, seq, marker="o", linewidth=2.2, color="#c0392b", label="顺序查找（最坏比较 n 次）")
ax.plot(ns, binary, marker="s", linewidth=2.2, color="#1f5fa8",
        label="二分查找（最坏比较 $\\lceil\\log_2 n\\rceil$ 次）")
ax.set_xscale("log", base=2)
ax.set_yscale("log", base=2)
ax.set_xlabel("有序数据的个数 n（对数轴）")
ax.set_ylabel("最坏情况下的比较次数（对数轴）")
ax.set_title("规模越大，两种算法的差距越大")
ax.grid(alpha=0.25, which="both")
ax.legend(loc="upper left", fontsize=10)

for n, s, b in zip(ns, seq, binary):
    if n in (8, 1024):
        ax.annotate(f"n={n}: {s} 次", xy=(n, s), xytext=(n * 1.1, s * 1.35),
                    fontsize=9, color="#c0392b")
        ax.annotate(f"n={n}: {b} 次", xy=(n, b), xytext=(n * 0.75, b * 0.62),
                    fontsize=9, color="#1f5fa8")

fig.savefig("figures/lec01_fig1_search_cost.svg", bbox_inches="tight")
fig.savefig("figures/lec01_fig1_search_cost.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("[OK] figures/lec01_fig1_search_cost.svg / .png")
print("check -> " + str(seq[0] == 8 and binary[-1] == 10))
print(f"runtime={time.perf_counter() - T0:.2f}s")
