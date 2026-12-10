# =====================================================================
# lec20-01 拟合优度：骰子与孟德尔比例（第 20 讲 §1）
# 规模纪律：20 万次模拟，目标 < 8 秒。
# 方法：
#   1) 骰子 120 次，观测 [15,22,25,18,20,20]，H0 均匀。
#   2) 孟德尔 9:3:3:1，n=160，观测 [96,28,33,3]。
#   3) H0 下统计量的分布与 P(p<0.05)。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261220)


def trap(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


def chi2_pdf(x, k):
    return np.where(x > 0,
                    x ** (k / 2 - 1) * np.exp(-x / 2)
                    / (2 ** (k / 2) * math.gamma(k / 2)), 0.0)


def chi2_cdf(v, k):
    x = np.linspace(1e-9, v, 400001)
    return trap(chi2_pdf(x, k), x)


def gof(obs, exp):
    obs, exp = np.asarray(obs, float), np.asarray(exp, float)
    return float(np.sum((obs - exp) ** 2 / exp))


print("=== 实验 1：骰子（n=120，H0 均匀） ===")
obs = [15, 22, 25, 18, 20, 20]
exp = [20] * 6
stat = gof(obs, exp)
print("  观测 %s，期望全 20" % obs)
print("  chi2=%.3f  df=5  p=%.4f" % (stat, 1 - chi2_cdf(stat, 5)))

print("=== 实验 2：孟德尔 9:3:3:1（n=160） ===")
obs = [96, 28, 33, 3]
exp = [90, 30, 30, 10]
stat = gof(obs, exp)
print("  观测 %s，期望 %s" % (obs, exp))
print("  chi2=%.4f  df=3  p=%.4f" % (stat, 1 - chi2_cdf(stat, 3)))

print("=== 实验 3：H0 下统计量近似 chi2(5) ===")
R, n = 200000, 120
x = rng.multinomial(n, [1 / 6] * 6, size=R)
st = ((x - 20.0) ** 2 / 20.0).sum(axis=1)
print("  模拟均值=%.3f（理论 5）  方差=%.3f（理论 10）" % (np.mean(st), np.var(st)))
print("  P(chi2>11.070)=%.4f（理论 0.05）" % np.mean(st > 11.070))
