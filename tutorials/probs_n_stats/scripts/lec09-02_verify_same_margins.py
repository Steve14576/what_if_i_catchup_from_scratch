# =====================================================================
# lec09-02 同边缘、不同联合 + 合法密度判定（第 09 讲 §2.4 / §5）
# 规模纪律：二维数值积分 + 100 万次模拟，目标 < 8 秒。
# 方法：
#   1) 一族联合密度 f(x,y)=1+a(2x-1)(2y-1)，(x,y) in [0,1]^2，|a|<=1。
#      验证：非负；全平面二重积分=1；两条边缘恒为 1（与 a 无关）。
#      于是 a=0 与 a=0.9 的边缘完全相同，但联合不同。
#   2) 用 P(X<0.5, Y<0.5) 对照 P(X<0.5)P(Y<0.5)：
#      a=0 相等（独立），a=0.9 不等（不独立）。
#   3) 合法密度例：f=c(x+y) 在 [0,1]^2 上，求 c；再求 P(X+Y<1)。
# 输出用 GBK 安全字符（无 ✓ 无 ² 无 →，用 [OK] / ^2 / ->）。
# =====================================================================
import math
import numpy as np

rng = np.random.default_rng(seed=20261210)


def trapz(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


def trapz2(f, x, y):
    """先对 y 积分再对 x 积分；f 的形状为 (len(x), len(y))。"""
    inner = np.array([trapz(f[i, :], y) for i in range(len(x))])
    return trapz(inner, x)


print("=== 实验 1：f(x,y)=1+a(2x-1)(2y-1) 的归一化与边缘 ===")
xs = np.linspace(0.0, 1.0, 601)
ys = np.linspace(0.0, 1.0, 601)
X, Y = np.meshgrid(xs, ys, indexing="ij")
for a in [0.0, 0.9]:
    F = 1.0 + a * (2 * X - 1) * (2 * Y - 1)
    print("  a=%.1f：最小值=%.4f（必须 >=0）  二重积分=%.6f"
          % (a, F.min(), trapz2(F, xs, ys)))
    fX = np.array([trapz(F[i, :], ys) for i in range(len(xs))])
    fY = np.array([trapz(F[:, j], xs) for j in range(len(ys))])
    print("    边缘 f_X: 最小=%.4f 最大=%.4f（理论恒 1）" % (fX.min(), fX.max()))
    print("    边缘 f_Y: 最小=%.4f 最大=%.4f（理论恒 1）" % (fY.min(), fY.max()))
print("  -> 结论：a 改变联合形状，却完全不改变两条边缘。")

print("=== 实验 2：同一对边缘，独立与不独立 ===")
for a in [0.0, 0.9]:
    # P(X<0.5, Y<0.5) = 0.25 + a * (int_0^0.5 (2x-1) dx)^2 = 0.25 + a*0.0625
    theory = 0.25 + a * 0.0625
    # 拒绝采样：提议均匀，接受概率 f/1.9（1.9 是 a=0.9 时的上界）
    m = 200000
    ux = rng.random(m * 3)
    uy = rng.random(m * 3)
    dens = 1.0 + a * (2 * ux - 1) * (2 * uy - 1)
    keep = rng.random(m * 3) < dens / (1.0 + abs(a))
    sx, sy = ux[keep][:m], uy[keep][:m]
    sim = np.mean((sx < 0.5) & (sy < 0.5))
    prod = np.mean(sx < 0.5) * np.mean(sy < 0.5)
    print("  a=%.1f：P(X<0.5,Y<0.5)=%.4f（理论 %.4f）  P(X<0.5)P(Y<0.5)=%.4f"
          % (a, sim, theory, prod))
print("  -> 结论：a=0 两数相等（独立）；a=0.9 不等（不独立），但边缘一模一样。")

print("=== 实验 3：合法密度 f=c(x+y) 在 [0,1]^2 上 ===")
c = 1.0
print("  归一化：int_0^1 int_0^1 (x+y) dy dx = 1/2+1/2 = 1，故 c=1")
gx = np.linspace(0.0, 1.0, 2001)
gy = np.linspace(0.0, 1.0, 2001)
GX, GY = np.meshgrid(gx, gy, indexing="ij")
print("  数值核对：二重积分 = %.6f" % trapz2(GX + GY, gx, gy))

# P(X+Y<1)：先固定 x，y 从 0 到 1-x
inner_vals = []
for xv in gx:
    if 1 - xv <= 0:
        inner_vals.append(0.0)
        continue
    yy = np.linspace(0.0, 1 - xv, 2001)
    inner_vals.append(trapz(xv + yy, yy))
p_theory = trapz(np.array(inner_vals), gx)
print("  P(X+Y<1) 数值积分 = %.6f（手算 1/3 = 0.333333）" % p_theory)

m = 1000000
sx = rng.random(m)
sy = rng.random(m)
w = sx + sy                     # 用 f 的拒绝采样：提议均匀，接受概率 (x+y)/2
keep = rng.random(m) < w / 2.0
print("  拒绝采样 %d 个后，P(X+Y<1) 模拟 = %.4f" % (keep.sum(), np.mean(w[keep] < 1)))
print("  -> 结论：两重积分既要定对区域，也要先求出归一化常数。")
