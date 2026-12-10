# =====================================================================
# lec21-01 单因素方差分析：平方和分解与 F 检验（第 21 讲 §2 / §3）
# 规模纪律：20 万次模拟，目标 < 8 秒。
# 方法：
#   1) 三组各 5 个观测：A=[10,11,9,10,10]，B=[12,13,11,12,12]，
#      C=[11,12,10,11,11]。算 SST/SSA/SSE、df、MS、F、p。
#   2) H0 下 F 的分布：模拟拒绝率应约 0.05。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261221)


def trap(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


def f_pdf(x, d1, d2):
    c = math.gamma((d1 + d2) / 2) / (math.gamma(d1 / 2) * math.gamma(d2 / 2))
    return c * (d1 / d2) ** (d1 / 2) * x ** (d1 / 2 - 1) * (1 + d1 * x / d2) ** (-(d1 + d2) / 2)


def f_sf(v, d1, d2):
    x = np.linspace(1e-9, v, 400001)
    return 1 - trap(f_pdf(x, d1, d2), x)


groups = [
    np.array([10, 11, 9, 10, 10], float),
    np.array([12, 13, 11, 12, 12], float),
    np.array([11, 12, 10, 11, 11], float),
]
k = len(groups)
n = [len(g) for g in groups]
N = sum(n)
grand = np.concatenate(groups).mean()

ssa = sum(ni * (g.mean() - grand) ** 2 for ni, g in zip(n, groups))
sse = sum(((g - g.mean()) ** 2).sum() for g in groups)
sst = ((np.concatenate(groups) - grand) ** 2).sum()

print("=== 实验 1：三组数据的方差分析 ===")
print("  组均值 %s，总均值 %.2f" % ([g.mean() for g in groups], grand))
print("  SST=%.2f  SSA=%.2f  SSE=%.2f（SSA+SSE=%.2f）" % (sst, ssa, sse, ssa + sse))
print("  df: %d = %d + %d" % (N - 1, k - 1, N - k))
print("  MSA=%.3f  MSE=%.3f  F=%.3f" % (ssa / (k - 1), sse / (N - k), (ssa / (k - 1)) / (sse / (N - k))))
print("  p=%.5f" % f_sf((ssa / (k - 1)) / (sse / (N - k)), k - 1, N - k))

print("=== 实验 2：H0 下 F 的拒绝率 ===")
R = 200000
x = rng.normal(0.0, 1.0, (R, k, 5))
gm = x.mean(axis=(1, 2))
ssa_s = 5 * ((x.mean(axis=2) - gm[:, None]) ** 2).sum(axis=1)
sse_s = ((x - x.mean(axis=2, keepdims=True)) ** 2).sum(axis=(1, 2))
fstat = (ssa_s / (k - 1)) / (sse_s / (N - k))
print("  P(F>3.885)=%.4f（F(2,12) 的 0.95 分位点）" % np.mean(fstat > 3.885))
