# =====================================================================
# lec22-04 生成第 22 讲的三张图
#   figures/lec22_fig1_fit      ：散点、拟合线、残差
#   figures/lec22_fig2_bands    ：均值 CI 带与预测 PI 带
#   figures/lec22_fig3_r2       ：SST = SSR + SSE
# 规模纪律：三张图，目标 < 6 秒。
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


x = np.arange(1, 9, dtype=float)
y = np.array([2.0, 4.8, 5.2, 8.6, 9.0, 13.0, 13.2, 16.8])
n = len(x)
xbar = x.mean()
sxx = ((x - xbar) ** 2).sum()
b1 = ((x - xbar) * (y - y.mean())).sum() / sxx
b0 = y.mean() - b1 * xbar
yhat = b0 + b1 * x
resid = y - yhat
s = math.sqrt((resid ** 2).sum() / (n - 2))

# ---------------------------------------------------------------- 图 1
fig, ax = plt.subplots(figsize=(6.2, 4.2))
ax.scatter(x, y, color="#08519c", s=30, zorder=3, label="观测")
ax.plot(x, yhat, color="#a63603", linewidth=2, label="拟合线 $\\hat y=%.3f+%.3f x$" % (b0, b1))
for xi, yi, fi in zip(x, y, yhat):
    ax.plot([xi, xi], [yi, fi], color="#777777", linewidth=0.9, linestyle=":")
ax.set_xlabel("$x$")
ax.set_ylabel("$y$")
ax.set_title("散点、拟合线与残差（竖直虚线）", fontsize=11)
ax.legend(fontsize=9, loc="upper left")
fig.tight_layout()
save(fig, "lec22_fig1_fit")

# ---------------------------------------------------------------- 图 2
xg = np.linspace(1, 10, 400)
yg = b0 + b1 * xg
h = 1 / n + (xg - xbar) ** 2 / sxx
half_ci = 2.447 * s * np.sqrt(h)
half_pi = 2.447 * s * np.sqrt(1 + h)
fig, ax = plt.subplots(figsize=(6.4, 4.2))
ax.plot(xg, yg, color="#a63603", linewidth=2, label="拟合线")
ax.fill_between(xg, yg - half_pi, yg + half_pi, color="#08519c", alpha=0.15,
                label="预测区间 $95\\%$")
ax.fill_between(xg, yg - half_ci, yg + half_ci, color="#a63603", alpha=0.30,
                label="均值置信区间 $95\\%$")
ax.scatter(x, y, color="#08519c", s=22, zorder=3)
ax.axvline(xbar, color="#666666", linestyle=":", linewidth=1)
ax.set_xlim(1, 10)
ax.set_xlabel("$x$")
ax.set_ylabel("$y$")
ax.set_title("均值置信区间窄，预测区间宽", fontsize=11)
ax.legend(fontsize=9, loc="upper left")
fig.tight_layout()
save(fig, "lec22_fig2_bands")

# ---------------------------------------------------------------- 图 3
sst = ((y - y.mean()) ** 2).sum()
ssr = ((yhat - y.mean()) ** 2).sum()
sse = (resid ** 2).sum()
fig, ax = plt.subplots(figsize=(6.2, 3.2))
ax.barh([0], [ssr], color="#08519c")
ax.barh([0], [sse], left=[ssr], color="#a63603")
ax.barh([1], [sst], color="#bdbdbd")
ax.text(ssr / 2, 0, "SSR=%.1f" % ssr, ha="center", va="center", color="white", fontsize=9)
ax.text(sst / 2, 1, "SST=%.1f" % sst, ha="center", va="center", fontsize=9)
ax.annotate("SSE=%.2f" % sse, xy=(ssr + sse / 2, 0.18),
            xytext=(ssr - 58, 0.55), fontsize=8.5,
            arrowprops=dict(arrowstyle="->", color="#a63603", lw=1))
ax.set_yticks([0, 1])
ax.set_yticklabels(["分解", "总变异"])
ax.set_ylim(-0.6, 1.6)
ax.set_xlim(0, sst * 1.05)
ax.set_xlabel("平方和")
ax.set_title("$R^2=\\mathrm{SSR}/\\mathrm{SST}=%.3f$" % (ssr / sst), fontsize=11)
fig.tight_layout()
save(fig, "lec22_fig3_r2")
