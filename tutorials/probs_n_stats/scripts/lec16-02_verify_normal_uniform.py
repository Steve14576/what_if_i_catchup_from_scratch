# =====================================================================
# lec16-02 正态 MLE 与均匀分布的两法对比（第 16 讲 §3.7 / §3.8 / §4）
# 规模纪律：小样本 + 网格搜索，目标 < 6 秒。
# 方法：
#   1) 正态样本：mu_hat=xbar，sigma2_hat=(1/n)sum(xi-xbar)^2（除以 n）。
#   2) 均匀 U(0,theta)：MLE = max xi；矩估计 = 2*xbar。
#      构造一组使矩估计小于 max 的样本（此时矩估计不可行）。
#   3) 用网格搜索验证均匀 MLE 在边界。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

print("=== 实验 1：正态样本的 MLE ===")
x = np.array([9.8, 10.2, 10.1, 9.9, 10.3])
n = len(x)
mu_hat = x.mean()
s2_hat = ((x - mu_hat) ** 2).mean()
print("  样本 %s" % x.tolist())
print("  mu_hat=%.4f  sigma2_hat=%.4f（分母 n）  S^2=%.4f（分母 n-1）"
      % (mu_hat, s2_hat, ((x - mu_hat) ** 2).sum() / (n - 1)))

print("=== 实验 2：均匀 U(0,theta) 的两法 ===")
sample = np.array([0.1, 1.8, 0.4, 0.5])
n = len(sample)
m = sample.max()
mom = 2 * sample.mean()
print("  样本 [0.1,1.8,0.4,0.5]：max=%.2f  均值=%.3f" % (m, sample.mean()))
print("  MLE：theta_hat=max=%.2f" % m)
print("  矩估计：theta_hat=2*均值=%.2f（小于 max，不可行！）" % mom)
print("  似然值：L(MLE)=theta^-n=%.5f；L(%.2f)=0（样本超出支撑）"
      % (m ** (-n), mom))

print("=== 实验 3：网格搜索确认 MLE 在边界 ===")
grid = np.linspace(m, 5.0, 200001)
ll = -n * np.log(grid)          # log L = -n log(theta)，theta>=max
print("  theta 从 %.2f 到 5：log L 单调递减，最大在 theta=%.2f"
      % (m, grid[np.argmax(ll)]))
print("  -> 导数不等于 0（-n/theta 永不为 0），最大值在可行域左端点。")
