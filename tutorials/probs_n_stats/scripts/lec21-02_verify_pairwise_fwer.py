# =====================================================================
# lec21-02 为什么不能反复做两两 t 检验（第 21 讲 §1.2）
# 规模纪律：10 万次模拟 × 3/4/5 组，目标 < 10 秒。
# 方法：H0 全真，每组 n=5；对每对做合并 t 检验（alpha=0.05），
#       统计"至少一对被拒绝"的比例；与 ANOVA 的 0.05 对照。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import numpy as np

rng = np.random.default_rng(seed=20261221)
R = 100000
n = 5
tcrit = 2.306        # t(8) 的 0.975 分位点（两组各 5，df=8）

for k in [3, 4, 5]:
    x = rng.normal(0.0, 1.0, (R, k, n))
    means = x.mean(axis=2)
    vars_ = x.var(axis=2, ddof=1)
    any_rej = np.zeros(R, dtype=bool)
    pairs = 0
    for i in range(k):
        for j in range(i + 1, k):
            sp2 = ((n - 1) * vars_[:, i] + (n - 1) * vars_[:, j]) / (2 * n - 2)
            t = (means[:, i] - means[:, j]) / np.sqrt(sp2 * (2 / n))
            any_rej |= np.abs(t) > tcrit
            pairs += 1
    print("  k=%d（%d 对）：至少一对误拒=%.4f（独立时 1-0.95^%d=%.4f）"
          % (k, pairs, np.mean(any_rej), pairs, 1 - 0.95 ** pairs))
print("  -> 两两比较做多了，假阳性迅速累积；ANOVA 只做一次，控制在 0.05。")
