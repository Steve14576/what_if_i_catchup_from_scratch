# -*- coding: utf-8 -*-
"""第 04 讲验证脚本：流线与迹线、连续性、有旋与无旋。

规模纪律：小规模数值积分与采样，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec04-01_verify_kinematics.py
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


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


# ----------------------------------------------------------------------
# EXP1：非定常场中流线与迹线不同（u=x/(1+t), v=y）
# ----------------------------------------------------------------------
banner("EXP1  streamlines vs pathlines in an unsteady field")
print("field: u = x/(1+t), v = y")
# 流线（固定 t=1）：dy/dx = v/u = y(1+t)/x
t_fix = 1.0
print(f"streamline at t={t_fix}: dy/dx = y*(1+t)/x -> y = C * x^(1/(1+t))")
for x in [0.5, 1.0, 2.0, 3.0]:
    print(f"   through (1,1): y({x:.1f}) = {x**(1/(1+t_fix)):.4f}")
# 迹线：x=x0(1+t), y=y0 e^t -> y = y0 exp(x/x0 - 1)
print("pathline from (1,1) at t=0: x=(1+t), y=e^t -> y = exp(x-1)")
for x in [0.5, 1.0, 2.0, 3.0]:
    print(f"   x={x:.1f}: y = {np.exp(x-1):.4f}")
print(f"at x=2: streamline y={2**(1/(1+t_fix)):.4f}, pathline y={np.exp(1):.4f}")
print("expect: they coincide only for steady flow (or at special instants).")

# 数值积分迹线，核对解析解
x0, y0 = 1.0, 1.0
dt = 1e-4
t = 0.0
xs, ys = [x0], [y0]
x, y = x0, y0
for _ in range(30000):
    x += dt * x / (1 + t)
    y += dt * y
    t += dt
    if abs(t - 1.0) < dt / 2:
        xs.append(x); ys.append(y)
x_num, y_num = xs[-1], ys[-1]
print(f"numerical pathline at t=1: ({x_num:.5f}, {y_num:.5f}); analytic ({2.0:.5f}, {np.e:.5f})")

# ----------------------------------------------------------------------
# EXP2：u=ax, v=-ay —— 无旋、不可压、流线为双曲线
# ----------------------------------------------------------------------
banner("EXP2  u = a x, v = -a y: irrotational, incompressible, hyperbolic streamlines")
a = 0.1
x = np.linspace(-2, 2, 401)
y = np.linspace(-2, 2, 401)
X, Y = np.meshgrid(x, y)
u = a * X
v = -a * Y
div = np.gradient(u, x, axis=1) + np.gradient(v, y, axis=0)
vort = 0.5 * (np.gradient(v, x, axis=1) - np.gradient(u, y, axis=0))
print(f"divergence max |div v| = {np.max(np.abs(div)):.2e} 1/s (expect 0 -> incompressible)")
print(f"rotation  max |omega_z| = {np.max(np.abs(vort)):.2e} 1/s (expect 0 -> irrotational)")
print("streamlines: dx/(ax) = dy/(-ay) -> xy = const (hyperbolas)")
for c in [0.5, 1.0, 2.0]:
    print(f"   xy = {c}: passes ({c:.1f},1), ({1:.1f},{c:.1f}), ({-c:.1f},-1)")
print("acceleration: ax = a^2 x, ay = a^2 y (points outward from the origin)")

# ----------------------------------------------------------------------
# EXP3：连续性方程 —— 变径管与变密度
# ----------------------------------------------------------------------
banner("EXP3  continuity: area change and density change")
d1, d2, v1 = 0.20, 0.10, 1.5
A1 = np.pi * d1 ** 2 / 4
A2 = np.pi * d2 ** 2 / 4
v2 = v1 * A1 / A2
Q = v1 * A1
print(f"pipe d1={d1} m -> d2={d2} m, v1={v1} m/s")
print(f"  A1={A1:.5f}, A2={A2:.5f} m2; v2 = v1*A1/A2 = {v2:.3f} m/s")
print(f"  Q = {Q:.5f} m3/s = {Q*1000:.2f} L/s")
print(f"  check: v1*A1 - v2*A2 = {v1*A1 - v2*A2:.2e} (expect 0)")

rho1, rho2, vg1 = 1.20, 0.90, 10.0
vg2 = rho1 * vg1 / rho2
print(f"\ngas: rho1={rho1}, v1={vg1} m/s, rho2={rho2} -> v2 = {vg2:.3f} m/s")
print("expect: same mass flow; volume flow is NOT conserved when density changes.")

# 分支管：Q = Q1 + Q2
Q_tot = 0.050
split = 0.6
print(f"\nbranching: Q={Q_tot:.3f} m3/s, 60/40 split -> {Q_tot*split:.4f} + {Q_tot*(1-split):.4f}")

# ----------------------------------------------------------------------
# EXP4：刚体旋转 vs 自由涡 —— "转"不等于"有旋"
# ----------------------------------------------------------------------
banner("EXP4  rigid-body rotation vs free vortex")
omega = 2.0
Gamma = 10.0
r = np.array([0.25, 0.5, 1.0, 2.0, 4.0])
v_rigid = omega * r
v_free = Gamma / (2 * np.pi * r)
print("  r[m]   v_rigid[m/s]   v_free[m/s]")
for ri, vr, vf in zip(r, v_rigid, v_free):
    print(f"  {ri:5.2f}   {vr:10.3f}   {vf:10.3f}")
print(f"\nvorticity: rigid body = 2*omega = {2*omega:.2f} 1/s everywhere")
print(f"           free vortex = 0 everywhere except the origin")
circ_rigid = 2 * np.pi * r[2] * v_rigid[2]
circ_free = Gamma
print(f"circulation on r=1 m: rigid = {circ_rigid:.3f} m2/s, free vortex = {circ_free:.3f} m2/s")
print("expect: rigid body rotates AND is rotational; free vortex rotates but is irrotational.")

# ----------------------------------------------------------------------
# FIG 1：流线与迹线
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 4.4))
xs = np.linspace(0.12, 3.2, 400)
ax.plot(xs, np.sqrt(xs), color="#1f6feb", lw=2.2, label="流线（t=1）：$y=\\sqrt{x}$")
xe = np.linspace(0.12, 3.2, 400)
ax.plot(xe, np.exp(xe - 1), color="#c62828", lw=2.2, label="迹线（t=0 从 (1,1) 出发）：$y=e^{x-1}$")
for xv in [0.3, 3.0]:
    ax.annotate("", xy=(xv + 0.25, xv ** 0.5), xytext=(xv, xv ** 0.5),
                arrowprops=dict(arrowstyle="-|>", color="#1f6feb", lw=1.0))
ax.plot([1], [1], "ko", ms=5)
ax.text(1.06, 0.92, "同一时刻、同一点", fontsize=9)
ax.set_xlim(0, 3.3)
ax.set_ylim(0, 3.0)
ax.set_xlabel("$x$")
ax.set_ylabel("$y$")
ax.set_title("非定常流动中，流线与迹线是两条不同的曲线")
ax.legend(fontsize=9, loc="upper left")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec04_stream_path.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec04_stream_path.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：总流：变径管、断面、湿周
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 3.8))
# 收缩管轮廓
x1 = np.linspace(0, 1.2, 100)
r_top = np.where(x1 < 0.4, 0.5, np.where(x1 < 1.0, 0.5 - 0.25 * (x1 - 0.4) / 0.6, 0.25))
ax.plot(x1, r_top, color="k", lw=2)
ax.plot(x1, -r_top, color="k", lw=2)
ax.plot([0.15, 0.15], [-r_top[12], r_top[12]], color="#1f6feb", lw=2.4)
ax.plot([1.05, 1.05], [-r_top[87], r_top[87]], color="#1f6feb", lw=2.4)
ax.text(0.09, 0.56, "$A_1$", color="#1f6feb", fontsize=11)
ax.text(1.0, 0.32, "$A_2$", color="#1f6feb", fontsize=11)
for yy in [-0.2, 0.0, 0.2]:
    ax.annotate("", xy=(0.95, yy * 1.2), xytext=(0.35, yy),
                arrowprops=dict(arrowstyle="-|>", color="0.65", lw=1.0))
ax.text(0.45, -0.62, "流束：无数流线围成的管状流体", fontsize=9, color="0.3")
ax.text(0.02, -0.72, "总流 = 全部流束", fontsize=9, color="0.3")
ax.set_xlim(-0.05, 1.35)
ax.set_ylim(-0.85, 0.75)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("过流断面、流束与总流：连续性方程就写在两个断面之间")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec04_streamtube.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec04_streamtube.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：刚体旋转与自由涡
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.6))
for ax, kind in zip(axes, ["rigid", "free"]):
    th = np.linspace(0, 2 * np.pi, 400)
    for rr in [0.4, 0.8, 1.2]:
        ax.plot(rr * np.cos(th), rr * np.sin(th), color="0.75", lw=0.9)
    for ang in np.linspace(0, 2 * np.pi, 9)[:-1]:
        for rr in [0.4, 0.8, 1.2]:
            vv = omega * rr if kind == "rigid" else Gamma / (2 * np.pi * rr)
            vv *= 0.28
            ax.annotate("", xy=(rr * np.cos(ang) - vv * np.sin(ang), rr * np.sin(ang) + vv * np.cos(ang)),
                        xytext=(rr * np.cos(ang), rr * np.sin(ang)),
                        arrowprops=dict(arrowstyle="-|>", color="#1f6feb", lw=1.0))
    ax.set_xlim(-1.7, 1.7)
    ax.set_ylim(-1.7, 1.7)
    ax.set_aspect("equal")
    ax.axis("off")
    if kind == "rigid":
        ax.set_title("刚体旋转 $v_\\theta=\\omega r$：有旋")
    else:
        ax.set_title("自由涡 $v_\\theta=\\Gamma/(2\\pi r)$：无旋")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec04_rotation.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec04_rotation.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print(f"runtime = {time.perf_counter() - T0:.2f} s")
