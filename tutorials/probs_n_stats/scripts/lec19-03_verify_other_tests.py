# =====================================================================
# lec19-03 方差检验、双样本 t 检验、多重比较（第 19 讲 §4 / §5）
# 规模纪律：20 万族 × 20 次检验，目标 < 10 秒。
# 方法：
#   1) 方差检验：n=10, S^2=2704, H0: sigma^2=2500 -> chi2 与双侧 p。
#   2) 双样本 t：差=28, Sp=50.04, n1=n2=10 -> t 与双侧 p。
#   3) 多重比较：20 个独立 H0 检验，看族错误率与 Bonferroni。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261219)


def trap(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


def chi2_pdf(x, k):
    return np.where(x > 0,
                    x ** (k / 2 - 1) * np.exp(-x / 2)
                    / (2 ** (k / 2) * math.gamma(k / 2)), 0.0)


def t_pdf(x, df):
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    return c * (1 + x ** 2 / df) ** (-(df + 1) / 2)


print("=== 实验 1：方差检验（n=10, S^2=2704, H0: 2500） ===")
n, s2, s20 = 10, 2704.0, 2500.0
stat = (n - 1) * s2 / s20
x = np.linspace(1e-9, stat, 400001)
cdf = trap(chi2_pdf(x, n - 1), x)
p = 2 * min(cdf, 1 - cdf)
print("  chi2=%.3f  df=%d  CDF=%.4f  双侧 p=%.4f" % (stat, n - 1, cdf, p))
print("  -> 不拒绝（p 远大于 0.05）")

print("=== 实验 2：双样本 t 检验（差=28, Sp=50.04） ===")
diff, sp, n1, n2 = 28.0, 50.04, 10, 10
se = sp * math.sqrt(1 / n1 + 1 / n2)
t = diff / se
xx = np.linspace(abs(t), 200.0, 400001)
p = 2 * trap(t_pdf(xx, n1 + n2 - 2), xx)
print("  t=%.3f  df=%d  双侧 p=%.4f" % (t, n1 + n2 - 2, p))
print("  -> 与区间 [-19.02, 75.02] 包含 0 一致：不拒绝。")

print("=== 实验 3：多重比较（20 个独立检验） ===")
R, m = 200000, 20
z = rng.normal(0.0, 1.0, (R, m))
pv = np.vectorize(lambda v: math.erfc(abs(v) / math.sqrt(2)))(z)
fam = np.any(pv < 0.05, axis=1)
print("  族错误率 P(至少一个 p<0.05)=%.4f（理论 1-0.95^20=%.4f）"
      % (np.mean(fam), 1 - 0.95 ** m))
print("  Bonferroni 后仍误拒的比例=%.4f（门槛 0.05/20=0.0025）"
      % np.mean(np.any(pv < 0.05 / m, axis=1)))
