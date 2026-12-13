"""03 讲图 1：六类 x 四层交叉图。输出 SVG + PNG 到 figures/。"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"

CLASSES = ["文件", "进程", "用户与权限", "服务", "网络", "存储"]
LAYERS = ["应用层", "系统层", "内核层", "硬件层"]

# 行顺序与 LAYERS 一致：第一行是“应用层”，最后一行是“硬件层”。
CELLS = [
    ["配置文件\n日志", "应用进程", "以某用户\n运行", "nginx\n数据库", "监听端口", "读写数据"],
    ["目录结构\n挂载", "ps\n托管进程", "用户、组\nsudo", "systemd\nunit", "ip、路由\nDNS", "文件系统\nfstab"],
    ["文件系统\n实现", "调度\n信号", "权限检查", "", "网络栈\n防火墙", "块设备\n驱动"],
    ["", "CPU\n内存", "", "", "网卡", "磁盘"],
]

N_ROWS, N_COLS = len(LAYERS), len(CLASSES)
W = H = 1.0

fig, ax = plt.subplots(figsize=(10.2, 5.6))
ax.set_xlim(-1.75, N_COLS * W + 0.15)
ax.set_ylim(-0.15, N_ROWS * H + 0.85)
ax.axis("off")

for i, name in enumerate(CLASSES):
    ax.text(i * W + W / 2, N_ROWS * H + 0.30, name, ha="center", va="bottom",
            fontsize=12.5, fontweight="bold", color="#1a1a1a")

ax.text(N_COLS * W / 2, N_ROWS * H + 0.66, "横：机器里有什么　　竖：故障断在哪一层",
        ha="center", va="center", fontsize=10.5, color="#555555")

for j, name in enumerate(LAYERS):
    y = (N_ROWS - 1 - j) * H + H / 2
    ax.text(-0.10, y, name, ha="right", va="center",
            fontsize=11.5, fontweight="bold", color="#1a1a1a")

# 权限列：整列浅灰，表示它横穿五个类
for j in range(N_ROWS):
    ax.add_patch(Rectangle((2 * W, (N_ROWS - 1 - j) * H), W, H,
                           facecolor="#eeeeee", edgecolor="none", zorder=0))

# 服务列的上两格：浅蓝，表示同一件事跨两层
for j in (0, 1):
    ax.add_patch(Rectangle((3 * W, (N_ROWS - 1 - j) * H), W, H,
                           facecolor="#e4eef8", edgecolor="none", zorder=0))

for i in range(N_COLS + 1):
    ax.plot([i * W, i * W], [0, N_ROWS * H], color="#b8b8b8", lw=0.8, zorder=1)
for j in range(N_ROWS + 1):
    ax.plot([0, N_COLS * W], [j * H, j * H], color="#b8b8b8", lw=0.8, zorder=1)

for j, row in enumerate(CELLS):
    y = (N_ROWS - 1 - j) * H + H / 2
    for i, txt in enumerate(row):
        if txt:
            ax.text(i * W + W / 2, y, txt, ha="center", va="center",
                    fontsize=9.5, color="#1a1a1a", linespacing=1.5, zorder=2)

os.makedirs("tutorials/linux_systems/figures", exist_ok=True)
BASE = "tutorials/linux_systems/figures/lec03_fig1_class_layer_map"
fig.savefig(BASE + ".svg", bbox_inches="tight")
fig.savefig(BASE + ".png", dpi=200, bbox_inches="tight")

filled = sum(1 for row in CELLS for cell_ in row if cell_)
print("[OK] wrote", BASE + ".svg")
print("[OK] wrote", BASE + ".png")
print("[INFO] filled cells:", filled, "of", N_ROWS * N_COLS)
