# =====================================================================
# lec14-04 生成第 14 讲的两张图
#   figures/lec14_fig1_mean_narrowing ：Exp(1) 样本均值在 n=1/10/100 的分布
#   figures/lec14_fig2_clt_three      ：三种原始分布的标准化和 vs N(0,1)
# 规模纪律：两张图，目标 < 12 秒。
# 输出：SVG + PNG。图内 mathtext 不用 \le/\ge；中文写在 $...$ 之外。
# =====================================================================
import os
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "figures")
os.makedirs(OUT, exist_ok=True)

rng = np.random.default_rng(seed=20261214)
R = 20000


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".svg"), bbox_inches="tight")
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("  [OK] %s.svg / .png" % name)


# ---------------------------------------------------------------- 图 1
fig, axes = plt.subplots(1, 3, figsize=(12.0, 3.9))
for ax, n in zip(axes, [1, 10, 100]):
    means = rng.exponential(1.0, (R, n)).mean(axis=1)
    sd = 1 / math.sqrt(n)
    ax.hist(means, bins=70, density=True, color="#9ecae1",
            edgecolor="#08519c", alpha=0.75)
    grid = np.linspace(max(0.0, 1 - 4 * sd), 1 + 4 * sd, 400)
    ax.plot(grid, np.exp(-(grid - 1) ** 2 / (2 * sd ** 2)) / (sd * math.sqrt(2 * math.pi)),
            color="#a63603", linewidth=1.8)
    ax.set_xlim(0, max(2.2, 1 + 4 * sd))
    ax.set_xlabel("样本均值")
    ax.set_ylabel("密度")
    ax.set_title("n=%d，标准差 %.3f" % (n, sd), fontsize=10)

fig.suptitle("样本均值的分布随 n 收窄（红线是同均值同标准差的正态）", fontsize=12)
fig.tight_layout()
save(fig, "lec14_fig1_mean_narrowing")

# ---------------------------------------------------------------- 图 2
n = 30
fig, axes = plt.subplots(1, 3, figsize=(12.0, 3.9))
cases = [
    ("均匀 $U(0,1)$", rng.random((R, n)).sum(axis=1), 0.5, math.sqrt(1 / 12)),
    ("指数 $\\mathrm{Exp}(1)$", rng.exponential(1.0, (R, n)).sum(axis=1), 1.0, 1.0),
    ("双峰混合", (rng.normal(0, 1, (R, n))
                 + 2 * (rng.integers(0, 2, (R, n)) * 2 - 1)).sum(axis=1),
     0.0, math.sqrt(5)),
]
grid = np.linspace(-4, 4, 400)
for ax, (name, s, mu, sd) in zip(axes, cases):
    z = (s - n * mu) / (sd * math.sqrt(n))
    ax.hist(z, bins=70, density=True, color="#9ecae1",
            edgecolor="#08519c", alpha=0.75)
    ax.plot(grid, np.exp(-grid ** 2 / 2) / math.sqrt(2 * math.pi),
            color="#a63603", linewidth=1.8)
    ax.set_xlim(-4, 4)
    ax.set_xlabel("标准化和")
    ax.set_ylabel("密度")
    ax.set_title(name, fontsize=10)

fig.suptitle("原始分布形状完全不同，n=30 的标准化和都接近标准正态（红线）", fontsize=12)
fig.tight_layout()
save(fig, "lec14_fig2_clt_three")
