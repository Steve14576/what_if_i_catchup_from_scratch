# =====================================================================
# lec19-04 生成第 19 讲的两张图
#   figures/lec19_fig1_alpha_beta：H0 与 H1、临界值、alpha 与 beta 面积
#   figures/lec19_fig2_pvalue    ：双侧 p 值的尾部面积（z=2.0）
# 规模纪律：两张图，目标 < 6 秒。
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


def norm_pdf(x, mu, sd):
    return np.exp(-0.5 * ((x - mu) / sd) ** 2) / (sd * math.sqrt(2 * math.pi))


# ---------------------------------------------------------------- 图 1
mu0, mu1, se = 1000.0, 1010.0, 10.0
crit = mu0 + 1.96 * se
x = np.linspace(960, 1050, 2001)
y0, y1 = norm_pdf(x, mu0, se), norm_pdf(x, mu1, se)

fig, ax = plt.subplots(figsize=(6.6, 4.2))
ax.plot(x, y0, color="#08519c", linewidth=2, label="$H_0:\\ \\mu=1000$")
ax.plot(x, y1, color="#a63603", linewidth=2, label="$H_1:\\ \\mu=1010$")
ax.axvline(crit, color="black", linestyle="--", linewidth=1.2)
xr = x[x >= crit]
ax.fill_between(xr, norm_pdf(xr, mu0, se), color="#08519c", alpha=0.25)
xl = x[x <= crit]
ax.fill_between(xl, norm_pdf(xl, mu1, se), color="#a63603", alpha=0.25)
ax.annotate("$\\alpha$", xy=(crit + 8, 0.006), color="#08519c", fontsize=13)
ax.annotate("$\\beta$", xy=(crit - 12, 0.012), color="#a63603", fontsize=13)
ax.annotate("临界值 1019.6", xy=(crit, 0.037), xytext=(1024, 0.036),
            fontsize=9, arrowprops=dict(arrowstyle="->", color="black"))
ax.set_xlabel("样本均值 $\\bar x$")
ax.set_ylabel("密度")
ax.set_title("两类错误：$\\alpha$ 是 $H_0$ 的右尾，$\\beta$ 是 $H_1$ 的左尾", fontsize=10)
ax.legend(fontsize=9, loc="upper left")
fig.tight_layout()
save(fig, "lec19_fig1_alpha_beta")

# ---------------------------------------------------------------- 图 2
x = np.linspace(-4, 4, 2001)
y = norm_pdf(x, 0.0, 1.0)
fig, ax = plt.subplots(figsize=(6.6, 4.0))
ax.plot(x, y, color="#08519c", linewidth=2)
xr = x[x >= 2.0]
ax.fill_between(xr, norm_pdf(xr, 0, 1), color="#a63603", alpha=0.35)
xl = x[x <= -2.0]
ax.fill_between(xl, norm_pdf(xl, 0, 1), color="#a63603", alpha=0.35)
ax.axvline(2.0, color="black", linestyle="--", linewidth=1)
ax.axvline(-2.0, color="black", linestyle="--", linewidth=1)
ax.annotate("右尾面积 0.0228", xy=(2.6, 0.03), fontsize=9)
ax.annotate("左尾面积 0.0228", xy=(-3.9, 0.03), fontsize=9)
ax.set_xlabel("$z$")
ax.set_ylabel("密度")
ax.set_title("双侧 $p$ 值：$z=2.0$ 时 $p=0.0455$", fontsize=11)
fig.tight_layout()
save(fig, "lec19_fig2_pvalue")
