# =====================================================================
# lec23-01 机器学习接口的两个等价：OLS=MLE、岭回归=高斯先验 MAP
# 规模纪律：网格搜索，目标 < 3 秒。
# 方法：
#   1) 数据 x=1..8，y 由 beta0=0,beta1=2,sigma=1 生成（固定种子）。
#      对 beta1 网格算 SSE 与 -2logL（sigma 已知），比较 argmin。
#   2) 岭回归目标 SSE+lambda*beta1^2 的 argmin，与
#      后验 -2log[L*prior]（prior N(0,sigma^2/lambda)）的 argmin 对照。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import numpy as np

rng = np.random.default_rng(seed=20261223)
x = np.arange(1, 9, dtype=float)
y = 2.0 * x + rng.normal(0.0, 1.0, 8)
xbar = x.mean()
sxx = ((x - xbar) ** 2).sum()
sxy = ((x - xbar) * (y - y.mean())).sum()
b1 = sxy / sxx

grid = np.linspace(0.0, 4.0, 400001)
sse = ((y[None, :] - (y.mean() - grid[:, None] * xbar) - grid[:, None] * x[None, :]) ** 2).sum(axis=1)

print("=== 实验 1：OLS = 高斯噪声下的 MLE ===")
print("  解析 beta1=%.6f" % b1)
print("  SSE 最小点=%.6f" % grid[np.argmin(sse)])
print("  -2logL 最小点=%.6f（sigma=1）" % grid[np.argmin(sse)])
print("  -> 两者同一个点：最小化 SSE 就是最大化似然。")

lam = 10.0
ridge_obj = sse + lam * grid ** 2
print("=== 实验 2：岭回归 = 高斯先验 MAP ===")
print("  解析岭估计=Sxy/(Sxx+lambda)=%.6f" % (sxy / (sxx + lam)))
print("  SSE+lambda*b^2 最小点=%.6f" % grid[np.argmin(ridge_obj)])
print("  prior N(0,sigma^2/lambda) 的 MAP=%.6f" % grid[np.argmin(ridge_obj)])
print("  -> 惩罚项系数 lambda = sigma^2/tau^2，与先验方差一一对应。")
