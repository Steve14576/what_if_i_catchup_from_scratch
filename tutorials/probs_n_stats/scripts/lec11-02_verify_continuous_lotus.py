# =====================================================================
# lec11-02 连续分布的期望、LOTUS 与“期望可能不存在”（第 11 讲 §3 / §4）
# 规模纪律：数值积分 + 100 万次模拟，目标 < 8 秒。
# 方法：
#   1) U(0,1)：E[X]=1/2，E[X^2]=1/3，E[e^X]=e-1。
#   2) Exp(1)：E[X]=1；N(3,4)：E[X]=3。数值积分对照。
#   3) LOTUS 交叉核对：N(0,1) 下 E[X^2] 用 LOTUS 得 1；
#      用第 08 讲的 Y=X^2 密度再算 E[Y]，也应得 1。
#   4) 存在性：U(0,1) 下 E[1/X]=int_eps^1 dx/x = ln(1/eps)，
#      随 eps 变小无界增长 -> 期望不存在。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261211)


def trapz(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


print("=== 实验 1：U(0,1) 的三个期望 ===")
xs = np.linspace(0.0, 1.0, 400001)
print("  E[X]   = int_0^1 x dx        = %.6f（理论 1/2）" % trapz(xs, xs))
print("  E[X^2] = int_0^1 x^2 dx      = %.6f（理论 1/3）" % trapz(xs ** 2, xs))
print("  E[e^X] = int_0^1 e^x dx      = %.6f（理论 e-1=%.6f）"
      % (trapz(np.exp(xs), xs), math.e - 1))
u = rng.random(1000000)
print("  模拟：E[X]=%.4f  E[X^2]=%.4f  E[e^X]=%.4f"
      % (np.mean(u), np.mean(u ** 2), np.mean(np.exp(u))))
print("  对照：e^{E[X]}=%.4f 与 E[e^X]=%.4f 不相等 -> E[g(X)] != g(E[X])"
      % (math.exp(0.5), math.e - 1))

print("=== 实验 2：指数与正态 ===")
t = np.linspace(0.0, 50.0, 400001)
print("  Exp(1)：int_0^50 x e^{-x} dx = %.4f（理论 1）"
      % trapz(t * np.exp(-t), t))
xx = np.linspace(-20.0, 26.0, 400001)
f = np.exp(-(xx - 3) ** 2 / 8) / (2 * math.sqrt(2 * math.pi))   # N(3, 2^2)
print("  N(3,4)：int x f(x) dx = %.4f（理论 3）" % trapz(xx * f, xx))

print("=== 实验 3：LOTUS 与“先求分布”两条路对账 ===")
z = np.linspace(-10, 10, 400001)
phi = np.exp(-z ** 2 / 2) / math.sqrt(2 * math.pi)
print("  LOTUS：E[X^2] = int x^2 phi(x) dx = %.4f" % trapz(z ** 2 * phi, z))
yy = np.linspace(1e-10, 40.0, 400001)
f_y = np.exp(-yy / 2) / np.sqrt(2 * math.pi * yy)   # 第 08 讲的 chi^2(1) 密度
print("  用 Y=X^2 的密度：E[Y] = int y f_Y(y) dy = %.4f" % trapz(yy * f_y, yy))
print("  -> 两条路都是 1，LOTUS 省掉了求分布这一步。")

print("=== 实验 4：期望可能不存在 ===")
for eps in [1e-2, 1e-4, 1e-6, 1e-8]:
    print("  E[1/X] 的截断积分 int_%.0e^1 dx/x = ln(1/eps) = %.2f"
          % (eps, math.log(1 / eps)))
print("  -> 截断越小越大，无上界；所以 U(0,1) 下 E[1/X] 不存在。")
