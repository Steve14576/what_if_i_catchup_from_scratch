# =====================================================================
# lec17-04 生成第 17 讲的两张图
#   figures/lec17_fig1_unbiased_spread：三个无偏估计的抽样分布（n=10）
#   figures/lec17_fig2_mse_uniform   ：均匀分布的 MLE vs MOM，MSE 随 n
# 规模纪律：两张图，目标 < 10 秒。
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

rng = np.random.default_rng(seed=20261217)
R = 200000
n = 10


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".svg"), bbox_inches="tight")
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("  [OK] %s.svg / .png" % name)


# ---------------------------------------------------------------- 图 1
x = rng.normal(0.0, 1.0, (R, n))
xbar = x.mean(axis=1)
x1 = x[:, 0]
mix = (xbar + x1) / 2

fig, ax = plt.subplots(figsize=(6.6, 4.0))
for data, lab, c in [(x1, r"$X_1$：方差 1", "#a63603"),
                     (mix, r"$(\bar{X}+X_1)/2$：方差 0.325", "#2ca25f"),
                     (xbar, r"$\bar{X}$：方差 0.1", "#08519c")]:
    ax.hist(data, bins=120, range=(-4, 4), density=True,
            histtype="step", linewidth=1.8, color=c, label=lab)
ax.set_xlim(-4, 4)
ax.set_xlabel("估计值")
ax.set_ylabel("密度")
ax.set_title("三个无偏估计（$n=10$）：中心相同，宽度不同", fontsize=11)
ax.legend(fontsize=9)
fig.tight_layout()
save(fig, "lec17_fig1_unbiased_spread")

# ---------------------------------------------------------------- 图 2
ns = np.arange(2, 41)
mse_mle = 2 / ((ns + 1) * (ns + 2))
mse_mom = 1 / (3 * ns)
fig, ax = plt.subplots(figsize=(6.6, 4.0))
ax.plot(ns, mse_mle, color="#08519c", linewidth=2, label="MLE（有偏）")
ax.plot(ns, mse_mom, color="#a63603", linewidth=2, label="矩估计（无偏）")
ax.scatter([2], [1 / 6], color="black", zorder=5)
ax.annotate("n=2 时相等", xy=(2, 1 / 6), xytext=(6, 0.14),
            fontsize=9, arrowprops=dict(arrowstyle="->", color="black"))
ax.set_xlabel("样本量 $n$")
ax.set_ylabel("MSE")
ax.set_title("均匀 $U(0,\\theta)$：有偏的 MLE 在 $n>2$ 时 MSE 更小", fontsize=10)
ax.legend(fontsize=9)
fig.tight_layout()
save(fig, "lec17_fig2_mse_uniform")
