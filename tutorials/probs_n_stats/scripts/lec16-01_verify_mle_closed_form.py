# =====================================================================
# lec16-01 闭式解：二项、泊松、指数的矩估计与 MLE（第 16 讲 §2 / §3）
# 规模纪律：小样本手算 + 10 万次重复，目标 < 8 秒。
# 方法：
#   1) 二项 B(10,p)，样本 k=7：p_hat=k/n=0.7（两法相同）。
#   2) 泊松 lambda：样本均值即估计。
#   3) 指数 lambda：样本均值 xbar，lambda_hat=1/xbar。
#   4) 用重复模拟看估计量的抽样波动（均值、标准差）。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261216)
R = 100000

print("=== 实验 1：二项 B(10,p)，真值 p=0.3 ===")
n, k = 10, 7
print("  样本 k=7：p_hat=%.4f（两法相同）" % (k / n))
print("  似然值 L(0.7)=%.6f" % (0.7 ** 7 * 0.3 ** 3))
ks = rng.binomial(n, 0.3, R) / n
print("  重复抽样：p_hat 均值=%.4f  标准差=%.4f（理论 sqrt(p(1-p)/n)=%.4f）"
      % (np.mean(ks), np.std(ks), math.sqrt(0.3 * 0.7 / n)))

print("=== 实验 2：泊松 P(3) ===")
lam = 3.0
sample = rng.poisson(lam, 20)
print("  一组样本（n=20）的均值=%.3f -> lambda_hat=%.3f"
      % (np.mean(sample), np.mean(sample)))
lams = rng.poisson(lam, (R, 20)).mean(axis=1)
print("  重复抽样：lambda_hat 均值=%.4f  标准差=%.4f（理论 sqrt(lambda/n)=%.4f）"
      % (np.mean(lams), np.std(lams), math.sqrt(lam / 20)))

print("=== 实验 3：指数 Exp(0.5) ===")
lam0 = 0.5
sample = np.array([0.5, 1.2, 2.1, 3.0, 2.3])
xbar = sample.mean()
print("  样本 [0.5,1.2,2.1,3.0,2.3]：均值=%.4f  lambda_hat=1/均值=%.4f"
      % (xbar, 1 / xbar))
print("  对数似然在 lambda_hat 处：%.4f"
      % (5 * math.log(1 / xbar) - (1 / xbar) * sample.sum()))
lams = 1 / rng.exponential(1 / lam0, (R, 5)).mean(axis=1)
print("  重复抽样：lambda_hat 均值=%.4f  标准差=%.4f"
      % (np.mean(lams), np.std(lams)))
print("  -> 闭式解与数值一致；下面用图形看似然的峰。")
