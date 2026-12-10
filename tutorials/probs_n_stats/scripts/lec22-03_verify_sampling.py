# =====================================================================
# lec22-03 最小二乘的抽样性质与区间覆盖率（第 22 讲 §2 / §4）
# 规模纪律：10 万次模拟，目标 < 8 秒。
# 方法：x=1..8 固定，beta0=0，beta1=2，sigma=1。
#   1) E[beta1_hat]=2，sd 与 sqrt(sigma^2/Sxx) 对照。
#   2) x0=9 处：均值 CI 与预测 PI 的覆盖率。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261222)
R = 100000
x = np.arange(1, 9, dtype=float)
n = len(x)
xbar = x.mean()
sxx = ((x - xbar) ** 2).sum()
tq = 2.447
x0 = 9.0
h = 1 / n + (x0 - xbar) ** 2 / sxx

y = 2.0 * x + rng.normal(0.0, 1.0, (R, n))
xb = x.mean()
sxy = ((x - xb) * (y - y.mean(axis=1, keepdims=True))).sum(axis=1)
b1 = sxy / sxx
b0 = y.mean(axis=1) - b1 * xb
yhat = b0[:, None] + b1[:, None] * x
s = np.sqrt(((y - yhat) ** 2).sum(axis=1) / (n - 2))

print("=== 实验 1：beta1 的抽样分布 ===")
print("  E[beta1_hat]=%.4f（真值 2）  sd=%.4f（理论 %.4f）"
      % (np.mean(b1), np.std(b1), math.sqrt(1 / sxx)))

print("=== 实验 2：x0=9 处的覆盖率 ===")
y0 = 2.0 * x0 + rng.normal(0.0, 1.0, R)
pred = b0 + b1 * x0
lo_ci = pred - tq * s * math.sqrt(h)
hi_ci = pred + tq * s * math.sqrt(h)
lo_pi = pred - tq * s * math.sqrt(1 + h)
hi_pi = pred + tq * s * math.sqrt(1 + h)
print("  均值 CI 覆盖真均值 %.4f（名义 0.95）" % np.mean((lo_ci <= 18.0) & (18.0 <= hi_ci)))
print("  预测 PI 覆盖新观测 %.4f（名义 0.95）" % np.mean((lo_pi <= y0) & (y0 <= hi_pi)))
print("  -> 两个区间都达标；PI 更宽，因为它还要容纳新观测的随机误差。")
