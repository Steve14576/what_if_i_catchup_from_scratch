# -*- coding: utf-8 -*-
"""第 13 讲验证脚本：库埃特/泊肃叶精确解、三种速度剖面、涡粘量级。

规模纪律：一维剖面与积分，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec13-01_verify_ns.py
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
# EXP1：库埃特流与平板泊肃叶流
# ----------------------------------------------------------------------
banner("EXP1  Couette flow and plane Poiseuille flow")
h, U, mu = 0.010, 0.50, 0.10
tau = mu * U / h
print(f"Couette: h={h} m, U={U} m/s, mu={mu} Pa.s -> tau = mu U/h = {tau:.3f} Pa")
print("         velocity profile is linear: u(y) = U y/h")

H_p, dpdx, mu_p = 0.002, 1000.0, 0.10
u_max = dpdx * H_p ** 2 / (8 * mu_p)
Q_plates = dpdx * H_p ** 3 / (12 * mu_p)     # 单位宽度流量
print(f"\nPlane Poiseuille: gap H={H_p*1e3:.1f} mm, dp/dx={dpdx} Pa/m, mu={mu_p}")
print(f"  u_max = (dp/dx) H^2/(8 mu) = {u_max*1e3:.3f} mm/s")
print(f"  Q per unit width = (dp/dx) H^3/(12 mu) = {Q_plates:.3e} m2/s")

# 圆管泊肃叶：与 09 讲互证
d, dp, L, mu2 = 0.010, 2000.0, 2.0, 0.10
umax_pipe = dp * d ** 2 / (16 * mu2 * L)
vbar_pipe = dp * d ** 2 / (32 * mu2 * L)
print(f"\nPipe Poiseuille: d={d} m, dp={dp} Pa over L={L} m")
print(f"  u_max = dp d^2/(16 mu L) = {umax_pipe:.5f} m/s")
print(f"  v_bar = dp d^2/(32 mu L) = {vbar_pipe:.5f} m/s  (u_max/v_bar = {umax_pipe/vbar_pipe:.3f})")
print("expect: exactly 2.000 - the parabolic profile from Lecture 09 is the N-S exact solution.")

# ----------------------------------------------------------------------
# EXP2：三种速度剖面（同一平均流速）
# ----------------------------------------------------------------------
banner("EXP2  laminar vs 1/7 law vs log law at the same mean velocity")
R, vbar, nu = 0.05, 2.0, 1.0e-6
Re = vbar * 2 * R / nu
lam = 0.3164 / Re ** 0.25
u_star = vbar * np.sqrt(lam / 8)
print(f"R={R} m, v_bar={vbar} m/s, nu={nu} -> Re={Re:.0f}")
print(f"Blasius lambda = {lam:.5f}, u_star = v_bar sqrt(lambda/8) = {u_star:.4f} m/s")
print(f"laminar u_max = 2 v_bar = {2*vbar:.3f} m/s")
print(f"1/7 law u_max = v_bar/0.8167 = {vbar/0.8167:.3f} m/s")
print(f"log law at y=R (0.05 m): u/u* = {2.5*np.log(R*u_star/nu)+5.0:.2f} -> u = {(2.5*np.log(R*u_star/nu)+5.0)*u_star:.3f} m/s")
print("expect: turbulent profiles are flatter - the centre is only ~1.2 v_bar, not 2 v_bar.")

# 涡粘量级
y = np.linspace(1e-4, R * 0.99, 400)
l_mix = 0.41 * y * np.sqrt(1 - y / R)
du_dy = np.gradient((2.5 * np.log(y * u_star / nu) + 5.0) * u_star, y)
nu_t = l_mix ** 2 * np.abs(du_dy)
print(f"eddy viscosity at y=R/2: nu_t = {np.interp(R/2, y, nu_t):.3e} m2/s, nu_t/nu = {np.interp(R/2, y, nu_t)/nu:.0f}")
print("expect: eddy viscosity is 2-3 orders of magnitude larger than molecular viscosity.")

# ----------------------------------------------------------------------
# EXP3：N-S 量级分析 —— 惯性项与粘性项之比就是 Re
# ----------------------------------------------------------------------
banner("EXP3  order-of-magnitude analysis of the N-S equation")
rho, Lc, Uc = 998.0, 0.1, 2.0
mu3 = rho * nu
inertia = rho * Uc ** 2 / Lc
viscous = mu3 * Uc / Lc ** 2
print(f"rho={rho}, L={Lc} m, U={Uc} m/s")
print(f"  inertia ~ rho U^2/L = {inertia:.1f} Pa/m")
print(f"  viscous ~ mu U/L^2 = {viscous:.3f} Pa/m")
print(f"  ratio = {inertia/viscous:.0f}, and rho U L/mu = {rho*Uc*Lc/mu3:.0f}")
print("expect: the ratio IS the Reynolds number - that is why Re governs the balance.")

# ----------------------------------------------------------------------
# FIG 1：库埃特与泊肃叶
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.8))
yy = np.linspace(0, 1, 200)
axes[0].plot(yy, yy, color="#1f6feb", lw=2)
axes[0].set_xlabel("$u/U$")
axes[0].set_ylabel("$y/h$")
axes[0].set_title("库埃特流：线性剖面")
axes[0].grid(alpha=0.25)
axes[1].plot(4 * yy * (1 - yy), yy, color="#c62828", lw=2)
axes[1].set_xlabel("$u/u_{max}$")
axes[1].set_ylabel("$y/H$")
axes[1].set_title("平板泊肃叶流：抛物线剖面")
axes[1].grid(alpha=0.25)
fig.suptitle("N-S 方程的两个精确解", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec13_exact_solutions.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec13_exact_solutions.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：三种速度剖面
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.2))
eta = np.linspace(0, 1, 400)
u_lam = 2 * (1 - (1 - eta) ** 2)             # 层流：u/vbar = 2(1-(1-y/R)^2)
u_17 = eta ** (1 / 7) / 0.8167           # 1/7 律：eta=y/R 自壁面量起
y_dim = np.maximum(eta * R, 1e-6)
u_log = (2.5 * np.log(y_dim * u_star / nu) + 5.0) * u_star / vbar
ax.plot(u_lam, eta, label="层流：抛物线", color="#1f6feb", lw=2)
ax.plot(u_17, eta, label="湍流 1/7 律", color="#c62828", lw=2)
ax.plot(u_log, eta, label="湍流对数律", color="#2e7d32", lw=1.6, ls="--")
ax.axvline(1.0, color="0.6", lw=0.8, ls=":")
ax.set_xlabel("$u/\\bar v$")
ax.set_ylabel("$y/R$（壁面到中心）")
ax.set_title("同一平均流速下：层流中心 2 倍，湍流只有约 1.2 倍")
ax.legend(fontsize=9)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec13_profiles.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec13_profiles.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：涡粘与分子粘度之比
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.semilogy(y / R, nu_t / nu, color="#1f6feb", lw=2)
ax.set_xlabel("$y/R$")
ax.set_ylabel("$\\nu_t/\\nu$")
ax.set_title("湍流涡粘比分子粘度大 2~3 个数量级：它不是物性，而是流动状态")
ax.grid(True, which="both", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec13_eddy_viscosity.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec13_eddy_viscosity.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
