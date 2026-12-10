# -*- coding: utf-8 -*-
"""第 12 讲验证脚本：圆柱绕流流线、有环量驻点、表面压强与升力。

规模纪律：二维网格 + 流线，目标 < 8 秒。
用法：uv run --with numpy --with matplotlib python lec12-01_verify_potential.py
输出纪律：控制台只打印 ASCII 记号。
"""

import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False
matplotlib.rcParams["svg.fonttype"] = "path"

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(FIG, exist_ok=True)

U, A = 1.0, 0.5          # 来流速度、圆柱半径
RHO = 998.0


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


def psi_cylinder(X, Y, U=U, a=A, gamma=0.0):
    r = np.hypot(X, Y)
    th = np.arctan2(Y, X)
    psi = U * (r - a ** 2 / np.maximum(r, 1e-9)) * np.sin(th)
    if gamma != 0:
        psi = psi - gamma / (2 * np.pi) * np.log(np.maximum(r, 1e-9) / a)
    psi = np.where(r < a, np.nan, psi)
    return psi


# ----------------------------------------------------------------------
# EXP1：无环量圆柱 —— 表面速度、驻点、Cp
# ----------------------------------------------------------------------
banner("EXP1  cylinder without circulation")
print(f"U = {U}, a = {A}")
print("  theta[deg]   v_theta/U    Cp")
for t in [0, 30, 60, 90, 120, 150, 180]:
    th = np.radians(t)
    vth = -2 * U * np.sin(th)
    cp = 1 - 4 * np.sin(th) ** 2
    print(f"  {t:10.0f}   {vth/U:10.3f}   {cp:7.3f}")
print("expect: v = 0 at the front and rear stagnation points (0 and 180 deg),")
print("        |v|max = 2U at 90 deg where Cp = -3.")

q_dyn = 0.5 * RHO * U ** 2
print(f"\ndynamic pressure at U=1 m/s in water: {q_dyn:.1f} Pa")
print(f"minimum pressure on the cylinder: Cp=-3 -> {3*q_dyn:.0f} Pa below the free stream")

# 在 U=10 m/s 时会发生什么
U2 = 10.0
q2 = 0.5 * RHO * U2 ** 2
print(f"at U=10 m/s: dynamic pressure {q2/1e3:.0f} kPa, Cp=-3 gives {-3*q2/1e3:.0f} kPa gauge")
print("expect: that is far below vapour pressure - potential flow predicts cavitation,")
print("        and the real flow separates long before reaching it.")

# ----------------------------------------------------------------------
# EXP2：有环量圆柱 —— 驻点位置
# ----------------------------------------------------------------------
banner("EXP2  cylinder with circulation: stagnation points move")
print("  k=Gamma/(2 pi U a)   sin(theta_s)   stagnation angles [deg]")
for k in [0.0, 0.5, 1.0, 1.5, 2.0]:
    s = -k / 2.0                      # sin(theta_s) = -Gamma/(4 pi U a)
    if abs(s) <= 1:
        t1 = np.degrees(np.arcsin(s))
        print(f"  {k:18.1f}   {s:+12.3f}   {t1:8.2f} and {180-t1:8.2f}")
    else:
        print(f"  {k:18.1f}   {s:+12.3f}   no stagnation point on the surface")
print("expect: k=0 -> 0/180 deg; 0<k<2 the two points slide along the surface;")
print("        k=2 the two points merge at the bottom (270 deg); k>2 lifts off the surface.")

# ----------------------------------------------------------------------
# EXP3：库塔-儒可夫斯基升力
# ----------------------------------------------------------------------
banner("EXP3  Kutta-Joukowski lift")
print("  k      Gamma[m2/s]   L per metre [N/m] (rho=998)")
for k in [0.0, 0.5, 1.0, 1.5]:
    gamma = k * 2 * np.pi * U * A
    L = RHO * U * gamma
    print(f"  {k:4.1f}   {gamma:10.4f}   {L:12.1f}")
print("expect: lift is linear in circulation; zero circulation gives zero lift (d'Alembert).")

# ----------------------------------------------------------------------
# FIG 1：无环量圆柱流线
# ----------------------------------------------------------------------
x = np.linspace(-2.0, 2.0, 400)
y = np.linspace(-1.6, 1.6, 320)
X, Y = np.meshgrid(x, y)
psi0 = psi_cylinder(X, Y)
lev = np.linspace(-1.2, 1.2, 25)
fig, ax = plt.subplots(figsize=(6.6, 4.2))
cs = ax.contour(x, y, psi0, levels=lev, colors="#1f6feb", linewidths=1.0)
ax.add_patch(plt.Circle((0, 0), A, color="0.35", zorder=3))
ax.plot([0], [0], "o", color="w", ms=4, zorder=4)
ax.set_aspect("equal")
ax.set_xlabel("$x/a$")
ax.set_ylabel("$y/a$")
ax.set_xlim(-2.0, 2.0)
ax.set_ylim(-1.6, 1.6)
ax.set_title("无环量圆柱绕流：前后对称，净阻力为零（达朗贝尔佯谬）")
ax.grid(alpha=0.15)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec12_cylinder_streamlines.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec12_cylinder_streamlines.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：有环量圆柱流线（k=1）
# ----------------------------------------------------------------------
gamma1 = 1.0 * 2 * np.pi * U * A        # k = 1：驻点下移到 -30 度
psi1 = psi_cylinder(X, Y, gamma=gamma1)
fig, ax = plt.subplots(figsize=(6.6, 4.2))
lev1 = np.linspace(np.nanmin(psi1), np.nanmax(psi1), 30)
ax.contour(x, y, psi1, levels=lev1, colors="#1f6feb", linewidths=1.0)
ax.add_patch(plt.Circle((0, 0), A, color="0.35", zorder=3))
xs_ = A * np.cos(np.radians(-30))
ys_ = A * np.sin(np.radians(-30))
ax.plot([xs_], [ys_], "o", color="#c62828", ms=6, zorder=4)
ax.annotate("驻点下移到 −30°", xy=(xs_, ys_), xytext=(0.45, -1.30), fontsize=9, color="#c62828",
            arrowprops=dict(arrowstyle="-|>", color="#c62828", lw=1.0))
ax.set_aspect("equal")
ax.set_xlabel("$x/a$")
ax.set_ylabel("$y/a$")
ax.set_xlim(-2.0, 2.0)
ax.set_ylim(-1.6, 1.6)
ax.set_title("有环量圆柱（$k=1$）：驻点下移，流线上下不对称，产生升力")
ax.grid(alpha=0.15)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec12_rotating_cylinder.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec12_rotating_cylinder.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：表面压强系数（三个环量）
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 3.8))
th = np.linspace(0, 360, 721)
thr = np.radians(th)
for k, lab in [(0.0, "$k=0$"), (0.5, "$k=0.5$"), (1.0, "$k=1$")]:
    cp = 1 - (2 * np.sin(thr) + k) ** 2
    ax.plot(th, cp, lw=2, label=lab)
ax.axhline(0, color="0.6", lw=0.8)
ax.set_xlabel("周向角 $\\theta$ [°]")
ax.set_ylabel("$C_p$")
ax.set_title("圆柱表面压强：环量越大，上下越不对称")
ax.legend(fontsize=9)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec12_cp.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec12_cp.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
