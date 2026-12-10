# =====================================================================
# lec09-01 离散联合分布：表、边缘、条件、独立（第 09 讲 §1 / §2 / §3 / §4）
# 规模纪律：36 个样本点穷举 + 100 万次模拟，目标 < 6 秒。
# 方法：
#   掷两枚骰子，X = 第一枚点数，Y = 两枚点数之和。
#   1) 写联合分布律表（6 x 11，大量空格），核对总和为 1。
#   2) 边缘：pX 应为 1/6；pY 应与第 04 讲的两骰之和分布一致。
#   3) 条件：P(Y=7 | X=3) = p(3,7)/pX(3)。
#   4) 独立：逐格核对 p_ij 与 p_i p_j，统计违背格数；
#      演示"个别格子碰巧相等"不能推出独立。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
from collections import defaultdict
import numpy as np

rng = np.random.default_rng(seed=20261210)

outcomes = [(a, b) for a in range(1, 7) for b in range(1, 7)]
N = len(outcomes)
joint = defaultdict(float)
for a, b in outcomes:
    joint[(a, a + b)] += 1.0 / N

print("=== 实验 1：联合分布律表 P(X=x, Y=y)，X=第一枚，Y=两枚之和 ===")
print("      " + " ".join("y=%2d" % y for y in range(2, 13)))
for x in range(1, 7):
    row = []
    for y in range(2, 13):
        p = joint.get((x, y), 0.0)
        row.append("   .  " if p == 0 else "%6.4f" % p)
    print("  x=%d " % x + " ".join(row))
total = sum(joint.values())
print("  全表总和 = %.6f（理论 1）" % total)
print("  非零格数 = %d（6x11=66 格中大部分为空：Y 至少比 X 大 1）"
      % sum(1 for v in joint.values() if v > 0))

print("=== 实验 2：边缘分布 ===")
pX = {x: sum(joint.get((x, y), 0.0) for y in range(2, 13)) for x in range(1, 7)}
pY = {y: sum(joint.get((x, y), 0.0) for x in range(1, 7)) for y in range(2, 13)}
print("  X 的边缘：" + "  ".join("x=%d:%.4f" % (x, pX[x]) for x in range(1, 7)))
print("  Y 的边缘：" + "  ".join("y=%d:%.4f" % (y, pY[y]) for y in range(2, 13)))
print("  X 边缘全为 1/6 ? %s" % ("[OK]" if all(abs(pX[x] - 1 / 6) < 1e-12 for x in range(1, 7)) else "NO"))
print("  Y 边缘是否为 (6-|7-y|)/36 ? %s"
      % ("[OK]" if all(abs(pY[y] - (6 - abs(7 - y)) / 36) < 1e-12 for y in range(2, 13)) else "NO"))

print("=== 实验 3：条件分布（固定 X=3 后，Y 的分布） ===")
p_x3 = pX[3]
for y in [4, 5, 6, 7, 8, 9]:
    print("  P(Y=%2d | X=3) = p(3,%d)/pX(3) = %.4f"
          % (y, y, joint.get((3, y), 0.0) / p_x3))
print("  -> 固定 X 后，Y 只剩 6 个可能值（X+1..X+6），且等可能。")

print("=== 实验 4：独立要逐格核对，不能抽查一格 ===")
viol = 0
total_cells = 0
for x in range(1, 7):
    for y in range(2, 13):
        total_cells += 1
        pij = joint.get((x, y), 0.0)
        if abs(pij - pX[x] * pY[y]) > 1e-12:
            viol += 1
print("  %d 个格子里有 %d 个违背 p_ij = p_i p_j" % (total_cells, viol))
print("  反例格 (x=1, y=2)：p_ij=%.6f  vs  p_i p_j=%.6f"
      % (joint.get((1, 2), 0.0), pX[1] * pY[2]))
print("  巧合格 (x=3, y=7)：p_ij=%.6f  vs  p_i p_j=%.6f（碰巧相等）"
      % (joint.get((3, 7), 0.0), pX[3] * pY[7]))
print("  -> 结论：X 与 Y 不独立；抽查一格相等完全可能是巧合。")

print("=== 实验 5：模拟对账 ===")
n = 1000000
d1 = rng.integers(1, 7, n)
d2 = rng.integers(1, 7, n)
print("  模拟 P(X=3, Y=7)=%.4f（理论 %.4f）"
      % (np.mean((d1 == 3) & (d1 + d2 == 7)), joint.get((3, 7), 0.0)))
print("  模拟 P(X=1, Y=2)=%.4f（理论 %.4f）"
      % (np.mean((d1 == 1) & (d1 + d2 == 2)), joint.get((1, 2), 0.0)))
