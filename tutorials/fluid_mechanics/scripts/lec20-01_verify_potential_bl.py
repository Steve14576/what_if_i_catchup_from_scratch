# -*- coding: utf-8 -*-
"""第 20 讲验证脚本：势流叠加、圆柱绕流升力、平板边界层、球体阻力与分离。

规模纪律：闭式公式 + 一维网格，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec20-01_verify_potential_bl.py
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

G = 9.81
RHO_W, RHO_A = 998.0, 1.225


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


# ----------------------------------------------------------------------
# EXP1：源 + 均匀流（半体）
# ----------------------------------------------------------------------
banner("EXP1  source in a uniform stream: stagnation point and dividing streamline")
U0, m = 1.0, 2.0
a_stag = m / (2 * np.pi * U0)
print(f"U={U0} m/s, source strength m={m} m2/s")
print(f"  stagnation point at x = -m/(2 pi U) = {-a_stag:.4f} m")
print(f"  half-width of the body far downstream = m/(2U) = {m/(2*U0):.4f} m")
print("expect: the dividing streamline psi = m/2 opens into a parabolic half-body (Rankine body).")

# ----------------------------------------------------------------------
# EXP2：有环量圆柱 —— 驻点、升力
# ----------------------------------------------------------------------
banner("EXP2  cylinder with circulation: stagnation and lift")
U2, a2, k = 15.0, 0.4, 0.8
Gamma = k * 2 * np.pi * U2 * a2
L_air = RHO_A * U2 * Gamma
L_wat = RHO_W * U2 * Gamma
theta_s = np.degrees(np.arcsin(-k / 2))
cp_min = 1 - (2 + k) ** 2
print(f"U={U2} m/s, a={a2} m, k=Gamma/(2 pi U a)={k}")
print(f"  Gamma = {Gamma:.4f} m2/s")
print(f"  stagnation: sin(theta_s) = -k/2 = {-k/2:.3f} -> theta_s = {theta_s:.2f} deg (and {180-theta_s:.2f} deg)")
print(f"  lift in air  = rho U Gamma = {L_air:.2f} N/m")
print(f"  lift in water= rho U Gamma = {L_wat/1e3:.2f} kN/m")
print(f"  minimum Cp on the surface = 1-(2+k)^2 = {cp_min:.3f} (at theta=90 deg)")

# ----------------------------------------------------------------------
# EXP3：圆柱表面压强与升力积分
# ----------------------------------------------------------------------
banner("EXP3  surface pressure and lift by integration")
th = np.linspace(0, 2 * np.pi, 200001)
cp = 1 - (2 * np.sin(th) + k) ** 2
p_g = 0.5 * RHO_A * U2 ** 2 * cp
Ly = -np.trapezoid(p_g * np.sin(th), th) * a2
print(f"  Cp(90 deg) = {1-(2+k)**2:.4f}, Cp(270 deg) = {1-(k-2)**2:.4f}")
print(f"  lift by integrating pressure = {Ly:.3f} N/m (analytic {L_air:.3f})")
print("expect: pressure integration reproduces rho U Gamma - that is the Kutta-Joukowski theorem.")

# ----------------------------------------------------------------------
# EXP4：平板边界层
# ----------------------------------------------------------------------
banner("EXP4  flat-plate boundary layer")
nu, U4, L4, b4 = 1.0e-6, 2.0, 1.5, 1.0
ReL = U4 * L4 / nu
x_cr = 5e5 * nu / U4
print(f"U={U4} m/s, L={L4} m, nu={nu} -> Re_L={ReL:.3e}")
print(f"  transition at x_cr = 5e5 nu/U = {x_cr:.3f} m")
for x in [0.1, 0.5, 1.0, 1.5]:
    if x <= x_cr:
        d = 5.0 * np.sqrt(nu * x / U4)
        tag = "laminar"
    else:
        d = 0.37 * x / (U4 * x / nu) ** 0.2
        tag = "turbulent"
    print(f"  x={x:4.2f} m: delta = {d*1e3:6.2f} mm  ({tag})")
Cf_mix = 0.074 / ReL ** 0.2 - 1700 / ReL
F_plate = 0.5 * RHO_W * U4 ** 2 * L4 * b4 * Cf_mix
print(f"  mixed Cf = 0.074/Re^0.2 - 1700/Re = {Cf_mix:.5f}")
print(f"  drag on one side = {F_plate:.3f} N (b={b4} m)")
print("expect: the turbulent thickness grows as x^0.8 and the mixed Cf is well below pure turbulent.")

# ----------------------------------------------------------------------
# EXP5：球体阻力与分离
# ----------------------------------------------------------------------
banner("EXP5  sphere drag across regimes")
d_s, U5 = 0.1, 0.5
Re_s = U5 * d_s / 1e-6
A_s = np.pi * d_s ** 2 / 4
Cd_s = 24 / Re_s + 4 / np.sqrt(Re_s) + 0.4
F_s = Cd_s * 0.5 * RHO_W * U5 ** 2 * A_s
Cd_stokes = 24 / Re_s
F_stokes = Cd_stokes * 0.5 * RHO_W * U5 ** 2 * A_s
print(f"d={d_s} m, U={U5} m/s, water -> Re={Re_s:.3e}")
print(f"  Cd = 24/Re + 4/sqrt(Re) + 0.4 = {Cd_s:.4f}")
print(f"  F = Cd q A = {F_s:.4f} N")
print(f"  Stokes-only: Cd = 24/Re = {Cd_stokes:.4e}, F = {F_stokes:.3e} N (ratio F/F_stokes = {F_s/F_stokes:.0f})")
print("expect: at Re=5e4 the Stokes law is off by nearly three orders of magnitude - it is")
print("        only valid below Re ~ 1.")

# ----------------------------------------------------------------------
# FIG 1：源 + 均匀流
# ----------------------------------------------------------------------
x = np.linspace(-2.0, 2.0, 400)
y = np.linspace(-1.6, 1.6, 320)
X, Y = np.meshgrid(x, y)
R = np.hypot(X, Y)
TH = np.arctan2(Y, X)
psi = U0 * Y + m / (2 * np.pi) * TH
fig, ax = plt.subplots(figsize=(6.6, 4.2))
Xq, Yq = np.meshgrid(np.linspace(-2.0, 2.0, 40), np.linspace(-1.4, 1.4, 26))
Rq = np.hypot(Xq, Yq)
Rq = np.where(Rq < 0.05, np.nan, Rq)
Uq = U0 + m * Xq / (2 * np.pi * Rq ** 2)
Vq = m * Yq / (2 * np.pi * Rq ** 2)
ax.quiver(Xq, Yq, Uq, Vq, color="#1f6feb", alpha=0.75, width=0.0022)
# 驻点流线（半体表面）：y = (m/2U)(1 - theta/pi)
th_b = np.linspace(0.02, np.pi - 0.02, 400)
r_b = (m / (2 * U0)) * (1 - th_b / np.pi) / np.sin(th_b)
x_b, y_b = r_b * np.cos(th_b), r_b * np.sin(th_b)
ax.plot(x_b, y_b, color="#c62828", lw=2.2, label="半体表面 $\\psi=m/2$")
ax.plot(x_b, -y_b, color="#c62828", lw=2.2)
ax.plot([-a_stag], [0], "o", color="#c62828", ms=7, zorder=5)
ax.annotate("驻点", xy=(-a_stag, 0), xytext=(-1.7, 0.55), fontsize=9, color="#c62828",
            arrowprops=dict(arrowstyle="-|>", color="#c62828", lw=1.0))
ax.annotate("半宽 $m/2U=1$ m", xy=(1.6, 0.98), fontsize=9, color="#c62828")
ax.set_aspect("equal")
ax.set_xlim(-2.0, 2.0)
ax.set_ylim(-1.4, 1.4)
ax.set_xlabel("$x$")
ax.set_ylabel("$y$")
ax.set_title("均匀流 + 源：驻点在上游，流线绕过半体（Rankine 半体）")
ax.grid(alpha=0.15)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec20_source_body.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec20_source_body.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：有环量圆柱的 Cp 与升力
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 3.9))
thd = np.linspace(0, 360, 721)
for kk, lab in [(0.0, "$k=0$"), (0.8, "$k=0.8$")]:
    ax.plot(thd, 1 - (2 * np.sin(np.radians(thd)) + kk) ** 2, lw=2, label=lab)
ax.axhline(0, color="0.6", lw=0.8)
ax.set_xlabel("周向角 $\\theta$ [°]")
ax.set_ylabel("$C_p$")
ax.set_title("$k=0.8$：上表面压强整体更低，积分即得 $L=\\rho U\\Gamma$")
ax.legend(fontsize=9)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec20_cylinder_cp.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec20_cylinder_cp.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：边界层增长
# ----------------------------------------------------------------------
xs = np.linspace(0.01, L4, 400)
dl = 5.0 * np.sqrt(nu * xs / U4)
dt = 0.37 * xs / (U4 * xs / nu) ** 0.2
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(xs[xs <= x_cr], dl[xs <= x_cr] * 1e3, color="#1f6feb", lw=2, label="层流 $5\\sqrt{\\nu x/U}$")
ax.plot(xs[xs >= x_cr], dt[xs >= x_cr] * 1e3, color="#c62828", lw=2, label="湍流 $0.37x/Re_x^{0.2}$")
ax.axvline(x_cr, color="0.5", ls=":", lw=1.2)
ax.annotate("转捩 $x_{cr}$", xy=(x_cr, 15), xytext=(x_cr + 0.08, 22), fontsize=9,
            arrowprops=dict(arrowstyle="-|>", color="0.35", lw=0.9))
ax.set_xlabel("$x$ [m]")
ax.set_ylabel("$\\delta$ [mm]")
ax.set_title("平板边界层：层流厚 $\\sim x^{1/2}$，湍流厚 $\\sim x^{4/5}$")
ax.legend(fontsize=9)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec20_bl_growth.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec20_bl_growth.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 4：球体阻力与工作点
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 3.9))
Res = np.logspace(-1, 7, 500)
Cds = 24 / Res + 4 / np.sqrt(Res) + 0.4
ax.loglog(Res, Cds, color="#1f6feb", lw=2, label="经验式")
ax.plot([1e0, 1e2], [24 / 1e0, 24 / 1e2], color="0.5", lw=1.2, ls="--", label="Stokes $24/Re$")
ax.plot([Re_s], [24 / Re_s + 4 / np.sqrt(Re_s) + 0.4], "o", color="#c62828", ms=8, zorder=5)
ax.annotate(f"工作点 Re={Re_s:.1e}\n$C_D\\approx{Cd_s:.2f}$",
            xy=(Re_s, Cd_s), xytext=(1e2, 3.0), fontsize=9, color="#c62828",
            arrowprops=dict(arrowstyle="-|>", color="#c62828", lw=1.0))
ax.set_xlabel("$Re$")
ax.set_ylabel("$C_D$")
ax.set_title("球体阻力：低 $Re$ 用 24/Re，高 $Re$ 趋于常数")
ax.legend(fontsize=9)
ax.grid(True, which="both", alpha=0.22)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec20_sphere_cd.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec20_sphere_cd.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
