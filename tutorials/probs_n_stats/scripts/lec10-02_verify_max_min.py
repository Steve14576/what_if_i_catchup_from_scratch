# =====================================================================
# lec10-02 极值分布：max / min（第 10 讲 §3）
# 规模纪律：数值积分 + 100 万次模拟，目标 < 6 秒。
# 方法：
#   1) X,Y 独立同分布 U(0,1)：
#      M=max(X,Y)：F_M(z)=z^2，f_M(z)=2z；
#      N=min(X,Y)：F_N(z)=1-(1-z)^2，f_N(z)=2(1-z)。
#      核对 P(M<0.5)=0.25、P(N>0.5)=0.25。
#   2) 元件寿命例子：X,Y 独立 Exp(1)。
#      串联（=min）：P(N>t)=e^{-2t}，即 N~Exp(2)；
#      并联冗余（=max）：F_M(t)=(1-e^{-t})^2，f_M(t)=2e^{-t}(1-e^{-t})。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261210)


def trapz(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


print("=== 实验 1：两个 U(0,1) 的 max 与 min ===")
n = 1000000
x = rng.random(n)
y = rng.random(n)
mx = np.maximum(x, y)
mn = np.minimum(x, y)
print("  max 密度 f_M(z)=2z：积分=%.6f；min 密度 f_N(z)=2(1-z)：积分=%.6f"
      % (trapz(2 * np.linspace(0, 1, 200001), np.linspace(0, 1, 200001)),
         trapz(2 * (1 - np.linspace(0, 1, 200001)), np.linspace(0, 1, 200001))))
print("  P(M<0.5): 模拟=%.4f  理论 0.25" % np.mean(mx < 0.5))
print("  P(N>0.5): 模拟=%.4f  理论 0.25" % np.mean(mn > 0.5))
for q in [0.25, 0.5, 0.75]:
    print("    分位点 %.2f：max 模拟=%.4f（理论 sqrt(q)=%.4f）  min 模拟=%.4f（理论 1-sqrt(1-q)=%.4f）"
          % (q, np.quantile(mx, q), math.sqrt(q),
             np.quantile(mn, q), 1 - math.sqrt(1 - q)))
print("  -> 结论：max 偏大、min 偏小；两者分布不同但都由同一个联合分布导出。")

print("=== 实验 2：两个独立 Exp(1) 元件的串联与并联 ===")
ex = rng.exponential(1.0, n)
ey = rng.exponential(1.0, n)
mn2 = np.minimum(ex, ey)
mx2 = np.maximum(ex, ey)
print("  串联寿命 N=min：P(N>1) 模拟=%.4f  理论 e^{-2}=%.4f"
      % (np.mean(mn2 > 1), math.exp(-2)))
print("  并联寿命 M=max：P(M<1) 模拟=%.4f  理论 (1-e^{-1})^2=%.4f"
      % (np.mean(mx2 < 1), (1 - math.exp(-1)) ** 2))
t = np.linspace(0, 10, 400001)
print("  min 的密度 2e^{-2t} 积分(0..10)=%.6f" % trapz(2 * np.exp(-2 * t), t))
print("  max 的密度 2e^{-t}(1-e^{-t}) 积分(0..10)=%.6f"
      % trapz(2 * np.exp(-t) * (1 - np.exp(-t)), t))
print("  -> 结论：串联=min，寿命速率翻倍；并联=max，分布不再是指数。")
