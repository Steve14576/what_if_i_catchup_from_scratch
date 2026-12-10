# =====================================================================
# lec16-03 两法对比：均匀分布的 MLE 与矩估计（第 16 讲 §4）
# 规模纪律：20 万次重复，目标 < 6 秒。
# 方法：theta=2，n=5；比较 MLE=max 与 MOM=2*xbar 的抽样表现，
#       并统计"矩估计小于样本最大值"（不可行）的比例。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import numpy as np

rng = np.random.default_rng(seed=20261216)
R = 200000
theta, n = 2.0, 5

x = rng.uniform(0.0, theta, (R, n))
mle = x.max(axis=1)
mom = 2 * x.mean(axis=1)

print("=== 均匀 U(0,2)，n=5 的两法对比 ===")
print("  MLE：均值=%.4f  标准差=%.4f" % (np.mean(mle), np.std(mle)))
print("  MOM：均值=%.4f  标准差=%.4f" % (np.mean(mom), np.std(mom)))
print("  MOM 小于样本最大值的比例（此时不可行）=%.4f" % np.mean(mom < mle))
print("  MOM 超过真值 2 的比例=%.4f" % np.mean(mom > theta))
print("  MLE 超过真值的比例=%.4f（不可能，max<=theta）" % np.mean(mle > theta))
print("  -> MLE 永远不会超出参数范围，但系统性偏低；MOM 平均来看接近真值，")
print("     但会给出不可能的估计，且波动更大。")

print("=== 对照：正态方差的 MLE（除以 n）与 S^2（除以 n-1） ===")
mu, sigma = 10.0, 2.0
y = rng.normal(mu, sigma, (R, 5))
mle_s2 = y.var(axis=1)
s2 = y.var(axis=1, ddof=1)
print("  真值 sigma^2=4")
print("  MLE 的平均值=%.4f（理论 %.4f）" % (np.mean(mle_s2), 4 * 4 / 5))
print("  S^2 的平均值=%.4f（理论 4）" % np.mean(s2))
print("  -> 分母 n 会系统性偏小；这是第 17 讲的主题。")
