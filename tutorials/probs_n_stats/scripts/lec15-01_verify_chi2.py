# =====================================================================
# lec15-01 chi^2 分布：构造、均值方差、与 Gamma/指数的关系（第 15 讲 §2）
# 规模纪律：100 万次模拟，目标 < 8 秒。
# 方法：
#   1) Z1..Zk iid N(0,1)，chi2 = sum Zi^2，核对均值 k、方差 2k。
#   2) 密度公式 f(x)=x^{k/2-1}e^{-x/2}/(2^{k/2}Gamma(k/2)) 的积分为 1。
#   3) chi2(2) 就是 Exp(1/2)：F(x)=1-e^{-x/2}。
#   4) chi2(1) 密度与第 08 讲的 1/sqrt(2*pi*x)*e^{-x/2} 对照。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261215)
n = 1000000


def chi2_pdf(x, k):
    return np.where(x > 0,
                    x ** (k / 2 - 1) * np.exp(-x / 2)
                    / (2 ** (k / 2) * math.gamma(k / 2)),
                    0.0)


def trapz(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


print("=== 实验 1：构造与矩 ===")
for k in [1, 5, 20]:
    z = rng.normal(0.0, 1.0, (n, k))
    c = (z ** 2).sum(axis=1)
    print("  k=%2d：模拟均值=%.4f（理论 %d）  模拟方差=%.4f（理论 %d）"
          % (k, np.mean(c), k, np.var(c), 2 * k))

print("=== 实验 2：密度归一化 ===")
for k in [5, 20]:
    x = np.linspace(1e-9, 80, 400001)
    print("  k=%2d：积分=%.6f" % (k, trapz(chi2_pdf(x, k), x)))
# k=1 在 0 处发散，直接梯形积分会失真；换元 x=t^2：
# f(t^2)*2t dt = 2*phi(t) dt，积分化为 2*int_0^inf phi(t) dt = 1。
t = np.linspace(0.0, 30.0, 400001)
phi = np.exp(-t ** 2 / 2) / math.sqrt(2 * math.pi)
print("  k= 1：换元 x=t^2 后积分=%.6f（理论 1）" % trapz(2 * phi, t))

print("=== 实验 3：chi2(2) 就是 Exp(1/2) ===")
x = np.linspace(0.0, 5.0, 400001)
print("  chi2(2) 密度在 x=1 处：公式 %.4f  指数密度(1/2 e^{-x/2}) %.4f"
      % (chi2_pdf(np.array([1.0]), 2)[0], 0.5 * math.exp(-0.5)))
xs = x[x <= 1.0]
print("  P(chi2(2)<=1)：数值积分 %.4f  1-e^{-0.5}=%.4f"
      % (trapz(chi2_pdf(xs, 2), xs), 1 - math.exp(-0.5)))

print("=== 实验 4：chi2(1) 与第 08 讲的密度对照 ===")
x = np.linspace(1e-6, 8, 200001)
f08 = np.exp(-x / 2) / np.sqrt(2 * math.pi * x)
print("  两种写法最大差 = %.2e" % np.max(np.abs(chi2_pdf(x, 1) - f08)))
print("  -> 第 08 讲的 Y=X^2（X~N(0,1)）正是 chi2(1)。")
