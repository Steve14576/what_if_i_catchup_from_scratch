# =====================================================================
# lec22-01 一元线性回归：最小二乘、方差分解与斜率检验（第 22 讲 §2 / §3）
# 规模纪律：小数据直接算，目标 < 4 秒。
# 数据：x=1..8，y=[2.0,4.8,5.2,8.6,9.0,13.0,13.2,16.8]
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

x = np.arange(1, 9, dtype=float)
y = np.array([2.0, 4.8, 5.2, 8.6, 9.0, 13.0, 13.2, 16.8])
n = len(x)

xbar, ybar = x.mean(), y.mean()
sxx = ((x - xbar) ** 2).sum()
sxy = ((x - xbar) * (y - ybar)).sum()
b1 = sxy / sxx
b0 = ybar - b1 * xbar

yhat = b0 + b1 * x
resid = y - yhat
sst = ((y - ybar) ** 2).sum()
ssr = ((yhat - ybar) ** 2).sum()
sse = (resid ** 2).sum()
r2 = ssr / sst
s = math.sqrt(sse / (n - 2))

print("=== 最小二乘拟合 ===")
print("  xbar=%.3f  ybar=%.3f  Sxx=%.3f  Sxy=%.3f" % (xbar, ybar, sxx, sxy))
print("  beta1=%.6f  beta0=%.6f" % (b1, b0))
print("  拟合值 %s" % np.round(yhat, 3).tolist())
print("  残差   %s" % np.round(resid, 3).tolist())
print("  残差和=%.2e  sum(x*e)=%.2e（应为 0）"
      % (resid.sum(), (x * resid).sum()))

print("=== 方差分解与 R^2 ===")
print("  SST=%.4f  SSR=%.4f  SSE=%.4f（SSR+SSE=%.4f）" % (sst, ssr, sse, ssr + sse))
print("  R^2=%.4f  残差标准误 s=%.4f" % (r2, s))

print("=== 斜率检验 ===")
se_b1 = s / math.sqrt(sxx)
t = b1 / se_b1
print("  SE(beta1)=%.5f  t=%.3f  df=%d" % (se_b1, t, n - 2))
print("  t(6,0.975)=2.447  -> 拒绝 H0: beta1=0")
print("  F=t^2=%.2f；也可由 R^2 算 F=%.2f" % (t * t, (n - 2) * r2 / (1 - r2)))
