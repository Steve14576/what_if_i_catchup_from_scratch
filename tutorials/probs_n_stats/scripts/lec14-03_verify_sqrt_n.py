# =====================================================================
# lec14-03 sqrt(n) 缩放与 CLT 近似精度（第 14 讲 §3.3 / §4）
# 规模纪律：多组重复模拟，目标 < 8 秒。
# 方法：
#   1) Exp(1)：n=100/400/1600 时 S_n 的标准差（理论 sqrt(n)）
#      与 Xbar 的标准差（理论 1/sqrt(n)）。
#   2) eps=0.2：n=10/30/100/300 时，P(|Xbar-1|>=eps) 的模拟值、
#      CLT 近似 2(1-Phi(eps*sqrt(n))) 与切比雪夫界 1/(n eps^2)。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261214)
R = 5000


def phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


print("=== 实验 1：sqrt(n) 缩放 ===")
for n in [100, 400, 1600]:
    sums = np.array([rng.exponential(1.0, n).sum() for _ in range(R)])
    means = sums / n
    print("  n=%4d：sd(S_n)=%.3f（理论 %.1f）  sd(Xbar)=%.4f（理论 %.4f）"
          % (n, np.std(sums), math.sqrt(n), np.std(means), 1 / math.sqrt(n)))
print("  -> 和的波动按 sqrt(n) 增长，均值的波动按 1/sqrt(n) 缩小。")

print("=== 实验 2：偏离概率：模拟 vs CLT 近似 vs 切比雪夫界 ===")
eps = 0.2
print("  n      模拟       CLT 近似     切比雪夫界")
for n in [10, 30, 100, 300]:
    means = np.array([np.mean(rng.exponential(1.0, n)) for _ in range(R)])
    sim = np.mean(np.abs(means - 1) >= eps)
    clt = 2 * (1 - phi(eps * math.sqrt(n)))
    cheb = 1 / (n * eps ** 2)
    print("  %-4d   %.4f     %.4f       %.4f" % (n, sim, clt, min(cheb, 1.0)))
print("  -> n 越大，CLT 近似越准；切比雪夫始终偏保守。")
