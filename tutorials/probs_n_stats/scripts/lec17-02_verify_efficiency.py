# =====================================================================
# lec17-02 有效性：同为无偏，方差不同（第 17 讲 §2）
# 规模纪律：20 万次模拟，目标 < 6 秒。
# 方法：
#   1) 正态 N(0,1)，n=10：Xbar（Var=1/10）vs X1（Var=1），
#      以及 (Xbar+X1)/2（Var=(n+3)/(4n)）。
#   2) 均匀 U(0,1)，n=5：2*Xbar（Var=1/(3n)）vs
#      (n+1)/n*max（Var=1/(n(n+2))），后者更有效。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import numpy as np

rng = np.random.default_rng(seed=20261217)
R = 200000

print("=== 实验 1：正态均值的三个无偏估计（n=10） ===")
n = 10
x = rng.normal(0.0, 1.0, (R, n))
xbar = x.mean(axis=1)
x1 = x[:, 0]
mix = (xbar + x1) / 2
print("  Xbar：方差=%.5f（理论 0.1）" % np.var(xbar))
print("  X1  ：方差=%.5f（理论 1.0）" % np.var(x1))
print("  (Xbar+X1)/2：方差=%.5f（理论 (n+3)/(4n)=%.4f）"
      % (np.var(mix), (n + 3) / (4 * n)))
print("  -> 三者都无偏，Xbar 方差最小：效率最高。")

print("=== 实验 2：均匀 U(0,1) 的两个无偏估计（n=5） ===")
n = 5
y = rng.uniform(0.0, 1.0, (R, n))
mom = 2 * y.mean(axis=1)
mm = (n + 1) / n * y.max(axis=1)
print("  2*Xbar   ：方差=%.5f（理论 1/(3n)=%.5f）" % (np.var(mom), 1 / (3 * n)))
print("  (n+1)/n*max：方差=%.5f（理论 1/(n(n+2))=%.5f）"
      % (np.var(mm), 1 / (n * (n + 2))))
print("  相对效率（MOM 方差 / max 方差）=%.2f" % (np.var(mom) / np.var(mm)))
print("  -> “用均值”不一定最有效；极值在这里携带更多信息。")
