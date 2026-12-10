# =====================================================================
# lec16-04 生成第 16 讲的三张似然图
#   figures/lec16_fig1_binom_lik  ：二项 p 的对数似然，峰值 0.7
#   figures/lec16_fig2_exp_lik    ：指数 lambda 的对数似然，峰值 0.5495
#   figures/lec16_fig3_uniform_lik：均匀 theta 的似然（边界解）
# 规模纪律：三张图，目标 < 8 秒。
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


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".svg"), bbox_inches="tight")
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("  [OK] %s.svg / .png" % name)


# ---------------------------------------------------------------- 图 1
p = np.linspace(0.01, 0.99, 801)
ll = 7 * np.log(p) + 3 * np.log(1 - p)
fig, ax = plt.subplots(figsize=(6.2, 3.9))
ax.plot(p, ll, color="#08519c", linewidth=2)
ax.axvline(0.7, color="#a63603", linestyle="--", linewidth=1.5)
ax.annotate("$\\hat{p}=0.7$", xy=(0.7, 7 * math.log(0.7) + 3 * math.log(0.3)),
            xytext=(0.78, -9.0), color="#a63603", fontsize=11,
            arrowprops=dict(arrowstyle="->", color="#a63603"))
ax.set_xlabel("$p$")
ax.set_ylabel("对数似然")
ax.set_title("二项 $n=10$、观察到 7 次成功：峰值在 $p=0.7$", fontsize=10)
fig.tight_layout()
save(fig, "lec16_fig1_binom_lik")

# ---------------------------------------------------------------- 图 2
xbar = 1.82
lam = np.linspace(0.15, 1.4, 801)
ll = 5 * np.log(lam) - lam * 5 * xbar
fig, ax = plt.subplots(figsize=(6.2, 3.9))
ax.plot(lam, ll, color="#2ca25f", linewidth=2)
ax.axvline(1 / xbar, color="#a63603", linestyle="--", linewidth=1.5)
ax.annotate("$\\hat{\\lambda}=1/\\bar{x}=0.549$", xy=(1 / xbar, -8.0),
            xytext=(0.72, -9.5), color="#a63603", fontsize=10,
            arrowprops=dict(arrowstyle="->", color="#a63603"))
ax.set_xlabel("$\\lambda$")
ax.set_ylabel("对数似然")
ax.set_title("指数分布、样本均值 1.82：峰值在 $1/\\bar{x}$", fontsize=10)
fig.tight_layout()
save(fig, "lec16_fig2_exp_lik")

# ---------------------------------------------------------------- 图 3
m = 1.8
th = np.linspace(0.0, 2.6, 1201)
safe = np.maximum(th, m)          # 避免对 0 求负幂
L = np.where(th >= m, safe ** (-4), 0.0)
fig, ax = plt.subplots(figsize=(6.2, 3.9))
ax.plot(th, L, color="#d95f0e", linewidth=2)
ax.axvline(m, color="#a63603", linestyle="--", linewidth=1.5)
ax.text(1.86, 0.14, "MLE\n$\\hat{\\theta}=\\max x_i=1.8$",
        color="#a63603", fontsize=9)
ax.annotate("矩估计 1.4：似然为 0\n（样本超出了 $\\theta$ 的范围）",
            xy=(1.4, 0.0), xytext=(0.15, 0.10), fontsize=9, color="#333333",
            arrowprops=dict(arrowstyle="->", color="#333333"))
ax.set_xlim(0, 2.6)
ax.set_ylim(0, 0.30)
ax.set_xlabel("$\\theta$")
ax.set_ylabel("似然 $L(\\theta)$")
ax.set_title("均匀 $U(0,\\theta)$：最大值在可行域的边界", fontsize=10)
fig.tight_layout()
save(fig, "lec16_fig3_uniform_lik")
