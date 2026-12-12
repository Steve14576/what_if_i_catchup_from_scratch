# =====================================================================
# lec08-04 生成第 08 讲的两张图
#   figures/lec08_fig1_stretch ：Y=2X 时区间拉长、密度压低
#   figures/lec08_fig2_square  ：Y=X^2 的两支折叠到同一个 y
# 规模纪律：两张图，目标 < 3 秒。
# 输出：SVG + PNG。图内 mathtext 不用 \le/\ge；中文写在 $...$ 之外。
# =====================================================================
import os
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
fig, axes = plt.subplots(1, 2, figsize=(7.8, 3.2), sharey=True)
x = np.linspace(0, 1, 401)
axes[0].plot(x, np.ones_like(x), color="#08519c", linewidth=2)
m = (x >= 0.4) & (x <= 0.5)
axes[0].fill_between(x[m], 1, color="#08519c", alpha=0.3)
axes[0].set_title("$X\\sim U(0,1)$：$f_X=1$", fontsize=10)
axes[0].set_xlim(0, 2)
axes[0].set_ylim(0, 1.25)
axes[0].set_xlabel("$x$")
axes[0].set_ylabel("密度")

y = np.linspace(0, 2, 401)
axes[1].plot(y, np.full_like(y, 0.5), color="#a63603", linewidth=2)
m2 = (y >= 0.8) & (y <= 1.0)
axes[1].fill_between(y[m2], 0.5, color="#a63603", alpha=0.3)
axes[1].annotate("宽度翻倍，高度减半", xy=(1.0, 0.5), xytext=(1.1, 0.85),
                 fontsize=9, color="#a63603")
axes[1].set_title("$Y=2X$：$f_Y=1/2$", fontsize=10)
axes[1].set_xlim(0, 2)
axes[1].set_xlabel("$y$")
fig.tight_layout()
save(fig, "lec08_fig1_stretch")

# ---------------------------------------------------------------- 图 2
fig, ax = plt.subplots(figsize=(6.2, 3.9))
x = np.linspace(-1.5, 1.5, 601)
ax.plot(x, x ** 2, color="#08519c", linewidth=2)
ax.axhline(0.5, color="#a63603", linestyle="--", linewidth=1.2)
r = np.sqrt(0.5)
for x0 in (-r, r):
    ax.scatter([x0], [0.5], color="#a63603", s=25, zorder=3)
    ax.annotate("", xy=(0, 0.5), xytext=(x0, 0.5),
                arrowprops=dict(arrowstyle="->", color="#a63603", lw=1.2))
ax.annotate("两支都映到 $y=0.5$", xy=(0.05, 0.5), xytext=(0.35, 1.15),
            fontsize=9, color="#a63603",
            arrowprops=dict(arrowstyle="->", color="#a63603"))
ax.set_xlim(-1.5, 1.5)
ax.set_ylim(0, 2.3)
ax.set_xlabel("$x$")
ax.set_ylabel("$y=x^2$")
ax.set_title("$Y=X^2$：同一个 $y$ 有两个原像", fontsize=10)
fig.tight_layout()
save(fig, "lec08_fig2_square")
