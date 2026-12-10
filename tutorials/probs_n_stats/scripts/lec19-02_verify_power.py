# =====================================================================
# lec19-02 两类错误、功效与样本量（第 19 讲 §2）
# 规模纪律：20 万次模拟 + 解析式，目标 < 8 秒。
# 方法：
#   1) H0: mu=1000, 真实 mu=1010/1030，n=25, sigma=50, alpha=0.05。
#      临界值 1000+1.96*10=1019.6；beta=P(Xbar<=临界值 | mu1)。
#   2) 模拟核对 beta 与 power。
#   3) 样本量公式：单侧与双侧。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261219)


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


mu0, sigma, n, alpha = 1000.0, 50.0, 25, 0.05
se = sigma / math.sqrt(n)
crit = mu0 + 1.96 * se

print("=== 实验 1：alpha、beta 与功效 ===")
print("  临界值 xbar_crit=%.2f" % crit)
for mu1 in [1010.0, 1030.0]:
    beta = phi((crit - mu1) / se)
    print("  真实 mu=%.0f：beta=%.4f  power=%.4f" % (mu1, beta, 1 - beta))

print("=== 实验 2：模拟核对（真实 mu=1010） ===")
R = 200000
x = rng.normal(1010.0, sigma, (R, n))
xb = x.mean(axis=1)
print("  模拟 power=%.4f（解析 0.1685）" % np.mean(xb > crit))

print("=== 实验 3：样本量 ===")
for delta in [20.0, 10.0]:
    n1 = ((1.645 + 0.842) * sigma / delta) ** 2
    n2 = ((1.96 + 0.842) * sigma / delta) ** 2
    print("  效应 delta=%.0f：单侧 n>=%.2f 取 %d；双侧 n>=%.2f 取 %d"
          % (delta, n1, math.ceil(n1), n2, math.ceil(n2)))
print("  -> 效应减半，样本量约翻四倍。")
