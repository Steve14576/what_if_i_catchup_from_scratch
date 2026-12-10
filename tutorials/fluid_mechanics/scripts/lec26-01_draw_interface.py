# -*- coding: utf-8 -*-
"""第 26 讲配图：四个基本假设被松绑后各自走向哪里。

规模纪律：纯绘图，目标 < 2 秒。
用法：uv run --with numpy --with matplotlib python lec26-01_draw_interface.py
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False
matplotlib.rcParams["svg.fonttype"] = "path"

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(FIG, exist_ok=True)

fig, ax = plt.subplots(figsize=(9.0, 5.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")

left = [
    ("连续介质\n$Kn\\ll1$", "稀薄气体、微尺度\n$\\to$ 分子动力学 / DSMC"),
    ("不可压缩\n$\\rho=$ const", "$Ma>0.3$ 的可压缩\n$\\to$ 气体动力学（第 14 讲）"),
    ("牛顿流体\n$\\tau=\\mu\\dot\\gamma$", "宾汉 / 幂律 / 粘弹性\n$\\to$ 流变学、聚合物加工"),
    ("无滑移 / 无粘处理\n$v_{wall}=0$", "微尺度、超疏水、稀薄\n$\\to$ 滑移边界、Kn 修正"),
]

ys = [4.75, 3.55, 2.35, 1.15]
for (y, (lab, out)) in zip(ys, left):
    box_l = FancyBboxPatch((0.3, y - 0.42), 2.7, 0.84,
                           boxstyle="round,pad=0.02,rounding_size=0.12",
                           fc="#e3f2fd", ec="#1565c0", lw=1.4)
    ax.add_patch(box_l)
    ax.text(1.65, y, lab, ha="center", va="center", fontsize=10.5, color="#0d3b66")

    box_r = FancyBboxPatch((6.0, y - 0.46), 3.6, 0.92,
                           boxstyle="round,pad=0.02,rounding_size=0.12",
                           fc="#fdf0e3", ec="#c62828", lw=1.2)
    ax.add_patch(box_r)
    ax.text(7.8, y, out, ha="center", va="center", fontsize=9.5, color="#7a2b16")

    arr = FancyArrowPatch((3.05, y), (5.95, y), arrowstyle="-|>", mutation_scale=16,
                          lw=1.6, color="0.35")
    ax.add_patch(arr)

ax.text(4.5, 5.75, "本课的四个假设，以及它们各自被松绑的方向",
        ha="center", fontsize=13)
ax.text(1.65, 0.42, "本课成立的前提", ha="center", fontsize=10, color="0.35")
ax.text(7.8, 0.42, "松绑之后去往", ha="center", fontsize=10, color="0.35")

fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec26_assumptions.png"), dpi=170)
fig.savefig(os.path.join(FIG, "lec26_assumptions.svg"))
plt.close(fig)

print(f"figure written to: {os.path.join(os.path.abspath(FIG), 'lec26_assumptions.png')}")
print("done (this script runs in well under 1 s)")
