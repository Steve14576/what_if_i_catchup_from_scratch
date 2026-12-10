# =====================================================================
# lec19-01 z 检验、t 检验与 p 值（第 19 讲 §1 / §3 / §4）
# 规模纪律：20 万次模拟，目标 < 8 秒。
# 方法：
#   1) sigma 已知：xbar=1020 与 1008，n=25，算 z 与双侧 p。
#   2) sigma 未知：n=10, xbar=1020, S=52，算 t 与双侧 p（数值积分）。
#   3) H0 下 p 值的分布：P(p<0.05) 应约 0.05。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261219)


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def trap(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


def t_pdf(x, df):
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    return c * (1 + x ** 2 / df) ** (-(df + 1) / 2)


def t_two_sided_p(t, df):
    x = np.linspace(abs(t), 200.0, 400001)
    return 2 * trap(t_pdf(x, df), x)


print("=== 实验 1：sigma 已知的 z 检验（n=25, sigma=50） ===")
n, sigma, mu0 = 25, 50.0, 1000.0
se = sigma / math.sqrt(n)
for xbar in [1008.0, 1020.0]:
    z = (xbar - mu0) / se
    p = 2 * (1 - phi(abs(z)))
    print("  xbar=%.0f：z=%.3f  双侧 p=%.4f" % (xbar, z, p))
print("  -> 1008 不拒绝（p=0.424）；1020 在 0.05 下拒绝（p=0.0455）。")

print("=== 实验 2：sigma 未知的 t 检验（n=10, S=52） ===")
n, s, xbar = 10, 52.0, 1020.0
t = (xbar - mu0) / (s / math.sqrt(n))
print("  t=%.3f  df=%d  双侧 p=%.4f" % (t, n - 1, t_two_sided_p(t, n - 1)))
print("  临界值 t(9,0.975)=2.262 -> 不拒绝")

print("=== 实验 3：H0 下 p 值近似均匀 ===")
R, n = 200000, 25
x = rng.normal(mu0, sigma, (R, n))
xb = x.mean(axis=1)
zz = (xb - mu0) / (sigma / math.sqrt(n))
pp = 2 * (1 - np.array([phi(abs(v)) for v in zz[:50000]]))
print("  P(p<0.05)=%.4f  P(p<0.10)=%.4f（理论 0.05 / 0.10）"
      % (np.mean(pp < 0.05), np.mean(pp < 0.10)))
