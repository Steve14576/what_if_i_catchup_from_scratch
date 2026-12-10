# =====================================================================
# lec15-03 t 与 F 分布：分位点、均值、倒数关系（第 15 讲 §3 / §4）
# 规模纪律：100 万次模拟，目标 < 8 秒。
# 方法：
#   1) t(df) 的 0.975 分位点：df=5 应约 2.571，df=30 约 2.042，正态 1.960。
#   2) F(df1,df2) 的均值 = df2/(df2-2)（df2>2）；df1=5, df2=10 应 1.25。
#   3) 1/F(df1,df2) ~ F(df2,df1)：用分位点对照。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261215)
R = 1000000


def t_sample(df):
    z = rng.normal(0.0, 1.0, R)
    u = (rng.normal(0.0, 1.0, (R, df)) ** 2).sum(axis=1)
    return z / np.sqrt(u / df)


print("=== 实验 1：t 分布的尾部 ===")
for df in [1, 5, 30]:
    t = t_sample(df)
    print("  df=%2d：0.975 分位点=%.3f  0.90 分位点=%.3f"
          % (df, np.quantile(t, 0.975), np.quantile(t, 0.90)))
print("  正态：0.975 分位点=1.960，0.90 分位点=1.282")
print("  -> 自由度越小，尾部越厚；df=30 已接近正态。")

print("=== 实验 2：F 分布的均值 ===")
df1, df2 = 5, 10
u = (rng.normal(0.0, 1.0, (R, df1)) ** 2).sum(axis=1)
v = (rng.normal(0.0, 1.0, (R, df2)) ** 2).sum(axis=1)
f = (u / df1) / (v / df2)
print("  F(%d,%d)：模拟均值=%.4f（理论 %.4f）" % (df1, df2, np.mean(f), df2 / (df2 - 2)))
print("  模拟中位数=%.3f（右偏，均值大于中位数）" % np.median(f))

print("=== 实验 3：1/F 的倒数关系 ===")
rev = (v / df2) / (u / df1)      # 这是 F(10,5)
print("  1/F(5,10) 的 0.95 分位点=%.3f" % np.quantile(1 / f, 0.95))
print("  F(10,5) 的 0.95 分位点=%.3f（应与之接近，因 1/F 服从 F(10,5)）"
      % np.quantile(rev, 0.95))
print("  F(5,10) 的 0.05 分位点=%.3f，其倒数=%.3f"
      % (np.quantile(f, 0.05), 1 / np.quantile(f, 0.05)))
print("  -> 查表恒等式：F_{d1,d2}(1-alpha) = 1 / F_{d2,d1}(alpha)。")
