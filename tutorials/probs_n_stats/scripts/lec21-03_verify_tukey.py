# =====================================================================
# lec21-03 拒绝之后：Tukey HSD 与效应量（第 21 讲 §5）
# 规模纪律：小数据直接算，目标 < 3 秒。
# 方法：承 lec21-01 的三组数据，MSE=0.5，n=5；
#       q_{0.95}(3,12)=3.773，HSD=q*sqrt(MSE/n)；
#       逐对比较均值差，并算 eta^2=SSA/SST。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math

means = [10.0, 12.0, 11.0]
labels = ["A", "B", "C"]
mse, n = 0.5, 5
q = 3.773
hsd = q * math.sqrt(mse / n)
ssa, sst = 10.0, 16.0

print("=== Tukey HSD ===")
print("  HSD=%.4f" % hsd)
for i in range(3):
    for j in range(i + 1, 3):
        d = abs(means[i] - means[j])
        print("  %s vs %s：差=%.1f  %s" % (labels[i], labels[j], d,
                                          "显著" if d > hsd else "不显著"))

print("=== 效应量 ===")
print("  eta^2=SSA/SST=%.3f（组间占总变异的比例）" % (ssa / sst))
print("  -> 拒绝 H0 只说明“至少一组不同”，具体哪几组由 HSD 回答。")
