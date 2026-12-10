# =====================================================================
# lec12-01 常见分布的方差：理论与模拟（第 12 讲 §2 / §4）
# 规模纪律：100 万次模拟，目标 < 6 秒。
# 方法：用 Var(X)=E[X^2]-(EX)^2 算理论值，再用样本方差对照。
#   离散：两骰子之和、二项 B(10,0.3)、泊松(3)、几何 G(0.2)
#   连续：U(0,1)、Exp(1)、N(3,2^2)
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261212)
n = 1000000

print("=== 实验 1：两骰子之和 ===")
pmf = {}
for a in range(1, 7):
    for b in range(1, 7):
        pmf[a + b] = pmf.get(a + b, 0) + 1 / 36
E = sum(k * p for k, p in pmf.items())
E2 = sum(k * k * p for k, p in pmf.items())
print("  E=%.4f  E[X^2]=%.4f  Var=%.4f（理论 35/6=%.4f）"
      % (E, E2, E2 - E * E, 35 / 6))
d = rng.integers(1, 7, n) + rng.integers(1, 7, n)
print("  模拟方差=%.4f" % np.var(d))

print("=== 实验 2：二项 B(10,0.3) ===")
p = 0.3
ps = [math.comb(10, k) * p ** k * (1 - p) ** (10 - k) for k in range(11)]
E = sum(k * ps[k] for k in range(11))
E2 = sum(k * k * ps[k] for k in range(11))
print("  E=%.4f  Var=%.4f（理论 np(1-p)=%.4f）" % (E, E2 - E * E, 10 * p * (1 - p)))
print("  模拟方差=%.4f" % np.var(rng.binomial(10, p, n)))

print("=== 实验 3：泊松 P(3) ===")
lam = 3.0
ps = [math.exp(-lam) * lam ** k / math.factorial(k) for k in range(80)]
E = sum(k * ps[k] for k in range(80))
E2 = sum(k * k * ps[k] for k in range(80))
print("  E=%.4f  Var=%.4f（理论 lambda=%.4f）" % (E, E2 - E * E, lam))
print("  模拟方差=%.4f" % np.var(rng.poisson(lam, n)))

print("=== 实验 4：几何 G(0.2) ===")
p = 0.2
ks = np.arange(1, 5000)
ps = (1 - p) ** (ks - 1) * p
E = float(np.sum(ks * ps))
E2 = float(np.sum(ks * ks * ps))
print("  E=%.4f  Var=%.4f（理论 (1-p)/p^2=%.4f）" % (E, E2 - E * E, (1 - p) / p ** 2))
print("  模拟方差=%.4f" % np.var(rng.geometric(p, n)))

print("=== 实验 5：连续分布（数值积分） ===")


def trapz(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


x = np.linspace(0.0, 1.0, 400001)
E = trapz(x, x)
E2 = trapz(x ** 2, x)
print("  U(0,1)：Var=%.6f（理论 1/12=%.6f）；模拟=%.4f"
      % (E2 - E * E, 1 / 12, np.var(rng.random(n))))

t = np.linspace(0.0, 60.0, 400001)
E = trapz(t * np.exp(-t), t)
E2 = trapz(t * t * np.exp(-t), t)
print("  Exp(1)：Var=%.6f（理论 1）；模拟=%.4f"
      % (E2 - E * E, np.var(rng.exponential(1.0, n))))

z = np.linspace(-20.0, 26.0, 400001)
f = np.exp(-(z - 3) ** 2 / 8) / (2 * math.sqrt(2 * math.pi))
E = trapz(z * f, z)
E2 = trapz(z * z * f, z)
print("  N(3,4)：Var=%.6f（理论 4）；模拟=%.4f"
      % (E2 - E * E, np.var(rng.normal(3.0, 2.0, n))))

print("=== 实验 6：三阶、四阶中心矩（偏度与峰度） ===")
t = np.linspace(0.0, 80.0, 800001)
fe = np.exp(-t)
mu = 1.0
m3 = trapz((t - mu) ** 3 * fe, t)
m4 = trapz((t - mu) ** 4 * fe, t)
print("  Exp(1)：mu3=%.4f（偏度=mu3/sigma^3）=%.4f" % (m3, m3))
print("  Exp(1)：mu4=%.4f（峰度=mu4/sigma^4）=%.4f" % (m4, m4))

z = np.linspace(-12.0, 12.0, 800001)
phi = np.exp(-z ** 2 / 2) / math.sqrt(2 * math.pi)
print("  N(0,1)：mu3=%.6f（奇函数）" % trapz(z ** 3 * phi, z))
print("  N(0,1)：mu4=%.6f（理论 3）" % trapz(z ** 4 * phi, z))
print("  -> 偏度戳不对称，峰度戳尾部厚薄；正态的峰度是 3。")

print("=== 对照表 ===")
print("  分布              理论 Var   模拟 Var")
print("  两骰子之和         %.4f     %.4f" % (35 / 6, np.var(d)))
print("  二项 B(10,0.3)    %.4f     %.4f" % (2.1, np.var(rng.binomial(10, 0.3, n))))
print("  泊松 P(3)         %.4f     %.4f" % (3.0, np.var(rng.poisson(3.0, n))))
print("  几何 G(0.2)       %.4f     %.4f" % (20.0, np.var(rng.geometric(0.2, n))))
print("  均匀 U(0,1)       %.4f     %.4f" % (1 / 12, np.var(rng.random(n))))
print("  指数 Exp(1)       %.4f     %.4f" % (1.0, np.var(rng.exponential(1.0, n))))
print("  正态 N(3,4)       %.4f     %.4f" % (4.0, np.var(rng.normal(3.0, 2.0, n))))
