# =====================================================================
# lec15-04 生成第 15 讲的两张图
#   figures/lec15_fig1_chi2 ：chi2 密度随自由度变化
#   figures/lec15_fig2_t    ：t 密度与标准正态的尾部对比
# 规模纪律：两张图，目标 < 8 秒。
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


def chi2_pdf(x, k):
    out = np.zeros_like(x)
    m = x > 0
    out[m] = x[m] ** (k / 2 - 1) * np.exp(-x[m] / 2) / (2 ** (k / 2) * math.gamma(k / 2))
    return out


def t_pdf(x, df):
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    return c * (1 + x ** 2 / df) ** (-(df + 1) / 2)


# ---------------------------------------------------------------- 图 1
x = np.linspace(0.02, 25, 2001)
fig, ax = plt.subplots(figsize=(6.4, 4.0))
for k, c in [(1, "#08519c"), (2, "#2ca25f"), (5, "#d95f0e"), (10, "#a63603")]:
    ax.plot(x, chi2_pdf(x, k), color=c, linewidth=2, label="$\\chi^2(%d)$" % k)
ax.set_xlim(0, 25)
ax.set_ylim(0, 0.55)
ax.set_xlabel("x")
ax.set_ylabel("密度")
ax.set_title("卡方分布：自由度越大，峰越右移、越对称", fontsize=11)
ax.legend(fontsize=9)
fig.tight_layout()
save(fig, "lec15_fig1_chi2")

# ---------------------------------------------------------------- 图 2
x = np.linspace(-5, 5, 2001)
fig, ax = plt.subplots(figsize=(6.4, 4.0))
for df, c in [(1, "#08519c"), (5, "#d95f0e"), (30, "#2ca25f")]:
    ax.plot(x, t_pdf(x, df), color=c, linewidth=2, label="$t(%d)$" % df)
ax.plot(x, np.exp(-x ** 2 / 2) / math.sqrt(2 * math.pi),
        color="black", linewidth=1.5, linestyle="--", label="$N(0,1)$")
ax.set_xlim(-5, 5)
ax.set_ylim(0, 0.42)
ax.set_xlabel("t")
ax.set_ylabel("密度")
ax.set_title("t 分布：自由度越小，尾部越厚；df=30 已接近正态", fontsize=11)
ax.legend(fontsize=9)
fig.tight_layout()
save(fig, "lec15_fig2_t")
