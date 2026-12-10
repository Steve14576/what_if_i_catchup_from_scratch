# =====================================================================
# lec01-04 生成第 01 讲的两张图
#   figures/lec01_fig1_venn      ：加法公式的文氏图
#   figures/lec01_fig2_dice_grid ：两骰 36 个有序对，和为 7 的 6 格
# 规模纪律：两张图，目标 < 3 秒。
# 输出：SVG + PNG。图内 mathtext 不用 \le/\ge；中文写在 $...$ 之外。
# =====================================================================
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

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
fig, ax = plt.subplots(figsize=(5.0, 4.0))
ax.add_patch(Rectangle((-2.1, -1.55), 4.2, 3.1, fill=False,
                       edgecolor="#333333", linewidth=1.2))
ax.add_patch(Circle((-0.45, 0), 0.95, facecolor="#08519c", alpha=0.30,
                    edgecolor="#08519c", linewidth=1.5))
ax.add_patch(Circle((0.45, 0), 0.95, facecolor="#a63603", alpha=0.30,
                    edgecolor="#a63603", linewidth=1.5))
ax.text(-1.25, 0, "$A$", fontsize=15, ha="center", va="center")
ax.text(1.25, 0, "$B$", fontsize=15, ha="center", va="center")
ax.text(0, -0.02, "$AB$", fontsize=12, ha="center", va="center")
ax.text(-1.95, 1.32, "$\\Omega$", fontsize=12)
ax.text(0, -1.35, "$P(A\\cup B)=P(A)+P(B)-P(AB)$", fontsize=11, ha="center")
ax.set_xlim(-2.2, 2.2)
ax.set_ylim(-1.7, 1.7)
ax.set_aspect("equal")
ax.axis("off")
fig.tight_layout()
save(fig, "lec01_fig1_venn")

# ---------------------------------------------------------------- 图 2
grid = np.zeros((6, 6))
fig, ax = plt.subplots(figsize=(5.0, 4.6))
for i in range(1, 7):        # 第一枚
    for j in range(1, 7):    # 第二枚
        s = i + j
        color = "#a63603" if s == 7 else "#e8eef5"
        ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1,
                               facecolor=color, edgecolor="white", linewidth=1.2))
        ax.text(j, i, str(s), ha="center", va="center", fontsize=9,
                color="white" if s == 7 else "#333333")
ax.set_xlim(0.5, 6.5)
ax.set_ylim(6.5, 0.5)
ax.set_xticks(range(1, 7))
ax.set_yticks(range(1, 7))
ax.set_xlabel("第二枚点数")
ax.set_ylabel("第一枚点数")
ax.set_title("36 个有序对：和为 7 的 6 格（深色）", fontsize=11)
ax.set_aspect("equal")
fig.tight_layout()
save(fig, "lec01_fig2_dice_grid")
