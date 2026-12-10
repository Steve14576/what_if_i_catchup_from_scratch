# =====================================================================
# lec20-04 生成第 20 讲的两张图
#   figures/lec20_fig1_gof   ：骰子观测 vs 期望
#   figures/lec20_fig2_table ：2x2 列联表的贡献热图（标注 O / E）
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
obs = [15, 22, 25, 18, 20, 20]
exp = [20] * 6
idx = np.arange(1, 7)
fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.bar(idx - 0.2, obs, width=0.4, color="#08519c", label="观测 $O$")
ax.bar(idx + 0.2, exp, width=0.4, color="#a63603", alpha=0.75, label="期望 $E$")
for i, (o, e) in enumerate(zip(obs, exp)):
    ax.text(i + 1 - 0.2, o + 0.4, str(o), ha="center", fontsize=9)
ax.set_xticks(idx)
ax.set_xticklabels(["%d 点" % i for i in idx])
ax.set_ylim(0, 29)
ax.set_ylabel("频数")
ax.set_title("骰子 120 次：观测与均匀期望（$\\chi^2=2.9$，$p=0.71$）", fontsize=10)
ax.legend(fontsize=9)
fig.tight_layout()
save(fig, "lec20_fig1_gof")

# ---------------------------------------------------------------- 图 2
O = np.array([[20, 30, 50], [30, 30, 40]], float)
E = O.sum(axis=1, keepdims=True) @ O.sum(axis=0, keepdims=True) / O.sum()
C = (O - E) ** 2 / E
fig, ax = plt.subplots(figsize=(5.6, 3.6))
im = ax.imshow(C, cmap="OrRd", vmin=0, vmax=C.max())
for i in range(2):
    for j in range(3):
        ax.text(j, i, "O=%d\nE=%.0f\n贡献 %.2f" % (O[i, j], E[i, j], C[i, j]),
                ha="center", va="center", fontsize=8.5,
                color="white" if C[i, j] > C.max() * 0.6 else "black")
ax.set_xticks([0, 1, 2])
ax.set_xticklabels(["类别 A", "类别 B", "类别 C"])
ax.set_yticks([0, 1])
ax.set_yticklabels(["组 1", "组 2"])
ax.set_title("2x3 表：每格对 $\\chi^2$ 的贡献（总和 3.11）", fontsize=10)
fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
fig.tight_layout()
save(fig, "lec20_fig2_table")
