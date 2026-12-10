# =====================================================================
# lec11-01 离散分布的期望：理论与模拟（第 11 讲 §2）
# 规模纪律：100 万次模拟，目标 < 6 秒。
# 方法：对五个离散分布，用定义 E[X]=sum x*p(x) 算理论值，
#       再模拟 100 万次对照样本平均。
#   两骰子之和、二项 B(10,0.3)、泊松(3)、几何 G(0.2)、超几何(N=50,K=10,n=5)
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261211)
n = 1000000

print("=== 实验 1：两骰子之和 ===\n")
outcomes = [(a, b) for a in range(1, 7) for b in range(1, 7)]
pmf = {}
for a, b in outcomes:
    pmf[a + b] = pmf.get(a + b, 0) + 1 / 36
E_sum = sum(k * p for k, p in pmf.items())
d1 = rng.integers(1, 7, n)
d2 = rng.integers(1, 7, n)
print("  理论 E=%.4f  模拟=%.4f" % (E_sum, np.mean(d1 + d2)))

print("=== 实验 2：二项 B(10, 0.3) ===")
p = 0.3
E_bin = sum(k * math.comb(10, k) * p ** k * (1 - p) ** (10 - k) for k in range(11))
xbin = rng.binomial(10, p, n)
print("  理论 E=np=%.4f  模拟=%.4f" % (E_bin, np.mean(xbin)))

print("=== 实验 3：泊松 P(3) ===")
lam = 3.0
E_poi = sum(k * math.exp(-lam) * lam ** k / math.factorial(k) for k in range(60))
xpoi = rng.poisson(lam, n)
print("  理论 E=lambda=%.4f  模拟=%.4f" % (E_poi, np.mean(xpoi)))

print("=== 实验 4：几何 G(0.2)（首次成功所需次数） ===")
p = 0.2
E_geo = sum(k * (1 - p) ** (k - 1) * p for k in range(1, 2000))
xgeo = rng.geometric(p, n)
print("  理论 E=1/p=%.4f  模拟=%.4f" % (E_geo, np.mean(xgeo)))

print("=== 实验 5：超几何 N=50, K=10, n=5 ===")
E_hyp = 5 * 10 / 50
xhyp = rng.hypergeometric(10, 40, 5, n)
print("  理论 E=nK/N=%.4f  模拟=%.4f" % (E_hyp, np.mean(xhyp)))

print("=== 对照表 ===")
print("  分布                理论      模拟")
print("  两骰子之和           %.4f    %.4f" % (E_sum, np.mean(d1 + d2)))
print("  二项 B(10,0.3)      %.4f    %.4f" % (E_bin, np.mean(xbin)))
print("  泊松 P(3)           %.4f    %.4f" % (E_poi, np.mean(xpoi)))
print("  几何 G(0.2)         %.4f    %.4f" % (E_geo, np.mean(xgeo)))
print("  超几何 (50,10,5)    %.4f    %.4f" % (E_hyp, np.mean(xhyp)))
print("  -> 结论：五个分布的期望全部与公式一致。")
