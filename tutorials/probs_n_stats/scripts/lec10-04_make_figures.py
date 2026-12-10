# =====================================================================
# lec10-04 生成第 10 讲的三张图
#   figures/lec10_fig1_convolution_slices  ：两条切片（z=0.6 / z=1.4）
#   figures/lec10_fig2_triangular_density  ：两个 U(0,1) 之和的三角密度
#   figures/lec10_fig3_max_min_regions     ：max / min 的区域
# 规模纪律：三张图，目标 < 10 秒。
# 输出：SVG（讲义引用）+ PNG（预览）
# 注意：mathtext 不支持 \le/\ge，图内写 \leq/\geq；图内绝对值用 |...|。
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


g = np.linspace(0.0, 1.0, 401)
X, Y = np.meshgrid(g, g, indexing="ij")

# ---------------------------------------------------------------- 图 1
fig, axes = plt.subplots(1, 2, figsize=(8.6, 4.0))
for ax, z0 in zip(axes, [0.6, 1.4]):
    inside = np.where(X + Y <= z0, 1.0, np.nan)
    ax.contourf(X, Y, inside, levels=[0.5, 1.5], colors=["#9ecae1"])
    ax.plot([0, 1], [z0, z0 - 1], color="#08519c", linewidth=1.6)
    ax.plot([0, 1], [0, 1], color="gray", linewidth=0.8, linestyle="--")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("$z=%.1f$：直线 $x+y=z$ 左下方" % z0, fontsize=10)

fig.suptitle("卷积的切片：固定 $z$，截出的是线段，不是点", fontsize=12)
fig.tight_layout()
save(fig, "lec10_fig1_convolution_slices")

# ---------------------------------------------------------------- 图 2
fig, ax = plt.subplots(figsize=(5.6, 3.8))
z = np.linspace(0.0, 2.0, 801)
fz = np.minimum(z, 2 - z)          # 单段绘制，避免两段 fill 在 z=1 处叠出拼缝
ax.plot(z, fz, color="#08519c", linewidth=2)
ax.fill_between(z, fz, color="#9ecae1", alpha=0.7)
ax.set_xlim(0, 2)
ax.set_ylim(0, 1.1)
ax.set_xlabel("z")
ax.set_ylabel("$f_Z(z)$")
ax.set_title("两个 $U(0,1)$ 相加的密度：三角形，峰值在 $z=1$", fontsize=10)
fig.tight_layout()
save(fig, "lec10_fig2_triangular_density")

# ---------------------------------------------------------------- 图 3
fig, axes = plt.subplots(1, 2, figsize=(8.4, 4.0))
z0 = 0.6

ax = axes[0]
ax.add_patch(plt.Rectangle((0, 0), z0, z0, facecolor="#9ecae1", edgecolor="#08519c"))
ax.plot([0, 1], [z0, z0], color="#08519c", linewidth=1.2, linestyle="--")
ax.plot([z0, z0], [0, 1], color="#08519c", linewidth=1.2, linestyle="--")
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("$\\max(x,y)\\leq z$：左下正方形，面积 $z^2$", fontsize=10)

ax = axes[1]
ax.add_patch(plt.Rectangle((z0, z0), 1 - z0, 1 - z0,
                           facecolor="#fdd0a2", edgecolor="#a63603"))
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("$\\min(x,y)>z$：右上正方形，面积 $(1-z)^2$", fontsize=10)

fig.suptitle("极值分布的几何来源（$z=0.6$）", fontsize=12)
fig.tight_layout()
save(fig, "lec10_fig3_max_min_regions")
