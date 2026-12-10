# =====================================================================
# lec20-02 列联表独立性：2x2 与 2x3（第 20 讲 §2）
# 规模纪律：小表直接算，目标 < 4 秒。
# 方法：
#   1) 2x2：[[30,20],[20,30]]，算期望、chi2、df、p。
#   2) 与两比例 z 检验对照：z^2=chi2。
#   3) 2x3：[[20,30,50],[30,30,40]]，算期望、chi2、df、p。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np


def trap(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


def chi2_pdf(x, k):
    return np.where(x > 0,
                    x ** (k / 2 - 1) * np.exp(-x / 2)
                    / (2 ** (k / 2) * math.gamma(k / 2)), 0.0)


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def chi2_cdf(v, k):
    if k == 1:                      # 0 处发散，用精确式避免积分失真
        return 2 * phi(math.sqrt(v)) - 1
    x = np.linspace(1e-9, v, 400001)
    return trap(chi2_pdf(x, k), x)


def table_test(O):
    O = np.asarray(O, float)
    n = O.sum()
    E = O.sum(axis=1, keepdims=True) @ O.sum(axis=0, keepdims=True) / n
    stat = float(np.sum((O - E) ** 2 / E))
    df = (O.shape[0] - 1) * (O.shape[1] - 1)
    return E, stat, df, 1 - chi2_cdf(stat, df)


print("=== 实验 1：2x2 列联表 ===")
O = [[30, 20], [20, 30]]
E, stat, df, p = table_test(O)
print("  观测 %s" % O)
print("  期望 %s" % np.round(E, 2).tolist())
print("  chi2=%.4f  df=%d  p=%.4f" % (stat, df, p))

print("=== 实验 2：与两比例 z 检验对照 ===")
n1 = n2 = 50
p1, p2 = 30 / 50, 20 / 50
pool = (30 + 20) / 100
se = math.sqrt(pool * (1 - pool) * (1 / n1 + 1 / n2))
z = (p1 - p2) / se
print("  z=%.4f  z^2=%.4f（应等于上面的 chi2）" % (z, z * z))

print("=== 实验 3：2x3 列联表 ===")
O = [[20, 30, 50], [30, 30, 40]]
E, stat, df, p = table_test(O)
print("  观测 %s" % O)
print("  期望 %s" % np.round(E, 2).tolist())
print("  chi2=%.4f  df=%d  p=%.4f" % (stat, df, p))
