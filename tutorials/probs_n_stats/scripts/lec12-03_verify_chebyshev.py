# =====================================================================
# lec12-03 切比雪夫不等式：界、紧性与与正态的对照（第 12 讲 §5）
# 规模纪律：小规模计算 + 100 万次模拟，目标 < 6 秒。
# 方法：
#   1) 打印 k=1..4 的切比雪夫下界 1-1/k^2 与正态精确值 2*Phi(k)-1。
#   2) 紧性：取 X=±k（各 1/(2k^2)）、0（1-1/k^2），则 Var=1，
#      P(|X|>=k)=1/k^2，恰好取等号；用模拟核对 k=2,3。
#   3) 轻尾反例：Exp(1)，P(|X-1|>=2)=P(X>=3)=e^{-3}，远小于界 1/4。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261212)


def phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


print("=== 实验 1：切比雪夫界 vs 正态精确值 ===")
print("  k    切比雪夫下界 P(|X-mu|<k sigma) >=      正态精确值")
for k in [1, 2, 3, 4]:
    bound = 1 - 1 / (k * k)
    exact = 2 * phi(k) - 1
    print("  %d      %.4f                                  %.4f"
          % (k, bound, exact))
print("  -> k=3 时切比雪夫只保证 88.89%，正态实际 99.73%。")

print("=== 实验 2：界是紧的（存在分布恰好取等） ===")
for k in [2, 3]:
    n = 1000000
    p_out = 1 / (k * k)
    # 先按 p_out 决定是否落在区间外，再等概率取 ±k
    outside = rng.random(n) < p_out
    sign = np.where(rng.random(n) < 0.5, -1.0, 1.0)
    x = np.where(outside, sign * k, 0.0)
    print("  k=%d：理论 P(|X|>=k)=%.4f  模拟=%.4f  Var 理论 1  模拟=%.4f"
          % (k, p_out, np.mean(np.abs(x) >= k), np.var(x)))
print("  -> 等号可达，说明 1/k^2 不能再改进（在最坏分布下）。")

print("=== 实验 3：轻尾分布下界很松（Exp(1)） ===")
n = 1000000
e = rng.exponential(1.0, n)
print("  P(|X-1|>=2)=P(X>=3): 模拟=%.4f  理论 e^{-3}=%.4f"
      % (np.mean(np.abs(e - 1) >= 2), math.exp(-3)))
print("  切比雪夫给的界：<= 1/4 = 0.2500")
print("  -> 界只用了 mu 与 sigma，所以必然保守；知道分布时应直接算。")
