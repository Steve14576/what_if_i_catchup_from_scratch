# =====================================================================
# lec09-04 生成第 09 讲的两张图（figures/lec09_fig1_*, lec09_fig2_*）
# 规模纪律：两张图，目标 < 10 秒。
# 图 1：三角形支撑上的联合密度 + 两条边缘密度（联合 -> 边缘的"积掉"关系）
# 图 2：三个联合密度等高线：(a) 独立  (b) 边缘相同但不独立  (c) 支撑非矩形
# 输出：SVG（讲义引用）+ PNG（预览），符合本项目图形管线约定。
# 注意：mathtext 不支持 \le/\ge，图内一律写 \leq/\geq；
#       图内绝对值用 |...|，不用 \lvert/\rvert；中文写在 $...$ 之外。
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
    fsvg = os.path.join(OUT, name + ".svg")
    fpng = os.path.join(OUT, name + ".png")
    fig.savefig(fsvg, bbox_inches="tight")
    fig.savefig(fpng, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("  [OK] %s.svg / .png" % name)


# ---------------------------------------------------------------- 图 1
# 三角形 D: 0 <= y <= x <= 1，联合密度 f = 2
gx = np.linspace(0.0, 1.0, 401)
gy = np.linspace(0.0, 1.0, 401)
X, Y = np.meshgrid(gx, gy, indexing="ij")
F = np.where((Y >= 0) & (Y <= X), 2.0, np.nan)  # 供图 2(c) 使用

fig = plt.figure(figsize=(6.8, 6.2))
gs = fig.add_gridspec(2, 2, width_ratios=[4, 1.3], height_ratios=[1.3, 4],
                      wspace=0.30, hspace=0.14)
ax_j = fig.add_subplot(gs[1, 0])
ax_mx = fig.add_subplot(gs[0, 0], sharex=ax_j)
ax_my = fig.add_subplot(gs[1, 1], sharey=ax_j)

# 支撑区域 0 <= y <= x <= 1：画填充区域而不是等高线（密度是常数，等高线无信息）
ax_j.fill([0, 1, 1], [0, 0, 1], color="#4c72b0", alpha=0.85)
ax_j.plot([0, 1, 1, 0], [0, 0, 1, 0], color="black", linewidth=1.1)
ax_j.text(0.56, 0.26, "$f(x,y)=2$\n（三角形内）", fontsize=11, color="white")
ax_j.set_xlim(0, 1)
ax_j.set_ylim(0, 1)
ax_j.set_xlabel("x")
ax_j.set_ylabel("y")

ax_mx.fill_between(gx, 2 * gx, color="#3b6ea5", alpha=0.75)
ax_mx.set_ylim(0, 2.4)
ax_mx.set_yticks([0, 1, 2])
ax_mx.set_ylabel("$f_X(x)=2x$", fontsize=9)
ax_mx.tick_params(labelbottom=False)

ax_my.fill_betweenx(gy, 2 * (1 - gy), color="#b5563b", alpha=0.75)
ax_my.set_xlim(0, 2.4)
ax_my.set_xticks([0, 1, 2])
ax_my.set_xlabel("$f_Y(y)=2(1-y)$", fontsize=9)
ax_my.tick_params(labelleft=False)

fig.suptitle("联合密度沿另一个变量积掉，得到边缘密度", fontsize=12, y=0.99)
save(fig, "lec09_fig1_triangle_joint_marginals")

# ---------------------------------------------------------------- 图 2
fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.0))

# (a) 独立：正方形上 f=1
axes[0].contourf(X, Y, np.ones_like(X), levels=12, cmap="Blues")
axes[0].set_title("(a) 独立\n$f(x,y)=1=f_X f_Y$", fontsize=10)

# (b) 同边缘但不独立：f = 1 + 0.9(2x-1)(2y-1)
Fb = 1.0 + 0.9 * (2 * X - 1) * (2 * Y - 1)
axes[1].contourf(X, Y, Fb, levels=12, cmap="RdBu_r")
axes[1].set_title("(b) 不独立，但边缘仍是 $U(0,1)$\n$f=1+0.9(2x-1)(2y-1)$", fontsize=10)

# (c) 三角形支撑
Fc = np.where((Y >= 0) & (Y <= X), 2.0, np.nan)
axes[2].contourf(X, Y, Fc, levels=12, cmap="viridis")
axes[2].plot([0, 1], [0, 1], color="white", linewidth=1.5)
axes[2].set_title("(c) 支撑不是矩形\n$y$ 的范围随 $x$ 变，必不独立", fontsize=10)

for ax in axes:
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("x")
    ax.set_ylabel("y")

fig.suptitle("边缘分布相同，联合分布可以完全不同", fontsize=12)
fig.tight_layout()
save(fig, "lec09_fig2_same_margins")
