# =====================================================================
# lec17-03 MSE 分解与一致性（第 17 讲 §3 / §4）
# 规模纪律：20 万次模拟，目标 < 6 秒。
# 方法：
#   1) 均匀 U(0,1)：MLE=max 的偏差、方差、MSE；
#      MOM=2*Xbar 的 MSE；比较 n=2/5/10/20。
#   2) 一致性：Xbar 的 MSE 随 n 按 1/n 缩小。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import numpy as np

rng = np.random.default_rng(seed=20261217)
R = 200000

print("=== 实验 1：均匀 U(0,1) 的 MSE 对比（理论值） ===")
print("  n    MLE 偏差       MLE 方差      MLE MSE     MOM MSE")
for n in [2, 5, 10, 20]:
    bias = -1 / (n + 1)
    var = n / ((n + 1) ** 2 * (n + 2))
    mse_mle = var + bias ** 2
    mse_mom = 1 / (3 * n)
    print("  %-3d  %.4f        %.5f       %.5f     %.5f"
          % (n, bias, var, mse_mle, mse_mom))
print("  -> n=2 时两者持平；n>2 后 MLE 的 MSE 更小（虽有偏）。")

print("=== 实验 2：模拟核对 n=5 ===")
n = 5
x = rng.uniform(0.0, 1.0, (R, n))
mle = x.max(axis=1)
mom = 2 * x.mean(axis=1)
print("  MLE：偏差=%.4f  MSE=%.5f（理论 -0.1667 / %.5f）"
      % (np.mean(mle) - 1, np.mean((mle - 1) ** 2), 2 / ((n + 1) * (n + 2))))
print("  MOM：偏差=%.4f  MSE=%.5f（理论 0 / %.5f）"
      % (np.mean(mom) - 1, np.mean((mom - 1) ** 2), 1 / (3 * n)))

print("=== 实验 3：一致性——MSE 随 n 缩小 ===")
for n in [10, 100, 1000]:
    y = rng.normal(0.0, 1.0, (R, n))
    xbar = y.mean(axis=1)
    print("  n=%4d：Var(Xbar)=%.5f（理论 1/n=%.5f）"
          % (n, np.var(xbar), 1 / n))
print("  -> 方差趋于 0，且无偏，故依概率收敛（一致）。")
