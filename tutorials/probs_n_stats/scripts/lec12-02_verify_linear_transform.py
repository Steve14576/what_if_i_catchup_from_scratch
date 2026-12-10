# =====================================================================
# lec12-02 线性变换与和的方差（第 12 讲 §3）
# 规模纪律：100 万次模拟，目标 < 6 秒。
# 方法：
#   1) X~N(3,2^2)，Y=-2X+5：Var(Y)=4*Var(X)=16，标准差 4。
#   2) 和：独立（X 与独立复制）、Y=X、Y=-X 三种情形，
#      分别看 Var(X+Y) 与 VarX+VarY 的关系。
#   3) Cov 与相关系数的数值（下一步 13 讲的伏笔，只报数不展开）。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import numpy as np

rng = np.random.default_rng(seed=20261212)
n = 1000000

print("=== 实验 1：Var(aX+b)=a^2 Var(X) ===")
x = rng.normal(3.0, 2.0, n)
y = -2.0 * x + 5.0
print("  X：均值=%.4f 方差=%.4f（理论 3, 4）" % (np.mean(x), np.var(x)))
print("  Y：均值=%.4f 方差=%.4f（理论 -1, 16）" % (np.mean(y), np.var(y)))
print("  标准差：X=%.4f  Y=%.4f（Y 是 X 的 2 倍，不是 4 倍）"
      % (np.std(x), np.std(y)))

print("=== 实验 2：和的方差，三种依赖关系 ===")
x = rng.normal(0.0, 1.0, n)
y_ind = rng.normal(0.0, 1.0, n)
y_same = x.copy()
y_neg = -x
for name, yv in [("独立", y_ind), ("Y=X", y_same), ("Y=-X", y_neg)]:
    s = x + yv
    print("  %-4s：Var(X+Y)=%.4f  VarX+VarY=%.4f  Cov=%.4f"
          % (name, np.var(s), np.var(x) + np.var(yv),
             np.mean((x - np.mean(x)) * (yv - np.mean(yv)))))
print("  -> 只有独立（Cov=0）时才可以简单相加；Y=-X 时和的方差为 0。")

print("=== 实验 3：一个负相关的具体例子 ===")
u = rng.random(n)
v = 1.0 - u          # 完全负相关
print("  U~U(0,1)，V=1-U：Var(U)=%.4f  Var(V)=%.4f  Var(U+V)=%.4f"
      % (np.var(u), np.var(v), np.var(u + v)))
print("  VarU+VarV=%.4f，而 Var(U+V)=0（和恒等于 1）。"
      % (np.var(u) + np.var(v)))
