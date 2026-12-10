# =====================================================================
# lec21-04 生成第 21 讲的两张图
#   figures/lec21_fig1_groups ：三组观测、组均值、总均值
#   figures/lec21_fig2_ss     ：SST 分解为 SSA + SSE
# 规模纪律：两张图，目标 < 4 秒。
# 输出：SVG + PNG。图内 mathtext 不用 \le/\ge；中文写在 $...$ 之外。
# =====================================================================
import os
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


# ---------------------------------------------------------------- 图 1
groups = [
    np.array([10, 11, 9, 10, 10], float),
    np.array([12, 13, 11, 12, 12], float),
    np.array([11, 12, 10, 11, 11], float),
]
labels = ["A", "B", "C"]
jitter = np.array([-0.12, -0.06, 0.0, 0.06, 0.12])
fig, ax = plt.subplots(figsize=(6.2, 4.0))
for i, g in enumerate(groups):
    ax.scatter(np.full(5, i + 1) + jitter, g, color="#08519c", s=28, zorder=3)
    ax.hlines(g.mean(), i + 0.78, i + 1.22, color="#a63603", linewidth=2.2, zorder=4)
ax.axhline(11.0, color="#666666", linestyle=":", linewidth=1.2, zorder=1)
ax.text(0.66, 11.12, "总均值 11", fontsize=8.5, color="#555555")
ax.set_xticks([1, 2, 3])
ax.set_xticklabels(["组 A", "组 B", "组 C"])
ax.set_xlim(0.6, 3.4)
ax.set_ylim(8.5, 13.5)
ax.set_ylabel("观测值")
ax.set_title("三组观测：组内波动小，组间差异明显", fontsize=11)
fig.tight_layout()
save(fig, "lec21_fig1_groups")

# ---------------------------------------------------------------- 图 2
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.barh(["总变异"], [16], color="#bdbdbd")
ax.barh(["分解"], [10], color="#08519c")
ax.barh(["分解"], [6], left=[10], color="#a63603")
ax.text(5, 1, "组间 SSA=10（df=2）", ha="center", va="center", color="white", fontsize=9)
ax.text(13, 1, "组内 SSE=6（df=12）", ha="center", va="center", color="white", fontsize=9)
ax.text(8, 0, "SST=16（df=14）", ha="center", va="center", fontsize=10)
ax.set_xlim(0, 17)
ax.set_xlabel("平方和")
ax.set_title("平方和分解：SST = SSA + SSE", fontsize=11)
fig.tight_layout()
save(fig, "lec21_fig2_ss")
