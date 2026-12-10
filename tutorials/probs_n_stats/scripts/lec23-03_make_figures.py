# =====================================================================
# lec23-03 生成第 23 讲的两张图
#   figures/lec23_fig1_biasvar：岭回归的偏差-方差权衡
#   figures/lec23_fig2_spurious：两条独立随机游走的伪回归
# 规模纪律：两张图，目标 < 10 秒。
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
rng = np.random.default_rng(seed=20261223)
R = 20000
x = np.arange(1, 9, dtype=float)
xc = x - x.mean()
sxx = (xc ** 2).sum()
y = 1.0 * x + rng.normal(0.0, 2.0, (R, len(x)))
yc = y - y.mean(axis=1, keepdims=True)
sxy = yc @ xc
b1_ols = sxy / sxx
b0_ols = y.mean(axis=1) - b1_ols * x.mean()

lams = np.logspace(-2, 3, 40)
bias2, var, mse = [], [], []
for lam in lams:
    b1 = sxy / (sxx + lam)
    b0 = y.mean(axis=1) - b1 * x.mean()
    pred = b0 + b1 * 9.0
    bias2.append((pred.mean() - 9.0) ** 2)
    var.append(pred.var())
    mse.append(((pred - 9.0) ** 2).mean())
bias2, var, mse = map(np.array, (bias2, var, mse))

fig, ax = plt.subplots(figsize=(6.4, 4.2))
ax.plot(lams, bias2, color="#a63603", linewidth=2, label="偏差$^2$")
ax.plot(lams, var, color="#08519c", linewidth=2, label="方差")
ax.plot(lams, mse, color="black", linewidth=2, label="MSE")
best = lams[np.argmin(mse)]
ax.axvline(best, color="#2ca25f", linestyle="--", linewidth=1.2)
ax.text(best * 1.15, 9.5, "MSE 最小\n$\\lambda=%.2f$" % best, fontsize=9)
ax.set_xscale("log")
ax.set_ylim(0, 12)
ax.set_xlabel("惩罚系数 $\\lambda$")
ax.set_ylabel("在 $x_0=9$ 处的误差")
ax.set_title("岭回归：偏差与方差的权衡", fontsize=11)
ax.legend(fontsize=9)
fig.tight_layout()
save(fig, "lec23_fig1_biasvar")

# ---------------------------------------------------------------- 图 2
# 挑一条 R^2 较高的独立随机游走样本用于图示
T = 100
chosen = None
for seed in range(2000):
    r = np.random.default_rng(seed)
    xx = np.cumsum(r.normal(0.0, 1.0, T))
    yy = np.cumsum(r.normal(0.0, 1.0, T))
    xc2 = xx - xx.mean()
    yc2 = yy - yy.mean()
    r2 = (xc2 @ yc2) ** 2 / ((xc2 @ xc2) * (yc2 @ yc2))
    if r2 > 0.9:
        chosen = (xx, yy, r2, seed)
        break
xx, yy, r2, seed = chosen
xc2 = xx - xx.mean()
yc2 = yy - yy.mean()
b = (xc2 @ yc2) / (xc2 @ xc2)
a = yy.mean() - b * xx.mean()
sse = ((yy - (a + b * xx)) ** 2).sum()
se = np.sqrt(sse / (T - 2) / (xc2 @ xc2))
t = b / se

fig, ax = plt.subplots(figsize=(5.8, 4.2))
ax.scatter(xx, yy, s=14, color="#08519c", alpha=0.8)
ax.plot(xx, a + b * xx, color="#a63603", linewidth=2)
ax.set_xlabel("随机游走 $x_t$")
ax.set_ylabel("随机游走 $y_t$")
ax.set_title("两条独立的随机游走：$R^2=%.2f$，$t=%.2f$" % (r2, t), fontsize=10)
fig.tight_layout()
save(fig, "lec23_fig2_spurious")
print("  图示样本 seed=%d（仅用于展示高 R^2 的伪回归，分布见正文）" % seed)
