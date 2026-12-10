# =====================================================================
# lec03-04 生成第 03 讲的两张图
#   figures/lec03_fig1_tree  ：甲/乙厂 → 次品/正品的概率树
#   figures/lec03_fig2_table ：10 万人检测的 2x2 自然频数表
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
fig, ax = plt.subplots(figsize=(6.4, 3.8))
# 根到两个厂的边
for y, lab, p in [(2.4, "甲厂", 0.6), (0.9, "乙厂", 0.4)]:
    ax.annotate("", xy=(1.0, y), xytext=(0.2, 1.65),
                arrowprops=dict(arrowstyle="->", color="#666666", lw=1.2))
    ax.text(0.55, (1.65 + y) / 2 + 0.08, "$%.1f$" % p, fontsize=9,
            ha="center", color="#333333")
    ax.add_patch(Rectangle((1.0, y - 0.22), 0.85, 0.44,
                           facecolor="#08519c", alpha=0.85, edgecolor="none"))
    ax.text(1.425, y, lab, color="white", fontsize=10, ha="center", va="center")
ax.text(0.18, 1.65, "$\\Omega$", fontsize=12, ha="center", va="center")

# 厂到次品/正品
for y, p_def in [(2.4, 0.02), (0.9, 0.05)]:
    for j, (dy, lab, cond) in enumerate([(0.55, "次品", p_def), (-0.45, "正品", 1 - p_def)]):
        yy = y + dy
        ax.annotate("", xy=(2.35, yy), xytext=(1.85, y),
                    arrowprops=dict(arrowstyle="->", color="#999999", lw=1))
        ax.text(2.02, (y + yy) / 2 + 0.06, "$%.2f$" % cond, fontsize=8.5,
                ha="center", color="#333333")
        color = "#a63603" if lab == "次品" else "#2ca25f"
        ax.add_patch(Rectangle((2.35, yy - 0.18), 0.7, 0.36,
                               facecolor=color, alpha=0.85, edgecolor="none"))
        ax.text(2.7, yy, lab, color="white", fontsize=9, ha="center", va="center")
        joint = cond * (0.6 if y == 2.4 else 0.4)
        ax.text(3.15, yy, "$%.3f$" % joint,
                fontsize=8.5, va="center", color="#333333")
ax.text(3.15, 3.3, "联合概率", fontsize=9, ha="center")
ax.text(1.6, -0.25, "全概率：次品的概率 $=0.012+0.020=0.032$",
        fontsize=10, ha="center")
ax.set_xlim(0, 4.0)
ax.set_ylim(-0.5, 3.55)
ax.axis("off")
fig.tight_layout()
save(fig, "lec03_fig1_tree")

# ---------------------------------------------------------------- 图 2
data = [["", "阳性", "阴性", "合计"],
        ["患病", "99", "1", "100"],
        ["健康", "999", "98901", "99900"],
        ["合计", "1098", "98902", "100000"]]
fig, ax = plt.subplots(figsize=(5.8, 3.6))
for i in range(4):
    for j in range(4):
        if i == 0 or j == 0:
            color = "#e8eef5"
        elif (i, j) == (1, 1):
            color = "#a63603"
        elif (i, j) == (2, 1):
            color = "#f6c9a8"
        else:
            color = "#f7f7f7"
        ax.add_patch(Rectangle((j, -i), 1, 1, facecolor=color,
                               edgecolor="white", linewidth=1.5))
        txt = data[i][j]
        tc = "white" if (i, j) == (1, 1) else "#222222"
        ax.text(j + 0.5, -i + 0.5, txt, ha="center", va="center",
                fontsize=9, color=tc)
ax.text(2.1, -3.2, "深色：真阳性 99；浅色：假阳性 999",
        ha="center", va="center", fontsize=9, color="#a63603")
ax.set_xlim(0, 4.2)
ax.set_ylim(-3.45, 0.65)
ax.axis("off")
ax.set_title("10 万人检测：阳性池 1098 人里，真患病只有 99 人", fontsize=10, pad=24)
fig.tight_layout()
save(fig, "lec03_fig2_table")
