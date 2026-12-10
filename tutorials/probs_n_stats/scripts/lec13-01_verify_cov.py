# =====================================================================
# lec13-01 协方差与相关系数的计算（第 13 讲 §1 / §2）
# 规模纪律：100 万次模拟，目标 < 6 秒。
# 方法：
#   1) 两骰子：X=第一枚，Y=两枚之和。Cov(X,Y)=Var(X)=35/12，
#      rho=1/sqrt(2)=0.7071。
#   2) U(-1,1) 与 X^2：Cov=0（对称性）。
#   3) 独立正态 X~N(3,4)、Y~N(1,9)：Cov(X+Y, X-Y)=VarX-VarY=-5。
#   4) U(0,1) 与 X^2：Cov=1/12，Var(X+Y) 对账。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261213)
n = 1000000

print("=== 实验 1：两骰子的协方差与相关系数 ===")
pmf = {}
for a in range(1, 7):
    for b in range(1, 7):
        pmf[(a, a + b)] = pmf.get((a, a + b), 0) + 1 / 36
EX = sum(x * p for (x, y), p in pmf.items())
EY = sum(y * p for (x, y), p in pmf.items())
EXY = sum(x * y * p for (x, y), p in pmf.items())
EX2 = sum(x * x * p for (x, y), p in pmf.items())
EY2 = sum(y * y * p for (x, y), p in pmf.items())
cov = EXY - EX * EY
sx = math.sqrt(EX2 - EX * EX)
sy = math.sqrt(EY2 - EY * EY)
print("  E[X]=%.4f E[Y]=%.4f Cov=%.4f（理论 35/12=2.9167）" % (EX, EY, cov))
print("  rho=%.4f（理论 1/sqrt(2)=0.7071）" % (cov / (sx * sy)))
d1 = rng.integers(1, 7, n)
d2 = rng.integers(1, 7, n)
print("  模拟 Cov=%.4f  rho=%.4f"
      % (np.cov(d1, d1 + d2, bias=True)[0, 1],
         np.corrcoef(d1, d1 + d2)[0, 1]))

print("=== 实验 2：对称性与平方（U(-1,1)，Y=X^2） ===")
x = rng.uniform(-1.0, 1.0, n)
y = x ** 2
print("  Cov=%.4f（理论 0）  rho=%.4f" % (np.cov(x, y, bias=True)[0, 1],
                                        np.corrcoef(x, y)[0, 1]))

print("=== 实验 3：Cov(X+Y, X-Y)=VarX-VarY ===")
a = rng.normal(3.0, 2.0, n)
b = rng.normal(1.0, 3.0, n)
print("  理论 VarX-VarY=4-9=-5")
print("  模拟 Cov(X+Y, X-Y)=%.4f"
      % np.cov(a + b, a - b, bias=True)[0, 1])

print("=== 实验 4：U(0,1) 与 X^2 的协方差、和的方差 ===")
u = rng.random(n)
v = u ** 2
cov_uv = np.cov(u, v, bias=True)[0, 1]
print("  Cov(U,U^2) 模拟=%.4f（理论 1/12=%.4f）" % (cov_uv, 1 / 12))
print("  Var(U)=%.4f  Var(U^2)=%.4f" % (np.var(u), np.var(v)))
print("  Var(U+U^2)=%.4f  VarU+VarU^2+2Cov=%.4f"
      % (np.var(u + v), np.var(u) + np.var(v) + 2 * cov_uv))
print("  -> 和的方差公式在相关情形下必须保留 2Cov 项。")
