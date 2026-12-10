# -*- coding: utf-8 -*-
"""第 11 讲验证脚本：平板边界层增长、摩擦阻力、球体阻力危机、圆柱分离。

规模纪律：闭式公式与一维扫描，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec11-01_verify_boundary.py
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


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


# ----------------------------------------------------------------------
# EXP1：平板边界层厚度增长
# ----------------------------------------------------------------------
banner("EXP1  flat-plate boundary layer growth")
U, nu = 1.0, 1.0e-6
x = np.array([0.05, 0.10, 0.20, 0.50, 1.00])
print("  x[m]   Rex      delta_lam[mm]   delta_turb[mm]")
for xx in x:
    Rex = U * xx / nu
    dl = 5.0 * xx / np.sqrt(Rex)
    dt = 0.37 * xx / Rex ** 0.2
    print(f"  {xx:4.2f}   {Rex:8.0f}   {dl*1e3:12.3f}   {dt*1e3:13.3f}")
print("expect: laminar delta ~ x^0.5 (slope 1/2 on log-log); turbulent ~ x^0.8, and much thicker.")

# 拟合斜率验证
xs = np.logspace(-1.5, 0.5, 200)
dl_s = 5.0 * xs / np.sqrt(U * xs / nu)
dt_s = 0.37 * xs / (U * xs / nu) ** 0.2
sl_lam = np.polyfit(np.log(xs), np.log(dl_s), 1)[0]
sl_turb = np.polyfit(np.log(xs), np.log(dt_s), 1)[0]
print(f"fitted exponent: laminar {sl_lam:.3f} (theory 0.5), turbulent {sl_turb:.3f} (theory 0.8)")

# ----------------------------------------------------------------------
# EXP2：平板摩擦阻力系数
# ----------------------------------------------------------------------
banner("EXP2  flat-plate skin friction")
print("  ReL        Cf_lam        Cf_turb      Cf_mixed")
for ReL in [1e5, 1e6, 1e7, 1e8]:
    cf_lam = 1.328 / np.sqrt(ReL)
    cf_turb = 0.074 / ReL ** 0.2
    if ReL >= 1e6:      # 混合式要求转捩点 5e5 远小于 ReL
        mix_txt = f"{0.074 / ReL ** 0.2 - 1700 / ReL:.5f}"
    else:
        mix_txt = "n/a (全层流)"
    print(f"  {ReL:9.0e}   {cf_lam:.5f}      {cf_turb:.5f}     {mix_txt}")
print("expect: laminar Cf falls as Re^-0.5, turbulent as Re^-0.2 (much slower).")
print("        the mixed formula (0.074/Re^0.2 - 1700/Re) is only meaningful for ReL >> 5e5;")

Rex = 5.0e5
print(f"\ncritical Rex = {Rex:.0e} -> laminar length at U=1 m/s: {Rex*nu/U:.3f} m")
print(f"at U=10 m/s: {Rex*nu/10:.4f} m (transition happens very close to the leading edge)")

# ----------------------------------------------------------------------
# EXP3：球体阻力与阻力危机
# ----------------------------------------------------------------------
banner("EXP3  sphere drag and the drag crisis")
Re = np.logspace(0, 6.3, 500)
Cd = 24 / Re + 4 / np.sqrt(Re) + 0.4
crisis = 1 - 0.72 * np.exp(-((np.log10(Re) - 5.5) / 0.12) ** 2)
Cd = Cd * crisis
for r0 in [1, 10, 1e2, 1e3, 1e4, 1e5, 3e5, 1e6]:
    i = np.argmin(abs(Re - r0))
    print(f"  Re = {r0:8.0f}: Cd = {Cd[i]:.3f}")
print("expect: Cd ~ 0.4-0.5 for 1e3<Re<2e5, then a sharp drop near Re=3e5 (drag crisis).")
print("        a golf ball trips the boundary layer early and sits in the low-drag branch.")

# Stokes 沉降
d_p, rho_s, rho_f, mu = 1.0e-4, 2600.0, 998.0, 1.0e-3
v_s = d_p ** 2 * (rho_s - rho_f) * G / (18 * mu)
Re_s = rho_f * v_s * d_p / mu
print(f"\nStokes settling of a {d_p*1e3:.1f} mm particle: v = {v_s*1e3:.2f} mm/s, Re = {Re_s:.2f}")
print("expect: Re < 1 validates Stokes; a 1 mm particle would give Re ~ 870 and Stokes fails.")

# ----------------------------------------------------------------------
# EXP4：圆柱表面的势流压强与分离区
# ----------------------------------------------------------------------
banner("EXP4  cylinder surface pressure and the separation region")
theta = np.degrees(np.linspace(0, 180, 181))
Cp = 1 - 4 * np.sin(np.radians(np.linspace(0, 180, 181))) ** 2
print("  theta[deg]   Cp")
for t0 in [0, 30, 60, 90, 120, 150, 180]:
    i = int(t0)
    print(f"  {t0:10.0f}   {Cp[i]:7.3f}")
print("expect: Cp = 1 at the front stagnation point, minimum -3 at 90 deg,")
print("        then an adverse pressure gradient from 90 deg to the rear; real flow separates near 110 deg.")

# ----------------------------------------------------------------------
# FIG 1：边界层厚度增长
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 4.0))
ax.loglog(xs, dl_s * 1e3, color="#1f6feb", lw=2, label="层流 $\\delta=5x/\\sqrt{Re_x}$")
ax.loglog(xs, dt_s * 1e3, color="#c62828", lw=2, label="湍流 $\\delta=0.37x/Re_x^{1/5}$")
ax.set_xlabel("距前缘距离 $x$ [m]")
ax.set_ylabel("边界层厚度 $\\delta$ [mm]")
ax.set_title("层流边界层长得慢（$x^{1/2}$），湍流长得快（$x^{4/5}$）")
ax.legend(fontsize=9)
ax.grid(True, which="both", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec11_thickness.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec11_thickness.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：球体阻力危机
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 4.0))
ax.loglog(Re, Cd, color="#1f6feb", lw=2)
ax.axvspan(2.4e5, 4e5, color="0.85", alpha=0.6)
ax.text(4.3e5, 1.2, "阻力危机", fontsize=9, color="0.25")
ax.annotate("高尔夫球靠表面凹坑\n把转捩提前，落在低阻力段", xy=(3e5, 0.14), xytext=(2.0e2, 3.2),
            fontsize=8, color="#c62828",
            arrowprops=dict(arrowstyle="-|>", color="#c62828", lw=0.9))
ax.set_xlabel("$Re$")
ax.set_ylabel("$C_d$")
ax.set_title("圆球阻力系数：层流边界层分离 vs 湍流边界层分离")
ax.grid(True, which="both", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec11_sphere_cd.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec11_sphere_cd.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：圆柱表面压强与分离
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 3.8))
th = np.linspace(0, 180, 300)
cp = 1 - 4 * np.sin(np.radians(th)) ** 2
ax.plot(th, cp, color="#1f6feb", lw=2)
ax.axvspan(90, 180, color="#f2c1c1", alpha=0.5)
ax.axvline(110, color="#c62828", ls="--", lw=1.2)
ax.text(112, 0.6, "实际分离点约 110°", fontsize=9, color="#c62828")
ax.text(120, -2.4, "逆压梯度区", fontsize=9, color="0.3")
ax.set_xlabel("周向角 $\\theta$ [°]（从前驻点量起）")
ax.set_ylabel("$C_p$")
ax.set_title("势流给出的圆柱表面压强：90° 之后压强回升，边界层开始受逆压")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec11_cylinder_cp.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec11_cylinder_cp.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
