# =====================================================================
# lec04-04 生成第 04 讲的两张图
#   figures/lec04_fig1_map ：样本空间到实轴的映射
#   figures/lec04_fig2_cdf ：离散阶梯 CDF 与连续 CDF
# 规模纪律：两张图，目标 < 3 秒。
# 输出：SVG + PNG。图内 mathtext 不用 \le/\ge；中文写在 $...$ 之外。
# =====================================================================
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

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
outcomes = [("(1,1)", 2, 0.5), ("(2,5)", 7, 1.9), ("(5,2)", 7, 2.1),
            ("(4,4)", 8, 2.5), ("(6,6)", 12, 3.6)]
points = {2: 0.5, 7: 2.0, 8: 2.5, 12: 3.6}
fig, ax = plt.subplots(figsize=(6.0, 4.0))
ax.add_patch(Rectangle((-2.2, -0.1), 1.5, 4.2, fill=False,
                       edgecolor="#08519c", linewidth=1.2))
ax.text(-1.45, 4.3, "样本空间 $\\Omega$", ha="center", fontsize=10)
for lab, val, y in outcomes:
    ax.text(-1.45, y, lab, ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(0.85, points[val]), xytext=(-0.65, y),
                arrowprops=dict(arrowstyle="->", color="#999999", lw=1))
ax.plot([0.9, 0.9], [0.2, 3.9], color="#333333", linewidth=1.2)
for val, py in points.items():
    ax.scatter([0.9], [py], color="#333333", s=14, zorder=3)
    ax.text(1.05, py, "%d" % val, fontsize=9, va="center")
ax.text(0.9, 0.0, "实轴 $\\mathbb{R}$", ha="center", fontsize=10)
ax.text(1.5, 1.15, "同一个值可以由\n多个结果映射到", fontsize=9, color="#a63603")
ax.set_xlim(-2.4, 3.0)
ax.set_ylim(-0.4, 4.6)
ax.axis("off")
fig.tight_layout()
save(fig, "lec04_fig1_map")

# ---------------------------------------------------------------- 图 2
fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.4))
xs = list(range(2, 13))
ps = [1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1]
cdf = []
s = 0
for p in ps:
    s += p
    cdf.append(s / 36)
axes[0].step(xs, cdf, where="post", color="#08519c", linewidth=2)
axes[0].scatter(xs, cdf, color="#08519c", s=18, zorder=3)
axes[0].set_title("离散型：阶梯状 $F$", fontsize=10)
axes[0].set_xlabel("$x$")
axes[0].set_ylabel("$F(x)$")
axes[0].set_ylim(-0.02, 1.05)

xx = [i / 100 for i in range(101)]
axes[1].plot(xx, xx, color="#a63603", linewidth=2)
axes[1].set_title("连续型：连续曲线 $F$", fontsize=10)
axes[1].set_xlabel("$x$")
axes[1].set_ylim(-0.02, 1.05)
axes[1].set_xlim(0, 1)
fig.tight_layout()
save(fig, "lec04_fig2_cdf")
