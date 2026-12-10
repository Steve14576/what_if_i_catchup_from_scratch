# =====================================================================
# lec13-03 相关系数的性质与“取值范围截断”陷阱（第 13 讲 §2 / §5）
# 规模纪律：100 万次模拟，目标 < 6 秒。
# 方法：
#   1) 线性变换：rho(3X+1, X)=1，rho(-2X+5, X)=-1；
#      Cov(3X, X)=3Var(X)，但 rho 不变。
#   2) 非线性：rho(X, X^2)=0（对称）。
#   3) 取值范围截断：生成 rho=0.9 的二维正态，只保留 |X|<0.3 的子样本，
#      重算 rho，观察它明显变小（实际数据分析的常见陷阱）。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import numpy as np

rng = np.random.default_rng(seed=20261213)
n = 1000000

print("=== 实验 1：线性变换对 rho 的影响 ===")
x = rng.normal(0.0, 1.0, n)
print("  rho(X, 3X+1)  = %.4f（理论 1）" % np.corrcoef(x, 3 * x + 1)[0, 1])
print("  rho(X, -2X+5) = %.4f（理论 -1）" % np.corrcoef(x, -2 * x + 5)[0, 1])
print("  Cov(X,3X)=%.4f（理论 3）  Cov 随缩放变，rho 不变"
      % np.cov(x, 3 * x, bias=True)[0, 1])

print("=== 实验 2：非线性关系的 rho ===")
u = rng.uniform(-1.0, 1.0, n)
print("  rho(U, U^2)=%.4f（理论 0）" % np.corrcoef(u, u ** 2)[0, 1])
print("  rho(U, |U|)=%.4f（理论 0）" % np.corrcoef(u, np.abs(u))[0, 1])
print("  -> rho 只捕捉线性趋势；强依赖也可以 rho=0。")

print("=== 实验 3：取值范围截断（range restriction） ===")
rho0 = 0.9
z1 = rng.normal(0.0, 1.0, n)
z2 = rng.normal(0.0, 1.0, n)
bx = z1
by = rho0 * z1 + np.sqrt(1 - rho0 ** 2) * z2
print("  全样本：rho=%.4f（目标 0.9）" % np.corrcoef(bx, by)[0, 1])
for bound in [1.0, 0.5, 0.3]:
    mask = np.abs(bx) < bound
    print("  限定 |X|<%.1f（保留 %.1f%%）：rho=%.4f"
          % (bound, 100 * np.mean(mask), np.corrcoef(bx[mask], by[mask])[0, 1]))
print("  -> 截断后 rho 明显变小：不是关系变弱，而是样本只覆盖了中间一段。")
