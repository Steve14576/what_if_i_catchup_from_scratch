# -*- coding: utf-8 -*-
"""第 16 讲验证脚本：闸门启闭力、弧形闸门、相对静止、浮体稳心。

规模纪律：闭式公式 + 少量积分，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec16-01_verify_statics.py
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
RHO = 1000.0


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


# ----------------------------------------------------------------------
# EXP1：矩形闸门绕顶铰
# ----------------------------------------------------------------------
banner("EXP1  rectangular gate hinged at the top edge")
b_g, h_g, d_top = 2.0, 3.0, 1.0
z_c = d_top + h_g / 2
A_g = b_g * h_g
P = RHO * G * z_c * A_g
J_c = b_g * h_g ** 3 / 12
z_D = z_c + J_c / (z_c * A_g)
F_lift = P * (z_D - d_top) / h_g
print(f"gate b={b_g} m, h={h_g} m, top edge at {d_top} m depth")
print(f"  centroid depth z_c = {z_c:.3f} m, A = {A_g:.3f} m2")
print(f"  P = rho g z_c A = {P/1e3:.3f} kN")
print(f"  J_c = {J_c:.4f} m4, z_D = z_c + J/(z_c A) = {z_D:.4f} m")
print(f"  moment about the hinge = {P*(z_D-d_top)/1e3:.3f} kN.m")
print(f"  lifting force at the bottom edge = {F_lift/1e3:.3f} kN")
print("expect: the lifting force is only ~60% of P, because the resultant sits")
print("        well above the hinge - the lever arm ratio is (z_D-z_h)/h.")

# ----------------------------------------------------------------------
# EXP2：1/4 圆柱面弧形闸门
# ----------------------------------------------------------------------
banner("EXP2  radial gate (quarter cylinder), hinge at the centre")
R_q, b_q = 2.0, 3.0
Px = RHO * G * R_q ** 2 * b_q / 2
V_body = R_q ** 2 * b_q * (1 - np.pi / 4)
Pz = RHO * G * V_body
P_res = np.hypot(Px, Pz)
ang = np.degrees(np.arctan2(Pz, Px))
print(f"R={R_q} m, b={b_q} m")
print(f"  Px = rho g R^2 b /2 = {Px/1e3:.3f} kN")
print(f"  pressure-body volume = {V_body:.4f} m3, Pz = {Pz/1e3:.3f} kN")
print(f"  resultant = {P_res/1e3:.3f} kN at {ang:.2f} deg")
print("expect: the resultant passes through the centre of curvature, so its")
print("        moment about a hinge at that centre is exactly zero.")

# ----------------------------------------------------------------------
# EXP3：等加速直线运动
# ----------------------------------------------------------------------
banner("EXP3  uniform linear acceleration")
a_acc, L, H_tank, H_water = 2.0, 4.0, 2.0, 1.0
tan_t = a_acc / G
rise = a_acc * L / (2 * G)
a_max = 2 * G * (H_tank - H_water) / L
print(f"a={a_acc} m/s2 -> tan(theta) = a/g = {tan_t:.4f}, theta = {np.degrees(np.arctan(tan_t)):.2f} deg")
print(f"  free surface rise at the trailing wall: aL/(2g) = {rise:.4f} m")
print(f"  water depth at that wall: {H_water + rise:.4f} m (tank height {H_tank} m)")
print(f"  max acceleration before spilling: {a_max:.4f} m/s2")
print("expect: the surface tilts by atan(a/g); spilling starts at a=4.905 m/s2.")

# ----------------------------------------------------------------------
# EXP4：等角速旋转
# ----------------------------------------------------------------------
banner("EXP4  rotating container: parabolic free surface")
R_c, H0 = 0.30, 0.50
omega = np.sqrt(4 * G * H0 / R_c ** 2)
rpm = omega * 60 / (2 * np.pi)
h_edge = omega ** 2 * R_c ** 2 / (2 * G)
print(f"R={R_c} m, initial depth H0={H0} m")
print(f"  condition for the centre to reach the bottom:")
print(f"  omega^2 = 4 g H0 / R^2 = {omega**2:.3f} -> omega = {omega:.3f} rad/s = {rpm:.1f} rpm")
print(f"  rim height above the bottom: {h_edge:.4f} m (paraboloid volume = half the cylinder)")
print("expect: the paraboloid holds exactly half of the circumscribed cylinder,")
print("        so the rim rises to twice the original depth.")

# ----------------------------------------------------------------------
# EXP5：浮体稳心
# ----------------------------------------------------------------------
banner("EXP5  metacentric height of a floating cylinder")
D_c, H_c, rho_s, rho_w = 1.0, 2.0, 600.0, 1000.0
T_draft = rho_s / rho_w * H_c
I_wp = np.pi * D_c ** 4 / 64
V_sub = np.pi * D_c ** 2 / 4 * T_draft
r_meta = I_wp / V_sub
z_B = T_draft / 2
z_G = H_c / 2
GM = r_meta + z_B - z_G
print(f"D={D_c} m, H={H_c} m, rho_s/rho_w = {rho_s/rho_w}")
print(f"  draft T = {T_draft:.3f} m, V = {V_sub:.4f} m3")
print(f"  r = I/V = D^2/(16T) = {r_meta:.4f} m")
print(f"  z_B = {z_B:.3f} m, z_G = {z_G:.3f} m")
print(f"  GM = r + z_B - z_G = {GM:.4f} m -> {'stable' if GM > 0 else 'UNSTABLE'}")
print(f"  centre of gravity must drop below {r_meta + z_B:.4f} m to be stable")
print("expect: GM < 0 - a tall light cylinder capsizes; ballast is required.")

# ----------------------------------------------------------------------
# FIG 1：闸门水压力与提升力
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5.8, 4.2))
ax.add_patch(plt.Rectangle((-1.0, -d_top - h_g), 1.0, h_g, fill=False, lw=1.6, ec="0.2"))
zz = np.linspace(d_top, d_top + h_g, 100)
pp = RHO * G * zz
x_prof = -1.0 - pp / pp.max() * 0.7
ax.fill_betweenx(-zz, -1.0, x_prof, color="#1f6feb", alpha=0.18)
ax.plot(x_prof, -zz, color="#1f6feb", lw=2)
for z0 in np.linspace(d_top + 0.05, d_top + h_g - 0.05, 7):
    p0 = RHO * G * z0
    ax.annotate("", xy=(-1.0, -z0), xytext=(-1.0 - p0 / pp.max() * 0.7, -z0),
                arrowprops=dict(arrowstyle="->", color="#1f6feb", lw=0.9))
ax.plot([-1.0], [-z_D], "o", color="#c62828", ms=7, zorder=5)
ax.annotate("$P$ 作用点 $z_D$\n（比形心低 0.3 m）", xy=(-1.0, -z_D), xytext=(-3.6, -z_D - 0.55), fontsize=9,
            color="#c62828", arrowprops=dict(arrowstyle="-|>", color="#c62828", lw=1.0))
ax.plot([-1.0], [-d_top], "s", color="0.2", ms=6, zorder=5)
ax.annotate("铰", xy=(-1.0, -d_top), xytext=(-1.7, -d_top + 0.25), fontsize=10)
ax.annotate("提升力 $F$", xy=(0.0, -d_top - h_g), xytext=(0.3, -d_top - h_g + 0.15), fontsize=9)
ax.annotate("", xy=(0.0, -d_top - h_g), xytext=(0.0, -d_top - h_g - 0.55),
            arrowprops=dict(arrowstyle="->", color="#2e7d32", lw=1.6))
ax.set_xlim(-4.2, 1.6)
ax.set_ylim(-5.0, 0.6)
ax.set_aspect("equal")
ax.set_xlabel("$x$")
ax.set_ylabel("$z$（向下为正的深度，图中向下）")
ax.set_title("矩形闸门：压强沿深度线性增加，合力作用点在形心之下")
ax.grid(alpha=0.15)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec16_gate.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec16_gate.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：等加速容器的自由面
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.0, 3.6))
xx = np.linspace(-L / 2, L / 2, 200)
zz_surf = -H_water + a_acc / G * xx
ax.fill_between(xx, zz_surf, -H_tank, color="#8ecae6", alpha=0.55)
ax.plot(xx, zz_surf, color="#1f6feb", lw=2)
ax.plot([-L / 2, L / 2], [-H_tank, -H_tank], color="0.2", lw=1.6)
ax.plot([-L / 2, -L / 2], [0, -H_tank], color="0.2", lw=1.6)
ax.plot([L / 2, L / 2], [0, -H_tank], color="0.2", lw=1.6)
ax.axhline(0, color="0.6", lw=0.9, ls=":")
ax.annotate("自由面斜率 $\\tan\\theta=a/g$", xy=(1.0, -H_water + a_acc / G * 1.0),
            xytext=(-0.2, 0.25), fontsize=9,
            arrowprops=dict(arrowstyle="-|>", color="0.3", lw=0.9))
ax.annotate("$a$", xy=(L / 2 + 0.25, -0.45), xytext=(L / 2 + 0.55, -0.45), fontsize=10)
ax.annotate("", xy=(L / 2 + 0.85, -0.45), xytext=(L / 2 + 0.25, -0.45),
            arrowprops=dict(arrowstyle="->", color="#c62828", lw=1.6))
ax.set_xlim(-L / 2 - 0.4, L / 2 + 1.0)
ax.set_ylim(-H_tank - 0.2, 0.6)
ax.set_xlabel("$x$ [m]")
ax.set_ylabel("$z$ [m]")
ax.set_title("等加速直线运动：自由面倾斜，等效重力与自由面垂直")
ax.grid(alpha=0.2)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec16_accel.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec16_accel.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：旋转抛物面
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.0, 3.8))
rr = np.linspace(0, R_c, 200)
zz_rot = omega ** 2 * rr ** 2 / (2 * G)
ax.fill_between(rr, zz_rot, -H0, color="#8ecae6", alpha=0.55)
ax.fill_between(-rr, zz_rot, -H0, color="#8ecae6", alpha=0.55)
ax.plot(rr, zz_rot, color="#1f6feb", lw=2)
ax.plot(-rr, zz_rot, color="#1f6feb", lw=2)
ax.axhline(-H0, color="0.5", lw=1.0, ls=":")
ax.annotate("$z=\\omega^2r^2/2g$", xy=(0.18, 0.26), fontsize=10, color="#1f6feb")
ax.annotate("原始水面", xy=(0.13, -H0 - 0.02), fontsize=9, color="0.35")
ax.set_xlim(-R_c - 0.02, R_c + 0.02)
ax.set_ylim(-H0 - 0.08, 0.6)
ax.set_xlabel("$r$ [m]")
ax.set_ylabel("$z$ [m]")
ax.set_title("等角速旋转：自由面是抛物面，体积等于旋转前")
ax.grid(alpha=0.2)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec16_rotating.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec16_rotating.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 4：稳心高度
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5.4, 4.2))
ax.add_patch(plt.Rectangle((-D_c / 2, -H_c), D_c, H_c, fill=False, lw=1.6, ec="0.3"))
ax.axhline(0, color="#1f6feb", lw=2)
ax.axhline(-T_draft, color="#1f6feb", lw=1.0, ls=":")
ax.plot([0], [-z_B], "o", color="#2e7d32", ms=6)
ax.annotate("$B$ 浮心", xy=(0, -z_B), xytext=(0.18, -z_B - 0.02), fontsize=9, color="#2e7d32")
ax.plot([0], [-z_G], "o", color="#c62828", ms=6)
ax.annotate("$G$ 重心", xy=(0, -z_G), xytext=(0.18, -z_G - 0.02), fontsize=9, color="#c62828")
ax.plot([0], [-(z_B + r_meta)], "o", color="#6a1b9a", ms=5)
ax.annotate("$M$ 稳心", xy=(0, -(z_B + r_meta)),
            xytext=(0.18, -(z_B + r_meta) + 0.30), fontsize=9, color="#6a1b9a")
ax.annotate("", xy=(0, -(z_B + r_meta)), xytext=(0, -z_G),
            arrowprops=dict(arrowstyle="<->", color="#6a1b9a", lw=1.2))
ax.annotate("$GM<0$\n（不稳定）", xy=(-0.70, -(z_G + GM / 2)), fontsize=9, color="#6a1b9a")
ax.set_xlim(-0.75, 0.75)
ax.set_ylim(-H_c - 0.25, 0.35)
ax.set_aspect("equal")
ax.set_xlabel("$x$ [m]")
ax.set_ylabel("$z$ [m]")
ax.set_title("浮筒：$G$ 在 $M$ 之上，$GM<0$，静水中就会翻")
ax.grid(alpha=0.2)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec16_stability.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec16_stability.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
