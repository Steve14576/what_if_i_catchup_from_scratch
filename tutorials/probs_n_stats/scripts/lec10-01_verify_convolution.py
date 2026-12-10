# =====================================================================
# lec10-01 卷积：两个均匀分布相加、两个正态相加（第 10 讲 §2）
# 规模纪律：数值积分 + 100 万次模拟，目标 < 8 秒。
# 方法：
#   X,Y 独立同分布 U(0,1)，Z=X+Y。
#   理论：f_Z(z)=z (0<z<1)，=2-z (1<=z<2)；F_Z(z)=z^2/2 (z<1)，
#         =1-(2-z)^2/2 (1<=z<2)。
#   1) 分段积分核对总面积为 1。
#   2) 核对 F_Z(0.5)=0.125、F_Z(1.5)=0.875。
#   3) 用分位点反解与模拟对照。
#   4) 正态：N(0,1)+N(0,1) ~ N(0,2)，核对尺度与 P(Z<1)。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261210)


def trapz(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


def fz(z):
    if z <= 0 or z >= 2:
        return 0.0
    return z if z < 1 else 2 - z


def Fz(z):
    if z <= 0:
        return 0.0
    if z < 1:
        return z * z / 2
    if z < 2:
        return 1 - (2 - z) ** 2 / 2
    return 1.0


def inv_Fz(q):
    """反解 F_Z(z)=q：利用分段解析式，再二分微调。"""
    lo, hi = 0.0, 2.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if Fz(mid) < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


print("=== 实验 1：f_Z(z) 的归一化与分布函数 ===")
z1 = np.linspace(0.0, 1.0, 200001)
z2 = np.linspace(1.0, 2.0, 200001)
area = trapz(z1, z1) + trapz(2 - z2, z2)
print("  分段积分：int_0^1 z dz + int_1^2 (2-z) dz = %.6f（理论 1）" % area)
for zz in [0.5, 1.0, 1.5]:
    print("  F_Z(%.1f)=%.4f" % (zz, Fz(zz)))

print("=== 实验 2：模拟对照 ===")
n = 1000000
x = rng.random(n)
y = rng.random(n)
s = x + y
print("  P(Z<0.5): 模拟=%.4f  理论=%.4f" % (np.mean(s < 0.5), Fz(0.5)))
print("  P(Z<1.5): 模拟=%.4f  理论=%.4f" % (np.mean(s < 1.5), Fz(1.5)))
for q in [0.1, 0.5, 0.9]:
    print("    分位点 %.1f：模拟=%.4f  理论=%.4f"
          % (q, np.quantile(s, q), inv_Fz(q)))
print("  -> 结论：两个均匀相加不是均匀，密度是三角形（先升后降）。")

print("=== 实验 3：两个独立正态相加 ===")
a = rng.normal(0.0, 1.0, n)
b = rng.normal(0.0, 1.0, n)
t = a + b
print("  和的样本平均=%.4f  样本标准差=%.4f（理论 0 与 sqrt(2)=%.4f）"
      % (np.mean(t), np.std(t), math.sqrt(2)))
p = 0.5 * (1 + math.erf(1 / math.sqrt(2) / math.sqrt(2)))
print("  P(和<1): 模拟=%.4f  理论 Phi(1/sqrt(2))=%.4f" % (np.mean(t < 1), p))
print("  -> 结论：独立正态相加仍是正态，尺度按平方相加（第 07 讲）。")

print("=== 实验 4：两个独立 Exp(1) 相加 ===")
ex1 = rng.exponential(1.0, n)
ex2 = rng.exponential(1.0, n)
se = ex1 + ex2
# 理论：f_Z(z)=z e^{-z}（z>0），F_Z(z)=1-(1+z)e^{-z}
theory_F1 = 1 - 2 * math.exp(-1)
print("  f_Z(z)=z e^{-z} 在 (0,10) 上积分 = %.6f"
      % trapz(np.linspace(0, 10, 400001) * np.exp(-np.linspace(0, 10, 400001)),
              np.linspace(0, 10, 400001)))
print("  P(Z<=1): 模拟=%.4f  理论 1-2/e=%.4f" % (np.mean(se <= 1), theory_F1))
# 用二分法解 F(z)=1-(1+z)e^{-z}=0.5
def Fe(z):
    return 1 - (1 + z) * math.exp(-z)

lo, hi = 0.0, 20.0
for _ in range(200):
    mid = (lo + hi) / 2
    if Fe(mid) < 0.5:
        lo = mid
    else:
        hi = mid
med_theory = (lo + hi) / 2
print("  模拟中位数=%.4f  ？ 理论解（二分法）=%.4f"
      % (np.quantile(se, 0.5), med_theory))
print("  -> 结论：两个 Exp(1) 相加不是指数，而是 Gamma(2,1)；密度峰值不在 0。")
