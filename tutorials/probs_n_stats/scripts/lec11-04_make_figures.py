# =====================================================================
# lec11-04 生成第 11 讲的两张图
#   figures/lec11_fig1_dice_mean ：两骰子之和的分布 + 期望 7（对称中心）
#   figures/lec11_fig2_balance   ：(a) Exp(1) 的重心；(b) 双峰混合的重心落在谷底
# 规模纪律：两张图，目标 < 10 秒。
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
ks = np.arange(2, 13)
pmf = np.array([(6 - abs(7 - k)) / 36 for k in ks])
fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.bar(ks, pmf, color="#9ecae1", edgecolor="#08519c", width=0.72)
ax.axvline(7, color="#a63603", linewidth=1.8, linestyle="--")
ax.annotate("$E[X]=7$", xy=(7, 0.17), xytext=(8.1, 0.17),
            color="#a63603", fontsize=11,
            arrowprops=dict(arrowstyle="->", color="#a63603"))
ax.set_xlabel("两枚骰子之和 $x$")
ax.set_ylabel("$P(X=x)$")
ax.set_xticks(ks)
ax.set_ylim(0, 0.19)
ax.set_title("期望是分布的平衡点：左右两侧的\"力矩\"相等", fontsize=11)
fig.tight_layout()
save(fig, "lec11_fig1_dice_mean")

# ---------------------------------------------------------------- 图 2
fig, axes = plt.subplots(1, 2, figsize=(11.0, 3.9))

# (a) Exp(1)
t = np.linspace(0, 5, 801)
fa = np.exp(-t)
axes[0].plot(t, fa, color="#08519c", linewidth=2)
axes[0].fill_between(t, fa, color="#9ecae1", alpha=0.6)
axes[0].axvline(1.0, color="#a63603", linewidth=1.8, linestyle="--")
axes[0].annotate("$E[X]=1$", xy=(1.0, 0.55), xytext=(1.9, 0.65),
                 color="#a63603", fontsize=11,
                 arrowprops=dict(arrowstyle="->", color="#a63603"))
axes[0].annotate("峰值在 $x=0$", xy=(0.02, 1.0), xytext=(1.55, 0.86),
                 fontsize=9, color="#333333")
axes[0].set_xlabel("x")
axes[0].set_ylabel("$f(x)$")
axes[0].set_title("(a) $\\mathrm{Exp}(1)$：期望在 1，峰值在 0", fontsize=10)

# (b) 双峰混合：0.5*N(-2,0.5^2) + 0.5*N(2,0.5^2)
x = np.linspace(-4, 4, 1201)
s = 0.5
fb = 0.5 * np.exp(-(x + 2) ** 2 / (2 * s ** 2)) / (s * math.sqrt(2 * math.pi)) \
   + 0.5 * np.exp(-(x - 2) ** 2 / (2 * s ** 2)) / (s * math.sqrt(2 * math.pi))
axes[1].plot(x, fb, color="#08519c", linewidth=2)
axes[1].fill_between(x, fb, color="#9ecae1", alpha=0.6)
axes[1].axvline(0.0, color="#a63603", linewidth=1.8, linestyle="--")
axes[1].annotate("$E[X]=0$", xy=(0.0, 0.05), xytext=(0.5, 0.55),
                 color="#a63603", fontsize=11,
                 arrowprops=dict(arrowstyle="->", color="#a63603"))
axes[1].set_xlabel("x")
axes[1].set_ylabel("$f(x)$")
axes[1].set_title("(b) 双峰混合：期望落在密度几乎为 0 的谷底", fontsize=10)

fig.suptitle("期望是\"按概率加权的重心\"，不是\"最可能的值\"", fontsize=12)
fig.tight_layout()
save(fig, "lec11_fig2_balance")
