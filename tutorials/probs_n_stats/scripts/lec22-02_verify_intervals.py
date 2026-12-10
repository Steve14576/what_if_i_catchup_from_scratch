# =====================================================================
# lec22-02 均值置信区间与预测区间（第 22 讲 §4）
# 规模纪律：小数据直接算，目标 < 4 秒。
# 方法：承 lec22-01，x0=9 与 x0=4.5 两处：
#       mean CI = yhat +- t*s*sqrt(1/n+(x0-xbar)^2/Sxx)
#       pred PI = yhat +- t*s*sqrt(1+1/n+(x0-xbar)^2/Sxx)
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

x = np.arange(1, 9, dtype=float)
y = np.array([2.0, 4.8, 5.2, 8.6, 9.0, 13.0, 13.2, 16.8])
n = len(x)
xbar = x.mean()
sxx = ((x - xbar) ** 2).sum()
b1 = ((x - xbar) * (y - y.mean())).sum() / sxx
b0 = y.mean() - b1 * xbar
s = math.sqrt((((y - (b0 + b1 * x)) ** 2).sum()) / (n - 2))
tq = 2.447        # t(6) 的 0.975 分位点

print("=== 两处的区间（s=%.4f） ===" % s)
for x0 in [4.5, 9.0]:
    yhat = b0 + b1 * x0
    h = 1 / n + (x0 - xbar) ** 2 / sxx
    ci = yhat + tq * s * math.sqrt(h)
    lo_ci = yhat - tq * s * math.sqrt(h)
    hi_pi = yhat + tq * s * math.sqrt(1 + h)
    lo_pi = yhat - tq * s * math.sqrt(1 + h)
    print("  x0=%.1f：yhat=%.3f" % (x0, yhat))
    print("    均值 CI [%.2f, %.2f] 宽 %.2f" % (lo_ci, ci, ci - lo_ci))
    print("    预测 PI [%.2f, %.2f] 宽 %.2f" % (lo_pi, hi_pi, hi_pi - lo_pi))
print("  -> x0=xbar 时 CI 最窄；PI 总是比 CI 宽（多一个 1）。")
