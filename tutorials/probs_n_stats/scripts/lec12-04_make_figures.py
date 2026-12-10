# =====================================================================
# lec12-04 生成第 12 讲的两张图
#   figures/lec12_fig1_same_mean_diff_var ：同均值、不同方差的三条正态密度
#   figures/lec12_fig2_chebyshev_vs_normal：切比雪夫下界 vs 正态精确值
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


def phi(z):
    return 0.5 * (1 + np.vectorize(math.erf)(z / math.sqrt(2)))


# ---------------------------------------------------------------- 图 1
x = np.linspace(-6, 6, 1201)
fig, ax = plt.subplots(figsize=(6.6, 4.0))
for s, c, lab in [(0.5, "#08519c", r"$\sigma=0.5,\ \mathrm{Var}=0.25$"),
                  (1.0, "#2ca25f", r"$\sigma=1,\ \mathrm{Var}=1$"),
                  (2.0, "#a63603", r"$\sigma=2,\ \mathrm{Var}=4$")]:
    ax.plot(x, np.exp(-x ** 2 / (2 * s ** 2)) / (s * math.sqrt(2 * math.pi)),
            color=c, linewidth=2, label=lab)
ax.axvline(0, color="gray", linewidth=1.0, linestyle="--")
ax.set_xlim(-6, 6)
ax.set_ylim(0, 0.85)
ax.set_xlabel("x")
ax.set_ylabel("$f(x)$")
ax.set_title("期望都是 0，方差不同：曲线越宽，方差越大", fontsize=11)
ax.legend(loc="upper left", fontsize=9)
fig.tight_layout()
save(fig, "lec12_fig1_same_mean_diff_var")

# ---------------------------------------------------------------- 图 2
k = np.linspace(1.0, 5.0, 401)
cheb = 1 - 1 / (k ** 2)
normal = 2 * phi(k) - 1
fig, ax = plt.subplots(figsize=(6.6, 4.0))
ax.plot(k, cheb, color="#a63603", linewidth=2, label=r"切比雪夫下界 $1-1/k^2$")
ax.plot(k, normal, color="#08519c", linewidth=2, label=r"正态精确值 $2\Phi(k)-1$")
ax.axvline(3.0, color="gray", linewidth=1.0, linestyle="--")
ax.annotate("k=3：0.889 vs 0.997", xy=(3.0, 0.94), xytext=(3.2, 0.70),
            fontsize=10, arrowprops=dict(arrowstyle="->", color="gray"))
ax.set_xlim(1, 5)
ax.set_ylim(0, 1.02)
ax.set_xlabel("$k$（几个标准差）")
ax.set_ylabel(r"$P(|X-\mu| < k\sigma)$")
ax.set_title("同一个 k，切比雪夫只给最坏情形下界", fontsize=11)
ax.legend(loc="lower right", fontsize=9)
fig.tight_layout()
save(fig, "lec12_fig2_chebyshev_vs_normal")
