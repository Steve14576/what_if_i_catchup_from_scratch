# =====================================================================
# lec14-01 大数定律：样本平均的收敛与切比雪夫界（第 14 讲 §1 / §2）
# 规模纪律：多组重复模拟（每组 2000 次），目标 < 8 秒。
# 方法：
#   1) Exp(1)：n=10/100/1000 时样本均值的标准差 vs 1/sqrt(n)。
#   2) n=100、eps=0.2：P(|Xbar-1|>=0.2) 的实际值与切比雪夫界 0.25。
#   3) 柯西分布：样本均值不收敛（标准差估计随 n 不降）。
#   4) 指示变量：抛硬币频率趋于 0.5。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261214)
R = 2000          # 重复次数

print("=== 实验 1：Exp(1) 的样本均值标准差 ===")
for n in [10, 100, 1000]:
    means = np.array([np.mean(rng.exponential(1.0, n)) for _ in range(R)])
    print("  n=%4d：模拟 sd=%.4f  理论 1/sqrt(n)=%.4f"
          % (n, np.std(means), 1 / math.sqrt(n)))

print("=== 实验 2：n=100，eps=0.2 的偏离概率 ===")
n, eps = 100, 0.2
means = np.array([np.mean(rng.exponential(1.0, n)) for _ in range(20000)])
print("  模拟 P(|Xbar-1|>=0.2)=%.4f" % np.mean(np.abs(means - 1) >= eps))
print("  切比雪夫上界 = sigma^2/(n eps^2) = 1/(100*0.04) = %.4f" % (1 / (n * eps ** 2)))
print("  -> 界是对的，但比实际大很多（只用到了方差）。")

print("=== 实验 3：柯西分布（期望不存在） ===")
for n in [10, 1000, 10000]:
    means = np.array([np.mean(rng.standard_cauchy(n)) for _ in range(R)])
    print("  n=%5d：样本均值的 10%%/50%%/90%% 分位点 = %.2f / %.2f / %.2f"
          % (n, np.quantile(means, 0.1), np.quantile(means, 0.5),
             np.quantile(means, 0.9)))
print("  -> 分位点几乎不随 n 收窄；大数定律的前提不满足。")

print("=== 实验 4：抛硬币频率 ===")
for n in [100, 10000, 1000000]:
    flips = rng.integers(0, 2, n)
    print("  n=%7d：频率=%.4f（偏离 0.5：%.4f）"
          % (n, np.mean(flips), abs(np.mean(flips) - 0.5)))
print("  -> 偏离量大致按 1/sqrt(n) 缩小。")
