# =====================================================================
# lec06-04 生成第 06 讲的三张图
#   figures/lec06_fig1_area   ：密度曲线下的面积 = 区间概率
#   figures/lec06_fig2_unif   ：U(2,5) 的密度与分布函数
#   figures/lec06_fig3_exp    ：Exp(λ) 随 λ 的变化
# 规模纪律：三张图，目标 < 4 秒。
# 输出：SVG + PNG。图内 mathtext 不用 \le/\ge；中文写在 $...$ 之外。
# =====================================================================
import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "figures")
os.makedirs(OUT, exist_ok=True)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".svg"), bbox_inches="tight")
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("  [OK] %s.svg / .png" % name)


# ---------------------------------------------------------------- 图 1
x = np.linspace(0, 1, 601)
f = 6 * x * (1 - x)
fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.plot(x, f, color="#08519c", linewidth=2)
m = (x >= 0.3) & (x <= 0.7)
ax.fill_between(x[m], f[m], color="#08519c", alpha=0.25)
ax.axvline(0.5, color="#a63603", linestyle="--", linewidth=1.2)
ax.annotate("面积 = $P(0.3<X<0.7)$", xy=(0.5, 0.9), xytext=(0.62, 1.15),
            fontsize=9, color="#08519c",
            arrowprops=dict(arrowstyle="->", color="#08519c"))
ax.annotate("单点 $x_0$：宽度为 0，\n概率为 0", xy=(0.5, 0.4), xytext=(0.58, 0.25),
            fontsize=9, color="#a63603",
            arrowprops=dict(arrowstyle="->", color="#a63603"))
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.65)
ax.set_xlabel("$x$")
ax.set_ylabel("$f(x)$")
ax.set_title("连续型：概率是密度曲线下的面积", fontsize=10)
fig.tight_layout()
save(fig, "lec06_fig1_area")

# ---------------------------------------------------------------- 图 2
fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.2))
xs = np.linspace(1, 6, 401)
axes[0].plot(xs, np.where((xs > 2) & (xs < 5), 1 / 3, 0),
             color="#08519c", linewidth=2)
axes[0].set_xlim(1, 6)
axes[0].set_ylim(0, 0.45)
axes[0].set_xlabel("$x$")
axes[0].set_ylabel("$f(x)$")
axes[0].set_title("$U(2,5)$ 的密度", fontsize=10)

axes[1].plot([1, 2, 2, 5, 5, 6], [0, 0, 0, 1, 1, 1],
             color="#a63603", linewidth=2)
axes[1].set_xlim(1, 6)
axes[1].set_ylim(-0.02, 1.05)
axes[1].set_xlabel("$x$")
axes[1].set_ylabel("$F(x)$")
axes[1].set_title("$U(2,5)$ 的分布函数", fontsize=10)
fig.tight_layout()
save(fig, "lec06_fig2_unif")

# ---------------------------------------------------------------- 图 3
fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.2))
xs = np.linspace(0, 8, 601)
for lam, c in [(0.5, "#08519c"), (1, "#d95f0e"), (2, "#2ca25f")]:
    axes[0].plot(xs, lam * np.exp(-lam * xs), color=c, linewidth=2,
                 label="$\\lambda=%.1f$" % lam)
    axes[1].plot(xs, 1 - np.exp(-lam * xs), color=c, linewidth=2,
                 label="$\\lambda=%.1f$" % lam)
axes[0].set_title("指数分布的密度", fontsize=10)
axes[1].set_title("指数分布的分布函数", fontsize=10)
for ax in axes:
    ax.set_xlabel("$x$")
    ax.set_xlim(0, 8)
    ax.legend(fontsize=8)
axes[0].set_ylabel("$f(x)$")
axes[1].set_ylabel("$F(x)$")
fig.tight_layout()
save(fig, "lec06_fig3_exp")
