# =====================================================================
# lec05-04 生成第 05 讲的三张图
#   figures/lec05_fig1_binom ：B(10,0.3) 与 B(10,0.7)
#   figures/lec05_fig2_pois  ：泊松 λ=1,3,6
#   figures/lec05_fig3_hyper ：超几何 vs 二项（N=50,K=10,n=5）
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


def binom_pmf(k, n, p):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


def pois_pmf(k, lam):
    return math.exp(-lam) * lam ** k / math.factorial(k)


# ---------------------------------------------------------------- 图 1
fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.2), sharey=True)
ks = np.arange(0, 11)
for ax, p in zip(axes, [0.3, 0.7]):
    ax.bar(ks, [binom_pmf(k, 10, p) for k in ks], color="#08519c", width=0.7)
    ax.set_title("$B(10, %.1f)$" % p, fontsize=10)
    ax.set_xlabel("$k$")
    ax.set_xticks(range(0, 11, 2))
axes[0].set_ylabel("$P(X=k)$")
fig.tight_layout()
save(fig, "lec05_fig1_binom")

# ---------------------------------------------------------------- 图 2
fig, ax = plt.subplots(figsize=(6.0, 3.4))
ks = np.arange(0, 16)
for lam, c in [(1, "#08519c"), (3, "#d95f0e"), (6, "#2ca25f")]:
    ax.plot(ks, [pois_pmf(k, lam) for k in ks], marker="o", markersize=4,
            linewidth=1.8, color=c, label="$\\lambda=%d$" % lam)
ax.set_xlabel("$k$")
ax.set_ylabel("$P(X=k)$")
ax.set_title("泊松分布：$\\lambda$ 越大，峰越右移、越分散", fontsize=10)
ax.legend(fontsize=9)
fig.tight_layout()
save(fig, "lec05_fig2_pois")

# ---------------------------------------------------------------- 图 3
def hyper_pmf(k, N, K, n):
    return math.comb(K, k) * math.comb(N - K, n - k) / math.comb(N, n)


ks = np.arange(0, 6)
hy = [hyper_pmf(k, 50, 10, 5) for k in ks]
bi = [binom_pmf(k, 5, 0.2) for k in ks]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.bar(ks - 0.18, hy, width=0.36, color="#08519c", label="超几何（不放回）")
ax.bar(ks + 0.18, bi, width=0.36, color="#a63603", alpha=0.8, label="二项（放回近似）")
ax.set_xlabel("$k$")
ax.set_ylabel("概率")
ax.set_title("$N=50,\\ K=10,\\ n=5$：两者接近但不相等", fontsize=10)
ax.legend(fontsize=9)
fig.tight_layout()
save(fig, "lec05_fig3_hyper")
