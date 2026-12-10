# =====================================================================
# lec18-04 生成第 18 讲的两张图
#   figures/lec18_fig1_coverage ：100 个 95% 区间，约 95 个覆盖真值
#   figures/lec18_fig2_zn_t     ：误用 z 的覆盖率随 n 变化
# 规模纪律：两张图，目标 < 8 秒。
# 输出：SVG + PNG。图内 mathtext 不用 \le/\ge；中文写在 $...$ 之外。
# =====================================================================
import os
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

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
rng = np.random.default_rng(seed=20261218)
mu, sigma, n, m = 1000.0, 50.0, 25, 100
x = rng.normal(mu, sigma, (m, n))
xb = x.mean(axis=1)
se = sigma / math.sqrt(n)
lo = xb - 1.96 * se
hi = xb + 1.96 * se
cover = (lo <= mu) & (mu <= hi)

fig, ax = plt.subplots(figsize=(6.6, 4.4))
for i in range(m):
    ax.plot([lo[i], hi[i]], [i, i],
            color="#08519c" if cover[i] else "#a63603", linewidth=1.4)
ax.axvline(mu, color="black", linestyle="--", linewidth=1.2)
ax.set_xlabel("寿命均值 $\\mu$（小时）")
ax.set_ylabel("第几次抽样")
ax.set_title("100 个 95%% 置信区间：%d 个覆盖真值" % int(cover.sum()), fontsize=11)
fig.tight_layout()
save(fig, "lec18_fig1_coverage")

# ---------------------------------------------------------------- 图 2
tq_tab = {3: 4.303, 5: 2.776, 10: 2.262, 20: 2.093, 50: 2.010}
R = 50000
ns = list(tq_tab.keys())
cz_list, ct_list = [], []
for nn in ns:
    xx = rng.normal(mu, sigma, (R, nn))
    xb2 = xx.mean(axis=1)
    se2 = xx.std(axis=1, ddof=1) / math.sqrt(nn)
    cz_list.append(np.mean(np.abs(xb2 - mu) <= 1.96 * se2))
    ct_list.append(np.mean(np.abs(xb2 - mu) <= tq_tab[nn] * se2))

fig, ax = plt.subplots(figsize=(6.6, 4.0))
ax.plot(ns, cz_list, marker="o", color="#a63603", linewidth=2,
        label="误用 $z$（用 $S$ 代 $\\sigma$）")
ax.plot(ns, ct_list, marker="s", color="#08519c", linewidth=2,
        label="正确用 $t$")
ax.axhline(0.95, color="black", linestyle="--", linewidth=1)
ax.set_xscale("log")
ax.set_xticks(ns)
ax.set_xticklabels([str(v) for v in ns])
ax.xaxis.set_minor_formatter(mticker.NullFormatter())
ax.set_ylim(0.80, 0.97)
ax.set_xlabel("样本量 $n$")
ax.set_ylabel("实际覆盖率")
ax.set_title("名义 95%：小样本误用 $z$ 会欠覆盖", fontsize=11)
ax.legend(fontsize=9)
fig.tight_layout()
save(fig, "lec18_fig2_zn_t")
