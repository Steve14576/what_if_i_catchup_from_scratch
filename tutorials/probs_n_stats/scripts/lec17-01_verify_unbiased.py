# =====================================================================
# lec17-01 无偏性：S^2 与 MLE 方差、均匀分布的两种估计（第 17 讲 §1）
# 规模纪律：20 万次模拟，目标 < 6 秒。
# 方法：
#   1) 正态 N(10, 2^2)，n=5：E[S^2]=4，E[sigma2_MLE]=(n-1)/n*4=3.2。
#   2) 均匀 U(0,2)，n=5：E[max]=n/(n+1)*theta=1.6667；
#      E[2*Xbar]=theta=2（无偏）。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import numpy as np

rng = np.random.default_rng(seed=20261217)
R = 200000
n = 5

print("=== 实验 1：正态方差的两种估计 ===")
x = rng.normal(10.0, 2.0, (R, n))
s2 = x.var(axis=1, ddof=1)
mle = x.var(axis=1)
print("  真值 sigma^2=4，n=%d" % n)
print("  E[S^2]=%.4f（无偏，理论 4）" % np.mean(s2))
print("  E[sigma2_MLE]=%.4f（理论 (n-1)/n*4=%.2f）" % (np.mean(mle), (n - 1) / n * 4))

print("=== 实验 2：均匀 U(0,2) 的两种估计 ===")
theta = 2.0
y = rng.uniform(0.0, theta, (R, n))
mx = y.max(axis=1)
mom = 2 * y.mean(axis=1)
print("  E[max]=%.4f（理论 n/(n+1)*theta=%.4f，有偏）"
      % (np.mean(mx), n / (n + 1) * theta))
print("  E[2*Xbar]=%.4f（理论 %.1f，无偏）" % (np.mean(mom), theta))
print("  -> 无偏是“平均来看”，不是“每次都准”。")
