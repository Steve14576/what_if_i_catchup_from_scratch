# =====================================================================
# lec18-01 均值的置信区间：z 与 t、覆盖率（第 18 讲 §1 / §3）
# 规模纪律：10 万次重复，目标 < 8 秒。
# 方法：
#   1) 数值例：sigma 已知 n=25, xbar=1008, sigma=50 -> z 区间。
#   2) sigma 未知 n=10, xbar=1008, S=52 -> t 区间。
#   3) 覆盖率：已知 sigma 用 z；未知 sigma 时误用 z（用 S 代替）、正确用 t。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261218)
R = 200000
mu, sigma = 1000.0, 50.0

print("=== 实验 1：sigma 已知的 z 区间 ===")
n = 25
se = sigma / math.sqrt(n)
print("  n=25：SE=%.3f，1.96*SE=%.3f" % (se, 1.96 * se))
print("  xbar=1008 -> [%.2f, %.2f]" % (1008 - 1.96 * se, 1008 + 1.96 * se))

print("=== 实验 2：sigma 未知的 t 区间 ===")
n, xbar, s = 10, 1008.0, 52.0
se = s / math.sqrt(n)
tq = 2.262          # t(9) 的 0.975 分位点（查表）
print("  n=10：SE=%.3f，t(9)*SE=%.3f" % (se, tq * se))
print("  xbar=1008 -> [%.2f, %.2f]" % (xbar - tq * se, xbar + tq * se))

print("=== 实验 3：覆盖率（真值 mu=1000） ===")
n = 10
x = rng.normal(mu, sigma, (R, n))
xb = x.mean(axis=1)
sb = x.std(axis=1, ddof=1)
se_true = sigma / math.sqrt(n)
cover_z = np.mean(np.abs(xb - mu) <= 1.96 * se_true)
se_hat = sb / math.sqrt(n)
cover_z_wrong = np.mean(np.abs(xb - mu) <= 1.96 * se_hat)
cover_t = np.mean(np.abs(xb - mu) <= 2.262 * se_hat)
print("  sigma 已知用 z：覆盖率=%.4f" % cover_z)
print("  sigma 未知、误用 z（S 代 sigma）：覆盖率=%.4f" % cover_z_wrong)
print("  sigma 未知、正确用 t：覆盖率=%.4f" % cover_t)
print("  -> 小样本误用 z 会系统性欠覆盖。")
