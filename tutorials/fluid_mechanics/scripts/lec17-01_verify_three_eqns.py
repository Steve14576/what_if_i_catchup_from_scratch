# -*- coding: utf-8 -*-
"""第 17 讲验证脚本：泵送系统能量闭合、变径弯管推力、泄空、洒水器动量矩。

规模纪律：闭式公式与一维迭代，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec17-01_verify_three_eqns.py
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
# EXP1：泵送系统全链路
# ----------------------------------------------------------------------
banner("EXP1  pump system: continuity -> losses -> energy -> power")
Q = 0.015
d1, L1, lam1 = 0.15, 8.0, 0.025
d2, L2, lam2 = 0.10, 60.0, 0.024
z_lift = 20.0
A1 = np.pi * d1 ** 2 / 4
A2 = np.pi * d2 ** 2 / 4
v1 = Q / A1
v2 = Q / A2
zeta_in, zeta_bend, zeta_out = 0.5, 0.75, 1.0

h_f1 = lam1 * L1 / d1 * v1 ** 2 / (2 * G)
h_j1 = zeta_in * v1 ** 2 / (2 * G)
h_f2 = lam2 * L2 / d2 * v2 ** 2 / (2 * G)
h_j2 = (2 * zeta_bend + zeta_out) * v2 ** 2 / (2 * G)
h_total = h_f1 + h_j1 + h_f2 + h_j2
# 标准口径：两断面都取在池面（v=0），出口速度头已作为出口损失计入 h_w
H_p = z_lift + h_total
# 等价口径：断面取到管出口（扣除出口损失，改记速度头），结果应相同
h_exit = zeta_out * v2 ** 2 / (2 * G)
H_p_alt = z_lift + (h_total - h_exit) + v2 ** 2 / (2 * G)
eta = 0.75
P_shaft = RHO * G * Q * H_p / eta

print(f"Q={Q*1e3:.0f} L/s, suction d={d1} m L={L1} m, discharge d={d2} m L={L2} m, lift {z_lift} m")
print(f"  v1 = {v1:.4f} m/s, v2 = {v2:.4f} m/s")
print(f"  suction friction  h_f1 = {h_f1:.4f} m")
print(f"  suction inlet     h_j1 = {h_j1:.4f} m")
print(f"  discharge friction h_f2 = {h_f2:.4f} m")
print(f"  discharge fittings h_j2 = {h_j2:.4f} m")
print(f"  total loss         h_w = {h_total:.4f} m")
print(f"  pump head H_p = z + h_w (sections at pool surfaces) = {H_p:.4f} m")
print(f"  check: pipe-exit bookkeeping = {H_p_alt:.4f} m (difference {abs(H_p-H_p_alt):.2e} m)")
print(f"  shaft power = rho g Q H / eta = {P_shaft/1e3:.3f} kW (eta=0.75)")
print("expect: the loss is dominated by the long small-bore discharge line (h_f2).")

# ----------------------------------------------------------------------
# EXP2：变径弯管推力
# ----------------------------------------------------------------------
banner("EXP2  reducing elbow: energy gives p2, momentum gives the force")
d_a, d_b = 0.15, 0.10
Q_b = 0.015
p_a = 150.0e3
A_a = np.pi * d_a ** 2 / 4
A_b = np.pi * d_b ** 2 / 4
v_a = Q_b / A_a
v_b = Q_b / A_b
# 忽略损失，能量方程给 p_b
p_b = p_a + RHO * (v_a ** 2 - v_b ** 2) / 2
Rx = p_a * A_a + RHO * Q_b * v_a
Ry = p_b * A_b + RHO * Q_b * v_b
R = np.hypot(Rx, Ry)
ang = np.degrees(np.arctan2(Ry, Rx))
print(f"d: {d_a} -> {d_b} m, Q={Q_b*1e3:.0f} L/s, p1={p_a/1e3:.0f} kPa gauge")
print(f"  v1={v_a:.4f}, v2={v_b:.4f} m/s")
print(f"  p2 = p1 + rho(v1^2-v2^2)/2 = {p_b/1e3:.3f} kPa")
print(f"  Rx = p1 A1 + rho Q v1 = {Rx:.1f} N")
print(f"  Ry = p2 A2 + rho Q v2 = {Ry:.1f} N")
print(f"  R = {R:.1f} N at {ang:.2f} deg above the inlet axis")
print("expect: the force is dominated by the pressure terms; the momentum terms are ~1%.")

# ----------------------------------------------------------------------
# EXP3：泄空（能量 + 连续性 + 积分）
# ----------------------------------------------------------------------
banner("EXP3  draining: energy gives v, continuity gives Q, integration gives t")
A_R, d_o, Cd, H0 = 1.0, 0.05, 0.621, 2.0
a_o = np.pi * d_o ** 2 / 4
t_dr = 2 * A_R / (Cd * a_o * np.sqrt(2 * G)) * np.sqrt(H0)
v0 = np.sqrt(2 * G * H0)
Q0 = Cd * a_o * v0
print(f"A_R={A_R} m2, d={d_o} m, H0={H0} m")
print(f"  initial velocity (torricelli, times Cv=1) = {v0:.4f} m/s")
print(f"  initial discharge Q0 = Cd a sqrt(2gH) = {Q0*1e3:.4f} L/s")
print(f"  average discharge  = Q0/2 = {Q0*1e3/2:.4f} L/s (since Q varies as sqrt(h))")
print(f"  volume to drain = {A_R*H0:.3f} m3")
print(f"  t from integration = {t_dr:.2f} s; V/(Q0/2) = {A_R*H0/(Q0/2):.2f} s")
print("expect: the two estimates agree within a few percent - averaging Q over sqrt(h)")
print("        is exact here because mean of sqrt(h) over the triangular curve is 1/2.")

# ----------------------------------------------------------------------
# EXP4：旋转洒水器
# ----------------------------------------------------------------------
banner("EXP4  rotating sprinkler: angular momentum")
R_arm, d_n, Q_tot = 0.20, 0.010, 2.0e-3
n_arm = 2
Q_arm = Q_tot / n_arm
A_n = np.pi * d_n ** 2 / 4
v_rel = Q_arm / A_n
T_lock = n_arm * RHO * Q_arm * v_rel * R_arm
omega_r = 0.0
print(f"R={R_arm} m, {n_arm} arms, nozzle d={d_n} m, Q_total={Q_tot*1e3:.1f} L/s")
print(f"  Q per arm = {Q_arm*1e3:.3f} L/s, v_rel = {v_rel:.4f} m/s")
print(f"  locked torque T = n rho Q_arm v_rel R = {T_lock:.4f} N.m")
for omega in [0.0, 10.0, 30.0]:
    vr_eff = v_rel - omega * R_arm
    T = n_arm * RHO * Q_arm * vr_eff * R_arm
    print(f"  omega={omega:5.1f} rad/s -> omega R={omega*R_arm:5.2f} m/s, v_rel_eff={vr_eff:6.3f}, T={T:7.4f} N.m")
print("expect: torque falls linearly with speed and reaches zero at omega = v_rel/R.")

# ----------------------------------------------------------------------
# FIG 1：泵送系统的 EGL / HGL
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.0, 4.0))
x_pool1, x_pump, x_pool2 = 0.0, 3.0, 9.0
z1, z2 = 0.0, z_lift
ax.axhline(z1, xmin=0.02, xmax=0.22, color="#1f6feb", lw=3)
ax.axhline(z2, xmin=0.78, xmax=0.98, color="#1f6feb", lw=3)
# 管道
ax.plot([0.0, 9.0], [0.3, 0.3], color="0.4", lw=2)
ax.plot([3.0, 3.0], [0.0, 0.6], color="0.4", lw=2)
ax.plot([9.0, 9.0], [0.3, z2], color="0.4", lw=2)
# EGL 与 HGL
egl_x = [0.0, 3.0, 3.0, 9.0, 9.0]
egl_y = [0.3, 0.3 - h_f1 - h_j1, 0.3 - h_f1 - h_j1 + H_p,
         0.3 - h_f1 - h_j1 + H_p - h_f2 - h_j2, z2]
hgl_y = [y - (v1 ** 2 / (2 * G) if i < 2 else v2 ** 2 / (2 * G)) for i, y in enumerate(egl_y)]
ax.plot(egl_x, egl_y, color="#c62828", lw=2, marker="o", ms=4, label="EGL")
ax.plot(egl_x, hgl_y, color="#2e7d32", lw=1.6, ls="--", marker="s", ms=4, label="HGL")
ax.annotate("泵", xy=(3.0, 0.55), xytext=(2.6, 3.2), fontsize=9,
            arrowprops=dict(arrowstyle="-|>", color="0.3", lw=1.0))
ax.annotate("$H_p$", xy=(3.35, (egl_y[1] + egl_y[2]) / 2), fontsize=10, color="#c62828")
ax.annotate("$h_w$", xy=(6.0, egl_y[3] + 1.2), fontsize=10, color="#c62828")
ax.set_xlabel("沿程位置 [m]")
ax.set_ylabel("水头 [m]")
ax.set_title("泵送系统：EGL 在泵处跃升 $H_p$，之后因损失单调下降")
ax.legend(fontsize=9)
ax.set_xlim(-0.3, 9.6)
ax.grid(alpha=0.2)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec17_egl_hgl.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec17_egl_hgl.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：弯管推力各分量的占比
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5.6, 3.8))
labels = ["$p_1A_1$", "$\\rho Qv_1$", "$p_2A_2$", "$\\rho Qv_2$"]
vals = [p_a * A_a / 1e3, RHO * Q_b * v_a / 1e3, p_b * A_b / 1e3, RHO * Q_b * v_b / 1e3]
bars = ax.bar(labels, vals, color=["#1f6feb", "#90caf9", "#1f6feb", "#90caf9"], width=0.55)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.03, f"{v:.2f}", ha="center", fontsize=9)
ax.set_ylabel("力 [kN]")
ax.set_title("弯管推力：压力项占绝对主导，动量项不到 1%")
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec17_elbow_terms.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec17_elbow_terms.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：洒水器力矩随转速
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.0, 3.6))
om = np.linspace(0, v_rel / R_arm, 200)
Tv = n_arm * RHO * Q_arm * (v_rel - om * R_arm) * R_arm
ax.plot(om, Tv, color="#c62828", lw=2)
ax.axhline(0, color="0.6", lw=0.8)
ax.set_xlabel("$\\omega$ [rad/s]")
ax.set_ylabel("$T$ [N·m]")
ax.set_title("洒水器：转速越高，相对速度越小，驱动力矩越小")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec17_sprinkler.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec17_sprinkler.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
