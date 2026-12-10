# -*- coding: utf-8 -*-
"""第 05 讲验证脚本：欧拉方程沿流线积分、伯努利常数、皮托/文丘里/出流。

规模纪律：一维采样与闭式公式，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec05-01_verify_bernoulli.py
输出纪律：控制台只打印 ASCII 记号。
"""

import os
import time

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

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
# EXP1：伯努利方程 = 沿流线积分的欧拉方程（数值核对）
# ----------------------------------------------------------------------
banner("EXP1  Bernoulli along a streamline: numeric check against Euler")
L_pipe = 2.0
A_in, A_out = 0.031416, 0.007854       # 0.2 m -> 0.1 m
Q = 0.05
x = np.linspace(0, L_pipe, 20001)
A_x = A_in + (A_out - A_in) * (x / L_pipe) ** 2
v_x = Q / A_x
dvdx = np.gradient(v_x, x)
p_in = 200e3
p_x = p_in + 0.5 * RHO * (v_x[0] ** 2 - v_x ** 2)
B_x = p_x + 0.5 * RHO * v_x ** 2
resid = np.gradient(p_x, x) + RHO * v_x * dvdx
print(f"inlet v = {v_x[0]:.3f} m/s, outlet v = {v_x[-1]:.3f} m/s")
print(f"inlet p = {p_x[0]/1e3:.3f} kPa, outlet p = {p_x[-1]/1e3:.3f} kPa")
print(f"Bernoulli constant spread = {B_x.max()-B_x.min():.3e} Pa (expect 0)")
print(f"max |dp/dx + rho v dv/dx| = {np.max(np.abs(resid)):.3f} Pa/m")
print(f"  relative to max |dp/dx| = {np.max(np.abs(resid))/np.max(np.abs(np.gradient(p_x, x)))*100:.4f} %")
print("expect: the residual is pure finite-difference error, not physics;")

# 水头形式
h_p = p_x / (RHO * G)
h_v = v_x ** 2 / (2 * G)
print(f"heads at inlet : p/gamma = {h_p[0]:.3f} m, v^2/2g = {h_v[0]:.4f} m, sum = {(h_p[0]+h_v[0]):.3f} m")
print(f"heads at outlet: p/gamma = {h_p[-1]:.3f} m, v^2/2g = {h_v[-1]:.3f} m, sum = {(h_p[-1]+h_v[-1]):.3f} m")

# ----------------------------------------------------------------------
# EXP2：文丘里管与皮托管
# ----------------------------------------------------------------------
banner("EXP2  Venturi meter and Pitot tube")
d1, d2, dp_v = 0.10, 0.04, 40e3
A1 = np.pi * d1 ** 2 / 4
A2 = np.pi * d2 ** 2 / 4
ratio = A1 / A2
v1 = np.sqrt(2 * dp_v / (RHO * (ratio ** 2 - 1)))
v2 = ratio * v1
Q_v = v1 * A1
print(f"Venturi: d1={d1}, d2={d2}, dp={dp_v/1e3:.0f} kPa; area ratio = {ratio:.3f}")
print(f"  v1 = {v1:.3f} m/s, v2 = {v2:.3f} m/s, Q = {Q_v:.5f} m3/s = {Q_v*1000:.2f} L/s")
print(f"  check Bernoulli: p1-p2 = 0.5*rho*(v2^2-v1^2) = {0.5*RHO*(v2**2-v1**2)/1e3:.2f} kPa")

rho_air = 1.2
dp_pitot = 2.5e3
v_air = np.sqrt(2 * dp_pitot / rho_air)
print(f"Pitot: dp = {dp_pitot/1e3:.1f} kPa in air (rho={rho_air}) -> v = {v_air:.2f} m/s = {v_air*3.6:.1f} km/h")

# ----------------------------------------------------------------------
# EXP3：托里拆利出流与流量系数
# ----------------------------------------------------------------------
banner("EXP3  Torricelli outflow and discharge coefficient")
h_head, d_hole = 3.0, 0.05
A_hole = np.pi * d_hole ** 2 / 4
v_th = np.sqrt(2 * G * h_head)
Q_th = v_th * A_hole
print(f"h = {h_head} m -> v_theory = sqrt(2gh) = {v_th:.3f} m/s, Q_theory = {Q_th*1000:.2f} L/s")
for cv, cc in [(0.97, 1.0), (0.97, 0.62)]:
    cd = cv * cc
    print(f"  Cv={cv}, Cc={cc} -> Cd={cd:.3f}, Q_real = {cd*Q_th*1000:.2f} L/s")
print("expect: a sharp-edged orifice has Cc about 0.62, so the real flow is about 40% less.")

# ----------------------------------------------------------------------
# EXP4：有旋流动中伯努利常数沿不同流线不同
# ----------------------------------------------------------------------
banner("EXP4  Bernoulli constant differs between streamlines in a rotational flow")
omega = 2.0
p0 = 101325.0
r = np.array([0.2, 0.4, 0.6, 0.8, 1.0])
p_r = p0 + 0.5 * RHO * omega ** 2 * r ** 2
v_r = omega * r
B_r = p_r + 0.5 * RHO * v_r ** 2
print("  r[m]   p[Pa]      v[m/s]   B=p+rho v^2/2 [Pa]")
for ri, pi_, vi, Bi in zip(r, p_r, v_r, B_r):
    print(f"  {ri:4.1f}   {pi_:9.1f}   {vi:6.2f}   {Bi:12.1f}")
print(f"B varies by {B_r.max()-B_r.min():.1f} Pa across streamlines (rigid rotation is rotational)")
print(f"analytic: B(r) - B(0) = rho*omega^2*r^2 = {RHO*omega**2*1.0**2:.1f} Pa at r=1")
print("expect: along one circular streamline B is constant; across streamlines it is NOT.")
print("        Bernoulli with ONE constant requires irrotational flow.")

# ----------------------------------------------------------------------
# FIG 1：皮托管与驻点
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 3.8))
xs = np.linspace(-1.6, 0.0, 200)
ys = 0.55 * np.sqrt(np.maximum(-xs, 0)) * 0.9
for off in [0.18, 0.38, 0.62, 0.95]:
    ax.plot(xs, ys * off / 0.62, color="0.72", lw=1.0)
    ax.plot(xs, -ys * off / 0.62, color="0.72", lw=1.0)
ax.plot([0, 1.4], [0, 0], color="k", lw=6, solid_capstyle="round")
ax.plot([0.0], [0.0], "o", color="#c62828", ms=7)
ax.annotate("驻点 S：$v=0$，$p=p_0$", xy=(0.02, 0.0), xytext=(0.25, 0.55),
            fontsize=9, color="#c62828",
            arrowprops=dict(arrowstyle="-|>", color="#c62828", lw=1.0))
ax.annotate("", xy=(-0.28, 0.30), xytext=(-0.62, 0.10),
            arrowprops=dict(arrowstyle="-|>", color="#1f6feb", lw=1.4))
ax.text(-0.95, 0.34, "来流 $v,\\ p$", fontsize=9, color="#1f6feb")
ax.text(0.55, 0.12, "皮托管（总压孔正对来流）", fontsize=9)
ax.text(-1.55, -0.72, "同一流线上用伯努利：$p+\\frac{1}{2}\\rho v^2=p_0$", fontsize=10)
ax.set_xlim(-1.7, 1.7)
ax.set_ylim(-0.85, 0.85)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("驻点与皮托管：动压全部转成静压")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec05_pitot.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec05_pitot.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：文丘里管沿程的 v、p
# ----------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.4, 4.8), sharex=True)
xv = np.linspace(0, 1.0, 400)
Av = np.where(xv < 0.35, A1, np.where(xv < 0.65, A1 - (A1 - A2) * (xv - 0.35) / 0.30, A2))
vv = Q_v / Av
pv = (p0 - 40e3) + 0.5 * RHO * (vv[0] ** 2 - vv ** 2)
ax1.plot(xv, vv, color="#1f6feb", lw=2)
ax1.set_ylabel("$v$ [m/s]")
ax1.set_title("文丘里管：截面缩小时流速升高、压强下降，两项之和不变")
ax1.grid(alpha=0.25)
ax2.plot(xv, pv / 1e3, color="#c62828", lw=2)
ax2.set_ylabel("$p$ [kPa]")
ax2.set_xlabel("沿管距离 [m]")
ax2.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec05_venturi.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec05_venturi.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：水头三项沿程（堆叠）
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.plot(x, h_p, label="压力水头 $p/\\gamma$", color="#c62828", lw=2)
ax.plot(x, h_v, label="速度水头 $v^2/2g$", color="#1f6feb", lw=2)
ax.plot(x, h_p + h_v, label="总水头 $H$", color="k", lw=2, ls="--")
ax.set_xlabel("沿管距离 [m]")
ax.set_ylabel("水头 [m]")
ax.set_title("压力水头下降多少，速度水头就升高多少：总水头不变")
ax.legend(fontsize=9)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec05_heads.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec05_heads.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print(f"runtime = {time.perf_counter() - T0:.2f} s")
