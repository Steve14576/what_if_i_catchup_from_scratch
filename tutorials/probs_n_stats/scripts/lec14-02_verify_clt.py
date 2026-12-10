# =====================================================================
# lec14-02 中心极限定理：三种原始分布都趋近正态（第 14 讲 §3）
# 规模纪律：每组 1 万次重复，目标 < 10 秒。
# 方法：
#   对 U(0,1)、Exp(1)、双峰混合（0.5*N(-2,1)+0.5*N(2,1)），
#   n=30，计算标准化和 Z=(S_n-n*mu)/(sigma*sqrt(n))，
#   与 N(0,1) 比较分位点与 P(Z<=1)。
#   另：二项 B(100,0.3) 的正态近似（含/不含连续性修正）与精确值。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261214)
R = 20000
n = 30


def phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def sample_z(kind, size):
    if kind == "uniform":
        s = rng.random((size, n)).sum(axis=1)
        mu, sd = 0.5, math.sqrt(1 / 12)
    elif kind == "exponential":
        s = rng.exponential(1.0, (size, n)).sum(axis=1)
        mu, sd = 1.0, 1.0
    else:
        signs = rng.integers(0, 2, (size, n)) * 2 - 1   # +-1 各半
        obs = rng.normal(0.0, 1.0, (size, n)) + 2.0 * signs
        s = obs.sum(axis=1)
        mu, sd = 0.0, math.sqrt(5.0)
    return (s - n * mu) / (sd * math.sqrt(n))


print("=== 实验 1：三种原始分布的标准化和（n=30） ===")
for kind in ["uniform", "exponential", "bimodal"]:
    z = sample_z(kind, R)
    print("  %-12s：分位点 0.1/0.5/0.9 = %.3f / %.3f / %.3f（标准正态 -1.282/0/1.282）"
          % (kind, np.quantile(z, 0.1), np.quantile(z, 0.5), np.quantile(z, 0.9)))
    print("                 P(Z<=1)=%.4f（理论 0.8413）" % np.mean(z <= 1))
print("  -> 三种形状完全不同的原始分布，标准化和都接近标准正态。")

print("=== 实验 2：二项 B(100,0.3) 的正态近似 ===")
p = 0.3
exact = sum(math.comb(100, k) * p ** k * (1 - p) ** (100 - k) for k in range(36))
mu, sd = 100 * p, math.sqrt(100 * p * (1 - p))
print("  精确 P(X<=35)=%.4f" % exact)
print("  正态近似（无修正）：Phi((35-30)/%.4f)=%.4f" % (sd, phi(5 / sd)))
print("  正态近似（连续性修正）：Phi((35.5-30)/%.4f)=%.4f" % (sd, phi(5.5 / sd)))
print("  -> 离散变量加 0.5 修正后更接近精确值。")
