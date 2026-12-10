# -*- coding: utf-8 -*-
"""第 23 讲（整卷实战一）答案核算脚本。所有卷面数字由此脚本给出。

规模纪律：闭式公式，目标 < 3 秒。
用法：uv run --with numpy --with matplotlib python lec23-01_verify_paper1.py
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
RHO = 998.0


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


# ----------------------------------------------------------------------
# 卷二 5：矩形闸门
# ----------------------------------------------------------------------
banner("Q5  rectangular gate hinged at the top edge")
b_g, h_g, d_top = 2.5, 3.5, 0.8
z_c = d_top + h_g / 2
A_g = b_g * h_g
P = RHO * G * z_c * A_g
J_c = b_g * h_g ** 3 / 12
z_D = z_c + J_c / (z_c * A_g)
M_h = P * (z_D - d_top)
F = M_h / h_g
print(f"b={b_g}, h={h_g}, top depth={d_top}")
print(f"  z_c={z_c:.4f} m, A={A_g:.4f} m2")
print(f"  P = {P/1e3:.3f} kN")
print(f"  J_c={J_c:.4f} m4, z_D={z_D:.4f} m (below centroid by {z_D-z_c:.4f})")
print(f"  M about hinge = {M_h/1e3:.3f} kN.m")
print(f"  lifting force at bottom = {F/1e3:.3f} kN")

# ----------------------------------------------------------------------
# 卷二 6：弧形闸门
# ----------------------------------------------------------------------
banner("Q6  radial gate and the effect of an off-centre hinge")
R_q, b_q, e_off = 1.2, 4.0, 0.2
Px = RHO * G * R_q ** 2 * b_q / 2
V = R_q ** 2 * b_q * (1 - np.pi / 4)
Pz = RHO * G * V
P_res = np.hypot(Px, Pz)
ang = np.degrees(np.arctan2(Pz, Px))
M_off = P_res * e_off * np.sin(np.radians(90 - ang))
print(f"R={R_q}, b={b_q}")
print(f"  Px = {Px/1e3:.3f} kN, V = {V:.4f} m3, Pz = {Pz/1e3:.3f} kN")
print(f"  resultant = {P_res/1e3:.3f} kN at {ang:.2f} deg")
print(f"  moment about the centre = 0")
print(f"  hinge 0.2 m below centre: lever arm = {e_off*np.sin(np.radians(90-ang)):.4f} m, M = {M_off/1e3:.4f} kN.m")

# ----------------------------------------------------------------------
# 卷三 7：泵送系统
# ----------------------------------------------------------------------
banner("Q7  pump system with discharge pressure")
Q = 0.012
d1, L1, lam1 = 0.12, 6.0, 0.026
d2, L2, lam2 = 0.08, 45.0, 0.025
z_lift, eta = 18.0, 0.72
A1 = np.pi * d1 ** 2 / 4
A2 = np.pi * d2 ** 2 / 4
v1, v2 = Q / A1, Q / A2
h_f1 = lam1 * L1 / d1 * v1 ** 2 / (2 * G)
h_j1 = 0.5 * v1 ** 2 / (2 * G)
h_f2 = lam2 * L2 / d2 * v2 ** 2 / (2 * G)
h_j2 = (2 * 0.75 + 1.0) * v2 ** 2 / (2 * G)
h_w = h_f1 + h_j1 + h_f2 + h_j2
H_p = z_lift + h_w
P_shaft = RHO * G * Q * H_p / eta
p_out = RHO * G * (z_lift + h_f2 + h_j2 - v2 ** 2 / (2 * G))
print(f"Q={Q*1e3:.0f} L/s, suction d={d1} L={L1}, discharge d={d2} L={L2}, lift={z_lift} m")
print(f"  v1={v1:.4f}, v2={v2:.4f} m/s")
print(f"  h_f1={h_f1:.4f}, h_j1={h_j1:.4f}, h_f2={h_f2:.4f}, h_j2={h_j2:.4f}")
print(f"  h_w={h_w:.4f} m, H_p={H_p:.4f} m")
print(f"  shaft power = {P_shaft/1e3:.4f} kW")
print(f"  discharge pressure p_out = {p_out/1e3:.2f} kPa")
print("expect: h_f2 dominates; p_out is set by the remaining lift plus downstream loss.")

# ----------------------------------------------------------------------
# 卷三 8：两种弯管对比
# ----------------------------------------------------------------------
banner("Q8  two elbows at the same flow")
Q8 = 0.020
# (a) 90 deg, reducing
da, db = 0.15, 0.10
Aa, Ab = np.pi * da ** 2 / 4, np.pi * db ** 2 / 4
va, vb = Q8 / Aa, Q8 / Ab
pa = 180e3
pb = pa + RHO * (va ** 2 - vb ** 2) / 2
Rax = pa * Aa + RHO * Q8 * va
Ray = pb * Ab + RHO * Q8 * vb
Ra = np.hypot(Rax, Ray)
anga = np.degrees(np.arctan2(Ray, Rax))
print("(a) 90 deg, 0.15 -> 0.10 m")
print(f"  v: {va:.4f} -> {vb:.4f} m/s, p2 = {pb/1e3:.2f} kPa")
print(f"  Rx={Rax:.1f} N, Ry={Ray:.1f} N, R={Ra:.1f} N at {anga:.2f} deg")

# (b) 45 deg, constant diameter
d_c = 0.12
Ac = np.pi * d_c ** 2 / 4
vc = Q8 / Ac
pc = pa
Rb_x = (np.cos(np.radians(45)) - 1) * (RHO * Q8 * vc) - pa * Ac * (1 - np.cos(np.radians(45)))
Rb_y = np.sin(np.radians(45)) * (RHO * Q8 * vc + pa * Ac)
Rb = np.hypot(Rb_x, Rb_y)
angb = np.degrees(np.arctan2(Rb_y, abs(Rb_x)))
print("(b) 45 deg, constant 0.12 m")
print(f"  v={vc:.4f} m/s, p constant {pc/1e3:.0f} kPa")
print(f"  Rx={Rb_x:.1f} N, Ry={Rb_y:.1f} N, R={Rb:.1f} N at {angb:.2f} deg from the inlet axis")
print(f"  ratio R(b)/R(a) = {Rb/Ra:.3f}")
print("expect: the 45 deg elbow needs only about half the support force of the 90 deg one.")

# ----------------------------------------------------------------------
# FIG：卷面知识分布
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.0, 3.4))
labels = ["概念辨析\n(20 分)", "静力计算\n(30 分)", "三大方程\n(50 分)"]
vals = [20, 30, 50]
bars = ax.barh(labels, vals, color=["#90caf9", "#1f6feb", "#c62828"], height=0.5)
for b_, v in zip(bars, vals):
    ax.text(v + 1, b_.get_y() + b_.get_height() / 2, f"{v}%", va="center", fontsize=10)
ax.set_xlim(0, 60)
ax.set_xlabel("分值")
ax.set_title("整卷实战一：分值分布（重点在三大方程）")
ax.grid(axis="x", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec23_paper1_weights.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec23_paper1_weights.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
