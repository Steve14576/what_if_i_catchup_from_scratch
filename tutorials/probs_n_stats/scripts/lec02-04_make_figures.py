# =====================================================================
# lec02-04 生成第 02 讲的两张图
#   figures/lec02_fig1_tree    ：3 件上衣 × 4 条裤子的树状图
#   figures/lec02_fig2_collapse：6 个排列折叠成 3 个组合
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
fig, ax = plt.subplots(figsize=(6.4, 4.4))
tops = [3.0, 1.5, 0.0]
ax.text(-1.2, 1.5, "一套搭配", fontsize=11, ha="center", va="center")
for i, y in enumerate(tops):
    ax.plot([-0.75, -0.15], [1.5, y], color="#666666", linewidth=1)
    ax.add_patch(Rectangle((-0.15, y - 0.18), 0.7, 0.36,
                           facecolor="#08519c", alpha=0.85, edgecolor="none"))
    ax.text(0.2, y, "上衣 %d" % (i + 1), color="white", fontsize=9,
            ha="center", va="center")
    for j in range(4):
        yy = y + 0.55 - j * 0.36
        ax.plot([0.55, 1.05], [y, yy], color="#999999", linewidth=0.8)
        ax.add_patch(Rectangle((1.05, yy - 0.13), 0.62, 0.26,
                               facecolor="#a63603", alpha=0.75, edgecolor="none"))
        ax.text(1.36, yy, "裤 %d" % (j + 1), color="white", fontsize=8,
                ha="center", va="center")
ax.text(2.05, 1.5, "3 × 4 = 12 条末端路径", fontsize=10, va="center")
ax.set_xlim(-1.8, 3.6)
ax.set_ylim(-0.9, 3.9)
ax.axis("off")
fig.tight_layout()
save(fig, "lec02_fig1_tree")

# ---------------------------------------------------------------- 图 2
pairs = ["(a,b)", "(b,a)", "(a,c)", "(c,a)", "(b,c)", "(c,b)"]
groups = ["{a,b}", "{a,c}", "{b,c}"]
fig, ax = plt.subplots(figsize=(6.8, 3.6))
for i, lab in enumerate(pairs):
    x = 0.5 + i * 1.05
    ax.add_patch(Rectangle((x - 0.42, 2.35), 0.84, 0.5,
                           facecolor="#e8eef5", edgecolor="#08519c", linewidth=1))
    ax.text(x, 2.6, lab, ha="center", va="center", fontsize=9)
for k, lab in enumerate(groups):
    x = 1.025 + k * 2.1
    ax.add_patch(Rectangle((x - 0.55, 0.55), 1.1, 0.5,
                           facecolor="#a63603", alpha=0.85, edgecolor="none"))
    ax.text(x, 0.8, lab, ha="center", va="center", color="white", fontsize=10)
    for p in [2 * k, 2 * k + 1]:
        xp = 0.5 + p * 1.05
        ax.annotate("", xy=(x, 1.08), xytext=(xp, 2.33),
                    arrowprops=dict(arrowstyle="->", color="#666666", lw=1))
ax.text(3.5, 3.05, "每个组合对应 2! 个排列", ha="center", va="top",
        fontsize=9, color="#333333")
ax.text(3.6, 0.25, "6 个排列 ÷ 2! = 3 个组合", ha="center", va="center", fontsize=10)
ax.set_xlim(0, 7.0)
ax.set_ylim(0, 3.1)
ax.axis("off")
fig.tight_layout()
save(fig, "lec02_fig2_collapse")
