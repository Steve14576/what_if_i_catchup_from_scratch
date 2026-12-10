# -*- coding: utf-8 -*-
"""第 07 讲验证脚本：动量方程求弯管推力、射流冲击力、洒水器转矩。

规模纪律：闭式公式与一维扫描，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec07-01_verify_momentum.py
输出纪律：控制台只打印 ASCII 记号。
"""

import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, FancyArrowPatch

matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False
matplotlib.rcParams["svg.fonttype"] = "path"

T0 = None  # 本环境 perf_counter/process_time 会在虚拟机挂起后跳变，故不报计时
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
# EXP1：90 度弯管推力 —— 压力项 + 动量项
# ----------------------------------------------------------------------
banner("EXP1  thrust on a 90-degree bend")
d, Q, p1g, p2g = 0.20, 0.10, 200e3, 150e3
A = np.pi * d ** 2 / 4
v = Q / A
Fx = p1g * A + RHO * Q * v        # 弯管对流体的反力分量
Fy = p2g * A + RHO * Q * v
F = np.hypot(Fx, Fy)
ang = np.degrees(np.arctan2(Fy, Fx))
print(f"d = {d} m, Q = {Q} m3/s -> v = {v:.3f} m/s, A = {A:.5f} m2")
print(f"pressure term at inlet  p1*A = {p1g*A:.0f} N")
print(f"momentum term           rho*Q*v = {RHO*Q*v:.0f} N")
print(f"R_x = p1*A + rho*Q*v = {Fx:.0f} N")
print(f"R_y = p2*A + rho*Q*v = {Fy:.0f} N")
print(f"resultant = {F:.0f} N, direction {ang:.1f} deg from x")
print("expect: in a pressurised bend the pressure term dominates; the momentum term is a few percent.")

print("\nsame bend but with a free jet outlet (p2 = 0):")
Fx2 = p1g * A + RHO * Q * v
Fy2 = RHO * Q * v
print(f"  R_x = {Fx2:.0f} N, R_y = {Fy2:.0f} N, |R| = {np.hypot(Fx2,Fy2):.0f} N")

# 推力随转角的变化
banner("EXP1b  bend thrust vs turning angle (p2 = 0)")
theta = np.linspace(0, 180, 181)
th = np.radians(theta)
Rx = p1g * A + RHO * Q * v * (1 - np.cos(th))
Ry = RHO * Q * v * np.sin(th)
Rmag = np.hypot(Rx, Ry)
print("  theta[deg]   Rx[N]    Ry[N]    |R|[N]")
for t in [0, 45, 90, 135, 180]:
    i = int(t)
    print(f"  {t:10.0f}   {Rx[i]:7.0f}  {Ry[i]:7.0f}  {Rmag[i]:8.0f}")
print(f"Ry peaks at 90 deg ({Ry[90]:.0f} N); Rx keeps growing with the turning angle.")

# ----------------------------------------------------------------------
# EXP2：射流冲击力与功率（叶片以 u 后退）
# ----------------------------------------------------------------------
banner("EXP2  jet impingement on a moving bucket")
d_j, v_j = 0.05, 20.0
A_j = np.pi * d_j ** 2 / 4
Q_j = A_j * v_j
beta = 180.0
k = 1 - np.cos(np.radians(beta))
F_static = RHO * Q_j * v_j * k
print(f"d = {d_j} m, v = {v_j} m/s -> A = {A_j:.6f} m2, Q = {Q_j:.5f} m3/s")
print(f"static bucket, beta = {beta:.0f} deg: F = rho*Q*v*(1-cos beta) = {F_static:.1f} N")
u = np.linspace(0, v_j, 401)
F_u = RHO * Q_j * (v_j - u) * k
P_u = F_u * u
i_max = int(np.argmax(P_u))
print(f"power peaks at u/v = {u[i_max]/v_j:.3f}, P_max = {P_u[i_max]:.0f} W")
print(f"jet kinetic power = 0.5*rho*Q*v^2 = {0.5*RHO*Q_j*v_j**2:.0f} W")
print("expect: optimum bucket speed is half the jet speed; then a 180-deg bucket reaches 100% ideal efficiency.")
for frac in [0.25, 0.5, 0.75]:
    uu = frac * v_j
    print(f"  u/v={frac:.2f}: F={RHO*Q_j*(v_j-uu)*k:.0f} N, P={RHO*Q_j*(v_j-uu)*k*uu:.0f} W")

# ----------------------------------------------------------------------
# EXP3：洒水器转矩与转速
# ----------------------------------------------------------------------
banner("EXP3  rotating sprinkler: torque and steady speed")
Q_s, A_each, R_arm = 0.001, 1.0e-4, 0.20
v_rel0 = Q_s / (2 * A_each)
T0 = RHO * Q_s * v_rel0 * R_arm
print(f"Q = {Q_s} m3/s, each nozzle {A_each} m2 -> relative exit speed {v_rel0:.2f} m/s")
print(f"locked rotor torque = rho*Q*v_rel*R = {T0:.3f} N.m")
for T_fric in [0.30, 0.50, 0.80]:
    v_rel = T_fric / (RHO * Q_s * R_arm)
    omega = (v_rel0 - v_rel) / R_arm
    print(f"  friction {T_fric:.2f} N.m -> v_rel = {v_rel:.3f} m/s, omega = {omega:.2f} rad/s = {omega*60/(2*np.pi):.0f} r/min")

# ----------------------------------------------------------------------
# FIG 1：90 度弯管控制体
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 4.4))
ax.add_patch(Arc((0.9, 0.9), 1.8, 1.8, theta1=180, theta2=270, lw=14, color="0.75"))
ax.add_patch(Arc((0.9, 0.9), 1.8, 1.8, theta1=180, theta2=270, lw=2, color="k"))
ax.add_patch(FancyArrowPatch((-0.6, 0.9), (0.25, 0.9), arrowstyle="-|>", mutation_scale=18,
                             color="#1f6feb", lw=2))
ax.add_patch(FancyArrowPatch((0.9, 0.25), (0.9, -0.55), arrowstyle="-|>", mutation_scale=18,
                             color="#1f6feb", lw=2))
ax.text(-0.62, 1.02, "$v_1,\\ p_1$", fontsize=10, color="#1f6feb")
ax.text(1.02, -0.55, "$v_2,\\ p_2$", fontsize=10, color="#1f6feb")
ax.add_patch(FancyArrowPatch((0.80, 0.58), (0.40, 0.20), arrowstyle="-|>", mutation_scale=16,
                             color="#c62828", lw=1.8))
ax.text(0.30, 0.05, "$R$：壁面对流体的作用力", fontsize=9, color="#c62828")
ax.annotate("控制体：取弯管内的流体", xy=(1.05, 1.55), xytext=(0.2, 1.75), fontsize=9,
            arrowprops=dict(arrowstyle="-|>", color="0.4", lw=0.9))
ax.set_xlim(-0.8, 2.2)
ax.set_ylim(-0.8, 1.95)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("弯管控制体：压力只从进出口作用，壁面反力是待求量")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec07_bend.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec07_bend.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：射流冲击叶片
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 3.6))
ax.add_patch(Arc((1.9, 0.0), 1.2, 2.2, theta1=120, theta2=240, lw=3, color="0.3"))
ax.add_patch(FancyArrowPatch((-0.4, 0.0), (1.2, 0.0), arrowstyle="-|>", mutation_scale=18,
                             color="#1f6feb", lw=2.2))
ax.text(-0.45, 0.12, "$v$", fontsize=11, color="#1f6feb")
ax.add_patch(FancyArrowPatch((1.25, 0.05), (0.55, 0.75), arrowstyle="-|>", mutation_scale=14,
                             color="0.45", lw=1.4, linestyle="--"))
ax.add_patch(FancyArrowPatch((1.25, -0.05), (0.55, -0.75), arrowstyle="-|>", mutation_scale=14,
                             color="0.45", lw=1.4, linestyle="--"))
ax.add_patch(FancyArrowPatch((1.95, 0.0), (2.55, 0.0), arrowstyle="-|>", mutation_scale=16,
                             color="#c62828", lw=2.0))
ax.text(2.15, 0.12, "$R$", fontsize=11, color="#c62828")
ax.text(0.2, -0.55, "射流偏转 180°：动量变化 $2\\rho Qv$，冲击力最大", fontsize=9)
ax.set_xlim(-0.6, 2.9)
ax.set_ylim(-0.9, 0.9)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("射流冲击：力由动量通量的变化决定，与压力无关")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec07_jet.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec07_jet.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：叶片功率随 u/v
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 3.8))
uv = u / v_j
ax.plot(uv, P_u / 1000, color="#1f6feb", lw=2)
ax.axvline(0.5, color="0.5", ls=":", lw=1.0)
ax.plot([0.5], [P_u[i_max] / 1000], "o", color="#c62828")
ax.annotate(f"$u/v=0.5$：{P_u[i_max]/1000:.2f} kW", (0.5, P_u[i_max] / 1000),
            textcoords="offset points", xytext=(10, -14), fontsize=9, color="#c62828")
ax.set_xlabel("叶片速度与射流速度之比 $u/v$")
ax.set_ylabel("叶片获得功率 [kW]")
ax.set_title("叶片跑得太快或太慢都拿不到最大功率")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec07_bucket_power.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec07_bucket_power.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
