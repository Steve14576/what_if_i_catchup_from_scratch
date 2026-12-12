# =====================================================================
# lec07-04 生成第 07 讲的三张图
#   figures/lec07_fig1_params ：mu 平移与 sigma 缩放
#   figures/lec07_fig2_std    ：标准化前后（X 与 Z）
#   figures/lec07_fig3_3sigma ：3 sigma 法则的三层面积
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


def norm_pdf(x, mu, sigma):
    return np.exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * math.sqrt(2 * math.pi))


# ---------------------------------------------------------------- 图 1
fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.2))
x = np.linspace(-6, 6, 601)
for mu, c in [(-2, "#08519c"), (0, "#d95f0e"), (2, "#2ca25f")]:
    axes[0].plot(x, norm_pdf(x, mu, 1), color=c, linewidth=2,
                 label="$\\mu=%d$" % mu)
axes[0].set_title("$\\sigma=1$：改变 $\\mu$", fontsize=10)
axes[0].legend(fontsize=8)

x2 = np.linspace(-4, 4, 601)
for sig, c in [(0.5, "#08519c"), (1, "#d95f0e"), (2, "#2ca25f")]:
    axes[1].plot(x2, norm_pdf(x2, 0, sig), color=c, linewidth=2,
                 label="$\\sigma=%.1f$" % sig)
axes[1].set_title("$\\mu=0$：改变 $\\sigma$", fontsize=10)
axes[1].legend(fontsize=8)
for ax in axes:
    ax.set_xlabel("$x$")
    ax.set_ylabel("$f(x)$")
    ax.set_ylim(0, 0.9)
fig.tight_layout()
save(fig, "lec07_fig1_params")

# ---------------------------------------------------------------- 图 2
fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.2))
x = np.linspace(-1, 11, 601)
axes[0].plot(x, norm_pdf(x, 5, 2), color="#08519c", linewidth=2)
axes[0].axvline(5, color="#999999", linestyle=":")
axes[0].axvline(8, color="#a63603", linestyle="--")
axes[0].annotate("$x=8$", xy=(8, 0.02), xytext=(8.6, 0.10),
                 fontsize=9, color="#a63603")
axes[0].set_title("$X\\sim N(5,2^2)$", fontsize=10)
axes[0].set_xlabel("$x$")
axes[0].set_ylabel("密度")

z = np.linspace(-3.5, 3.5, 601)
axes[1].plot(z, norm_pdf(z, 0, 1), color="#2ca25f", linewidth=2)
axes[1].axvline(0, color="#999999", linestyle=":")
axes[1].axvline(1.5, color="#a63603", linestyle="--")
axes[1].annotate("$z=1.5$", xy=(1.5, 0.02), xytext=(1.8, 0.14),
                 fontsize=9, color="#a63603")
axes[1].set_title("$Z=(X-5)/2\\sim N(0,1)$", fontsize=10)
axes[1].set_xlabel("$z$")
axes[1].set_ylabel("密度")
fig.tight_layout()
save(fig, "lec07_fig2_std")

# ---------------------------------------------------------------- 图 3
fig, ax = plt.subplots(figsize=(6.6, 3.8))
z = np.linspace(-4, 4, 801)
f = norm_pdf(z, 0, 1)
ax.plot(z, f, color="#333333", linewidth=1.8)
for k, c, a in [(3, "#c6dbef", 0.9), (2, "#6baed6", 0.6), (1, "#2171b5", 0.5)]:
    m = np.abs(z) <= k
    ax.fill_between(z[m], f[m], color=c, alpha=a, label="$\\pm %d\\sigma$" % k)
ax.set_xlim(-4, 4)
ax.set_ylim(0, 0.45)
ax.set_xlabel("$z$")
ax.set_ylabel("$\\phi(z)$")
ax.set_title("正态的 3 sigma 面积：68.27% / 95.45% / 99.73%", fontsize=10)
ax.legend(fontsize=8, loc="upper right")
fig.tight_layout()
save(fig, "lec07_fig3_3sigma")
