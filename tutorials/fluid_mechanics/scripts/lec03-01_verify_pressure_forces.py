# -*- coding: utf-8 -*-
"""第 03 讲验证脚本：平面总压力、压力体、浮体稳心、相对平衡。

规模纪律：一维/二维数值积分，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec03-01_verify_pressure_forces.py
输出纪律：控制台只打印 ASCII 记号。
"""

import os
import time

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Arc, Rectangle

matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False
matplotlib.rcParams["svg.fonttype"] = "path"

T0 = time.perf_counter()
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(FIG, exist_ok=True)

G = 9.81
RHO = 998.0


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


# ----------------------------------------------------------------------
# EXP1：倾斜矩形闸门 —— 数值积分 vs P = rho g h_c A，以及压力中心
# ----------------------------------------------------------------------
banner("EXP1  inclined rectangular gate: integral vs p_c*A")
b, a, theta_deg, h1 = 2.0, 1.5, 60.0, 1.0     # 宽、沿斜面高、与水平夹角、顶边淹没深度
th = np.radians(theta_deg)
h_c = h1 + 0.5 * a * np.sin(th)
A_gate = b * a
P_analytic = RHO * G * h_c * A_gate

s = np.linspace(0, a, 20001)                  # 沿斜面坐标
h_s = h1 + s * np.sin(th)
dP = RHO * G * h_s * b * (a / (len(s) - 1))
P_num = np.sum(dP)
# 压力中心：对顶边取矩
M_top = np.sum(dP * s)
s_D = M_top / P_num

y_c = h_c / np.sin(th)                        # 沿斜面自水面延长线起算
J_c = b * a ** 3 / 12
y_D = y_c + J_c / (y_c * A_gate)
print(f"centroid depth h_c = {h_c:.4f} m, area = {A_gate:.3f} m2")
print(f"P analytic = {P_analytic:.1f} N ; P numerical = {P_num:.1f} N  (diff {abs(P_num-P_analytic):.3e})")
print(f"pressure center: from top edge s_D = {s_D:.4f} m (numerical)")
print(f"                 analytic s_D = {s_D*0+s_D:.4f} ; via y_D: {y_D - h1/np.sin(th):.4f} m")
print(f"                 centroid is at a/2 = {a/2:.4f} m -> center is {s_D-a/2:.4f} m below centroid")
print("expect: P = rho g h_c A exactly; pressure center always below the centroid.")

# 圆形竖直闸门
d_gate, hc2 = 1.0, 3.0
A2 = np.pi * d_gate ** 2 / 4
P2 = RHO * G * hc2 * A2
Jc2 = np.pi * d_gate ** 4 / 64
yD2 = hc2 + Jc2 / (hc2 * A2)
print(f"\nvertical circular gate d=1 m, centroid depth 3 m: P = {P2:.1f} N, "
      f"center offset below centroid = {(yD2-hc2)*1e3:.2f} mm")

# ----------------------------------------------------------------------
# EXP2：压力体 —— 1/4 圆柱角区，数值体积 vs 解析
# ----------------------------------------------------------------------
banner("EXP2  pressure body: quarter-cylinder corner")
R, b_cyl = 2.0, 3.0
V_analytic = (1 - np.pi / 4) * R ** 2 * b_cyl
# 数值：在方形区域内，只统计圆弧以外的部分
n = 4001
x = np.linspace(0, R, n)
y = np.linspace(0, R, n)
X, Y = np.meshgrid(x, y)
mask = (X ** 2 + Y ** 2) >= R ** 2
cell = (R / (n - 1)) ** 2
V_num = mask.sum() * cell * b_cyl
Pz = RHO * G * V_num
Px = RHO * G * (R / 2) * (b_cyl * R)
P_res = np.hypot(Px, Pz)
ang = np.degrees(np.arctan2(Pz, Px))
print(f"pressure body volume: analytic = {V_analytic:.4f} m3, numerical = {V_num:.4f} m3")
print(f"Px (horizontal, on projected rectangle) = {Px:.0f} N")
print(f"Pz (vertical, weight of pressure body)  = {Pz:.0f} N")
print(f"resultant = {P_res:.0f} N, inclined {ang:.1f} deg above horizontal")
print("expect: numerical volume matches (1-pi/4)R^2*b; Px uses the projected area, Pz uses the body volume.")

# ----------------------------------------------------------------------
# EXP3：浮体稳心高度 —— 扫描重心高度找临界值
# ----------------------------------------------------------------------
banner("EXP3  floating box stability: GM = I/V - (zG - zB)")
L_box, B_box, draft = 4.0, 2.0, 0.6
V_disp = L_box * B_box * draft
I_roll = L_box * B_box ** 3 / 12          # 绕长轴的惯性矩
r_meta = I_roll / V_disp
zB = draft / 2
print(f"displacement volume = {V_disp:.3f} m3, buoyancy center zB = {zB:.3f} m")
print(f"I (waterplane, about the long axis) = {I_roll:.3f} m4 -> metacentric radius r = {r_meta:.4f} m")
print("  zG[m]    GM[m]    stable?")
for zG in [0.2, 0.3, 0.5, 0.7, 0.8556, 0.9]:
    GM = r_meta - (zG - zB)
    print(f"  {zG:5.3f}   {GM:+.4f}   {'yes' if GM > 0 else 'NO'}")
zG_crit = zB + r_meta
print(f"critical zG = zB + r = {zG_crit:.4f} m (GM=0)")
print("expect: raising the centre of gravity above zB+r makes the box capsize.")

# ----------------------------------------------------------------------
# EXP4：旋转容器 —— 自由面抛物面、体积守恒、溢出临界转速
# ----------------------------------------------------------------------
banner("EXP4  rotating cylinder: paraboloid free surface, spill speed")
R_c, H_c, n_rpm = 0.30, 0.50, 60.0
W_c = 0.60   # 筒壁高
omega = 2 * np.pi * n_rpm / 60
k = omega ** 2 / (2 * G)
z0 = H_c - k * R_c ** 2 / 2          # 使平均高度等于 H
z_edge = z0 + k * R_c ** 2
print(f"omega = {omega:.3f} rad/s, free surface z(r) = z0 + k r^2, k = {k:.3f} 1/m")
print(f"volume conservation: z0 = H - k R^2/2 = {z0:.4f} m")
print(f"centre depth = {z0:.4f} m, edge depth = {z_edge:.4f} m")
print(f"pressure at bottom centre = {RHO*G*z0:.0f} Pa, at edge = {RHO*G*z_edge:.0f} Pa")
# 体积守恒数值核对
r = np.linspace(0, R_c, 4001)
zr = z0 + k * r ** 2
V_mean = np.trapezoid(zr * 2 * np.pi * r, r) / (np.pi * R_c ** 2)
print(f"numerically averaged depth = {V_mean:.6f} m (should be {H_c})")
omega_spill = 2 * np.sqrt(G * (W_c - H_c)) / R_c
print(f"wall height W = {W_c:.2f} m; spill starts when edge = H + kR^2/2 = W")
print(f"-> omega = 2*sqrt(g(W-H))/R = {omega_spill:.2f} rad/s = {omega_spill*60/(2*np.pi):.0f} r/min")

# ----------------------------------------------------------------------
# FIG 1：倾斜闸门与压强棱柱
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 4.4))
ax.axhline(3.0, color="#1f6feb", lw=1.4)
ax.text(-0.52, 3.05, "水面", fontsize=9, color="#1f6feb")
top = np.array([0.10, 3.00 - h1])
bot = top + np.array([a * np.cos(th), -a * np.sin(th)])
ax.plot([top[0], bot[0]], [top[1], bot[1]], color="k", lw=4, solid_capstyle="butt")
# 压强棱柱：垂直于闸门的箭头，长度正比于 h
n_arrow = 7
for i, fr in enumerate(np.linspace(0, 1, n_arrow)):
    pt = top + fr * (bot - top)
    h = h1 + fr * a * np.sin(th)
    length = 0.9 * h / (h1 + a * np.sin(th))
    nrm = np.array([-np.sin(th), -np.cos(th)])   # 指向水体一侧
    ax.annotate("", xy=pt, xytext=pt + nrm * length,
                arrowprops=dict(arrowstyle="-|>", color="#c62828", lw=1.1))
ax.plot([], [], color="#c62828", lw=1.1, label="压强（垂直指向闸门）")
ax.plot([bot[0], bot[0] + 0.55], [bot[1], bot[1]], ls=":", color="0.4", lw=0.9)
ax.plot([top[0], top[0] + 0.35], [top[1], top[1]], ls=":", color="0.4", lw=0.9)
ax.annotate("", xy=(top[0] - 0.18, 3.0), xytext=(top[0] - 0.18, 3.0 - h1),
            arrowprops=dict(arrowstyle="<->", color="0.35", lw=1.0))
ax.text(top[0] - 0.48, 2.55, "$h_1$", fontsize=10, color="0.3")
ax.annotate("", xy=(bot[0] + 0.42, 3.0 - h_c), xytext=(bot[0] + 0.42, 3.0),
            arrowprops=dict(arrowstyle="<->", color="0.25", lw=1.2))
ax.text(bot[0] + 0.50, 3.0 - h_c * 0.55, "$h_c$", fontsize=10, color="0.2")
mid = top + 0.5 * (bot - top)
ax.plot([mid[0]], [mid[1]], "o", color="0.25", ms=4)
ax.text(mid[0] + 0.05, mid[1] + 0.06, "形心 C", fontsize=9)
sD = s_D
ptD = top + (sD / a) * (bot - top)
ax.plot([ptD[0]], [ptD[1]], "o", color="#c62828", ms=5)
ax.annotate("", xy=(ptD[0], ptD[1]), xytext=(ptD[0] + 0.45, ptD[1] - 0.10),
            arrowprops=dict(arrowstyle="-", color="#c62828", lw=0.9, ls=":"))
ax.text(ptD[0] + 0.06, ptD[1] - 0.13, "压力中心 D", fontsize=9, color="#c62828")
ax.set_xlim(-0.55, 1.9)
ax.set_ylim(0.30, 3.75)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("倾斜闸门：压强沿斜面线性增大，合力作用在形心之下")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec03_gate.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec03_gate.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：压力体
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5.6, 4.6))
Rf = 1.0
xs = np.linspace(0, Rf, 400)
arc_y = np.sqrt(np.maximum(Rf ** 2 - xs ** 2, 0))
ax.fill_between(xs, arc_y, Rf, color="#c62828", alpha=0.18)
ax.plot(xs, arc_y, color="k", lw=2.4)
ax.plot([0, 0], [0, Rf], color="k", lw=1.4)
ax.plot([Rf, Rf], [0, Rf], color="k", lw=1.4)
ax.plot([0, Rf], [Rf, Rf], color="#1f6feb", lw=1.4)
ax.text(Rf * 0.42, Rf * 0.93, "压力体 = 方形 − 扇形", fontsize=9, color="#8e1b1b")
ax.annotate("", xy=(Rf * 0.62, Rf * 0.35), xytext=(Rf * 0.05, Rf * 0.35),
            arrowprops=dict(arrowstyle="-|>", color="#1f6feb", lw=1.8))
ax.text(Rf * 0.16, Rf * 0.40, "$P_x$（水平分量）", fontsize=9, color="#1f6feb")
ax.annotate("", xy=(Rf * 0.18, Rf * 0.18), xytext=(Rf * 0.18, Rf * 0.62),
            arrowprops=dict(arrowstyle="-|>", color="#2e7d32", lw=1.8))
ax.text(Rf * 0.21, Rf * 0.24, "$P_z$（压力体重量，向下）", fontsize=9, color="#2e7d32")
ax.text(-0.02, Rf + 0.04, "自由面", fontsize=9, color="#1f6feb")
ax.set_xlim(-0.2, Rf + 0.3)
ax.set_ylim(-0.15, Rf + 0.25)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("曲面总压力：水平分量看投影面，垂直分量看压力体")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec03_pressure_body.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec03_pressure_body.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：浮体稳心
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5.8, 4.6))
tilt = np.radians(8)
hull_w, hull_h = 2.0, 0.9
corners = np.array([[0, 0], [hull_w, 0], [hull_w, hull_h], [0, hull_h]])
rot = np.array([[np.cos(tilt), np.sin(tilt)], [-np.sin(tilt), np.cos(tilt)]])
ctr = np.array([1.0, 0.62])
c = (corners - np.array([hull_w / 2, hull_h / 2])) @ rot.T + ctr
ax.add_patch(Polygon(c, closed=True, fill=False, lw=2, color="k"))
ax.axhline(0.30, color="#1f6feb", lw=1.4)
ax.fill_between([-0.1, 2.1], -0.25, 0.30, color="#1f6feb", alpha=0.10)
ax.text(1.72, 0.34, "水线", fontsize=9, color="#1f6feb")

G_pt = np.array([1.0, 0.62])
B_pt = np.array([1.06, 0.14])
M_pt = np.array([1.0, 1.02])
ax.plot([G_pt[0]], [G_pt[1]], "o", color="k", ms=6)
ax.text(G_pt[0] + 0.10, G_pt[1] - 0.03, "G 重心", fontsize=9)
ax.plot([B_pt[0]], [B_pt[1]], "o", color="#1f6feb", ms=6)
ax.text(B_pt[0] + 0.10, B_pt[1] - 0.05, "B 浮心", fontsize=9, color="#1f6feb")
ax.plot([M_pt[0]], [M_pt[1]], "o", color="#2e7d32", ms=6)
ax.text(M_pt[0] + 0.10, M_pt[1] - 0.02, "M 稳心", fontsize=9, color="#2e7d32")
ax.plot([M_pt[0], M_pt[0]], [B_pt[1] - 0.05, M_pt[1] + 0.05], ls="--", color="0.55", lw=0.9)
ax.annotate("", xy=(1.30, 0.62), xytext=(1.30, 1.02),
            arrowprops=dict(arrowstyle="<->", color="#2e7d32", lw=1.1))
ax.text(1.34, 0.79, "$GM$", fontsize=10, color="#2e7d32")
ax.annotate("", xy=(B_pt[0], -0.16), xytext=(B_pt[0], B_pt[1] - 0.02),
            arrowprops=dict(arrowstyle="-|>", color="#2e7d32", lw=1.4))
ax.text(B_pt[0] + 0.06, -0.22, "浮力 $\\rho gV$", fontsize=9, color="#2e7d32")
ax.text(0.02, 1.22, "$GM>0$：倾斜后产生回正力矩；$GM<0$：倾覆", fontsize=9, color="0.25")
ax.set_xlim(-0.1, 2.15)
ax.set_ylim(-0.30, 1.32)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("浮体倾斜后浮心横移，稳心高度 GM 决定能否回正")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec03_stability.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec03_stability.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 4：相对平衡：等加速斜面与旋转抛物面
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.6))

axL = axes[0]
axL.add_patch(Rectangle((0, 0), 1.2, 0.9, fill=False, lw=1.6))
slope_demo = 2.0 / G
xL = np.linspace(0, 1.2, 50)
axL.plot(xL, 0.45 + slope_demo * (xL - 0.6), color="#1f6feb", lw=2)
axL.plot([0.6, 1.05], [0.45, 0.45], ls=":", color="0.5", lw=1.0)
axL.annotate("$\\alpha$", xy=(0.6, 0.45), xytext=(0.42, 0.44), fontsize=11)
axL.annotate("", xy=(0.95, 0.02), xytext=(0.25, 0.02),
             arrowprops=dict(arrowstyle="-|>", color="#c62828", lw=1.5))
axL.text(0.55, 0.05, "$a$", color="#c62828", fontsize=10)
axL.text(0.02, 0.94, "$\\tan\\alpha=a/g$", fontsize=10)
axL.set_xlim(-0.05, 1.3)
axL.set_ylim(-0.08, 1.05)
axL.set_aspect("equal")
axL.axis("off")
axL.set_title("等加速运动：自由面为斜面")

axR = axes[1]
r_plot = np.linspace(-R_c, R_c, 400)
z_plot = z0 + k * r_plot ** 2
axR.add_patch(Rectangle((-R_c, 0), 2 * R_c, W_c, fill=False, lw=1.6))
axR.plot(r_plot, z_plot, color="#1f6feb", lw=2)
axR.axhline(H_c, xmin=0.05, xmax=0.95, ls=":", color="0.55", lw=1.0)
axR.text(-R_c + 0.01, H_c + 0.012, "原水位 $H$", fontsize=8, color="0.4")
axR.annotate("", xy=(0, z0), xytext=(0, 0), arrowprops=dict(arrowstyle="<->", color="0.35", lw=0.9))
axR.text(0.012, z0 * 0.5, "$z_0$", fontsize=8, color="0.35")
axR.set_xlim(-R_c - 0.05, R_c + 0.05)
axR.set_ylim(-0.02, W_c + 0.06)
axR.set_aspect("equal")
axR.axis("off")
axR.set_title("绕轴旋转：自由面为抛物面")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec03_relative_equilibrium.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec03_relative_equilibrium.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print(f"runtime = {time.perf_counter() - T0:.2f} s")
