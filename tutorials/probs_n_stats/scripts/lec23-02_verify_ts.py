# =====================================================================
# lec23-02 时间序列接口：AR(1) 与伪回归（第 23 讲 §5）
# 规模纪律：5000 条长度 100 的随机游走，目标 < 8 秒。
# 方法：
#   1) AR(1): X_t=0.8 X_{t-1}+eps，核对方差与自相关。
#   2) 两条独立随机游走做回归：R^2 与 t 的分布（伪回归）。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import numpy as np

rng = np.random.default_rng(seed=20261223)

print("=== 实验 1：AR(1)，phi=0.8 ===")
T = 200000
eps = rng.normal(0.0, 1.0, T)
x = np.zeros(T)
for t in range(1, T):
    x[t] = 0.8 * x[t - 1] + eps[t]
x = x[1000:]
print("  模拟方差=%.4f（理论 1/(1-0.64)=%.4f）" % (np.var(x), 1 / 0.36))
for k in [1, 3]:
    print("  acf(%d)=%.4f（理论 0.8^%d=%.4f）"
          % (k, np.corrcoef(x[:-k], x[k:])[0, 1], k, 0.8 ** k))

print("=== 实验 2：两条独立随机游走的伪回归 ===")
R, T = 5000, 100
xx = np.cumsum(rng.normal(0.0, 1.0, (R, T)), axis=1)
yy = np.cumsum(rng.normal(0.0, 1.0, (R, T)), axis=1)
xc = xx - xx.mean(axis=1, keepdims=True)
yc = yy - yy.mean(axis=1, keepdims=True)
sxx = (xc ** 2).sum(axis=1)
syy = (yc ** 2).sum(axis=1)
sxy = (xc * yc).sum(axis=1)
b = sxy / sxx
r2 = sxy ** 2 / (sxx * syy)
sse = syy - sxy ** 2 / sxx
se = np.sqrt(sse / (T - 2) / sxx)
t = b / se
print("  E[R^2]=%.4f  P(R^2>0.5)=%.4f  P(|t|>1.96)=%.4f"
      % (np.mean(r2), np.mean(r2 > 0.5), np.mean(np.abs(t) > 1.96)))
print("  -> 两条序列毫无关系，却常出现高 R^2 与显著 t；这是伪回归。")
