# =====================================================================
# lec13-04 生成第 13 讲的三面板散点图
#   figures/lec13_fig1_scatter_three ：正相关 / 负相关 / 不相关但依赖
# 规模纪律：一张图（三面板），目标 < 10 秒。
# 输出：SVG + PNG。图内 mathtext 不用 \le/\ge；中文写在 $...$ 之外。
# =====================================================================
import os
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

rng = np.random.default_rng(seed=20261213)
n = 400
x = rng.uniform(-1.0, 1.0, n)

cases = [
    (x, 0.8 * x + rng.normal(0.0, 0.35, n), "(a) 正相关"),
    (x, -0.8 * x + rng.normal(0.0, 0.35, n), "(b) 负相关"),
    (x, x ** 2 + rng.normal(0.0, 0.05, n), "(c) 不相关，但明显依赖"),
]

fig, axes = plt.subplots(1, 3, figsize=(12.0, 4.0))
for ax, (xx, yy, title) in zip(axes, cases):
    rho = np.corrcoef(xx, yy)[0, 1]
    ax.scatter(xx, yy, s=12, alpha=0.6, color="#08519c")
    ax.set_xlim(-1.1, 1.1)
    ax.set_ylim(-1.1, 1.3)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("%s\n$\\rho$ = %.2f" % (title, rho), fontsize=10)

fig.suptitle("相关系数只度量线性趋势：第三幅的 $\\rho$ 接近 0，却明显依赖", fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "lec13_fig1_scatter_three.svg"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "lec13_fig1_scatter_three.png"), dpi=160, bbox_inches="tight")
plt.close(fig)
print("  [OK] lec13_fig1_scatter_three.svg / .png")
