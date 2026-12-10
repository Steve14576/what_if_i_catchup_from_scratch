# =====================================================================
# lec15-02 正态总体的抽样分布定理（第 15 讲 §5）
# 规模纪律：100 万次模拟，目标 < 8 秒。
# 方法：X1..Xn iid N(1000, 50^2)，n=10。
#   1) Xbar 的标准差 = sigma/sqrt(n)。
#   2) (n-1)S^2/sigma^2 的均值 n-1、方差 2(n-1)。
#   3) Xbar 与 S^2 的相关系数 ~ 0（独立）。
#   4) T=(Xbar-mu)/(S/sqrt(n)) 的分位点与 t(n-1)、正态对照。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261215)
R = 1000000
n = 10
mu, sigma = 1000.0, 50.0

print("=== 实验 1：Xbar 与 S^2 的抽样分布 ===")
x = rng.normal(mu, sigma, (R, n))
xbar = x.mean(axis=1)
s2 = x.var(axis=1, ddof=1)
print("  Xbar：均值=%.3f（理论 %.1f）  标准差=%.3f（理论 %.3f）"
      % (np.mean(xbar), mu, np.std(xbar), sigma / math.sqrt(n)))
print("  (n-1)S^2/sigma^2：均值=%.3f（理论 %d）  方差=%.3f（理论 %d）"
      % (np.mean((n - 1) * s2 / sigma ** 2), n - 1,
         np.var((n - 1) * s2 / sigma ** 2), 2 * (n - 1)))
print("  Corr(Xbar, S^2)=%.4f（理论 0）" % np.corrcoef(xbar, s2)[0, 1])

print("=== 实验 2：t 统计量 ===")
tstat = (xbar - mu) / (np.sqrt(s2) / math.sqrt(n))
ref = rng.normal(0.0, 1.0, R) / np.sqrt(
    (rng.normal(0.0, 1.0, (R, n - 1)) ** 2).sum(axis=1) / (n - 1))
for q in [0.025, 0.5, 0.975]:
    print("  分位点 %.3f：t 统计量=%.3f  t(%d) 参考=%.3f  正态=%.3f"
          % (q, np.quantile(tstat, q), n - 1, np.quantile(ref, q),
             np.quantile(rng.normal(0, 1, R), q)))
print("  -> 用 S 替代 sigma 后，尾部比正态厚，必须用 t 分布。")

print("=== 实验 3：n 增大时 t 趋近正态 ===")
for nn in [5, 30, 200]:
    tt = rng.normal(0.0, 1.0, R) / np.sqrt(
        (rng.normal(0.0, 1.0, (R, nn)) ** 2).sum(axis=1) / nn)
    print("  n=%3d：t 的 97.5%% 分位点=%.3f（正态 1.960）"
          % (nn, np.quantile(tt, 0.975)))
