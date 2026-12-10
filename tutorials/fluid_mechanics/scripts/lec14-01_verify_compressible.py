# -*- coding: utf-8 -*-
"""第 14 讲验证脚本：声速、等熵关系、喷管壅塞、正激波。

规模纪律：闭式公式与一维扫描，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec14-01_verify_compressible.py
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

GAM = 1.4
R_GAS = 287.0


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


# ----------------------------------------------------------------------
# EXP1：声速与等熵关系表
# ----------------------------------------------------------------------
banner("EXP1  speed of sound and isentropic ratios")
for TC in [20.0, -50.0, 500.0]:
    c = np.sqrt(GAM * R_GAS * (TC + 273.15))
    print(f"  T = {TC:6.1f} C -> c = {c:.2f} m/s")
print("\n  M      T/T0      p/p0      rho/rho0   A/A*")
for M in [0.0, 0.2, 0.5, 0.8, 1.0, 1.5, 2.0, 3.0]:
    if M == 0:
        print(f"  {M:3.1f}    1.0000    1.0000    1.0000     -")
        continue
    T_r = 1 / (1 + 0.5 * (GAM - 1) * M ** 2)
    p_r = T_r ** (GAM / (GAM - 1))
    r_r = T_r ** (1 / (GAM - 1))
    A_r = (1 / M) * ((2 / (GAM + 1)) * (1 + 0.5 * (GAM - 1) * M ** 2)) ** ((GAM + 1) / (2 * (GAM - 1)))
    print(f"  {M:3.1f}   {T_r:7.4f}   {p_r:8.4f}   {r_r:9.4f}   {A_r:7.4f}")
print("expect: at M=1, T/T0=0.8333, p/p0=0.5283, rho/rho0=0.6339, A/A*=1.")
print("        A/A* has its minimum 1 at M=1 - that is why the throat sets the flow rate.")

# ----------------------------------------------------------------------
# EXP2：喷管流量与壅塞
# ----------------------------------------------------------------------
banner("EXP2  nozzle mass flow and choking")
p0, T0, A_star = 1.0e6, 500.0, 1.0e-3
coef = np.sqrt(GAM / R_GAS) * (2 / (GAM + 1)) ** ((GAM + 1) / (2 * (GAM - 1)))
mdot_choked = coef * A_star * p0 / np.sqrt(T0)
p_star = p0 * (2 / (GAM + 1)) ** (GAM / (GAM - 1))
print(f"p0={p0/1e6:.1f} MPa, T0={T0:.0f} K, A*={A_star*1e4:.1f} cm2, air")
print(f"  coefficient sqrt(gamma/R)*(2/(gamma+1))^... = {coef:.5f}")
print(f"  choked mass flow = {mdot_choked:.4f} kg/s")
print(f"  critical pressure p* = {p_star/1e3:.1f} kPa (p*/p0 = {p_star/p0:.4f})")
print("\n  back pressure ratio   mass flow ratio")
for pb in [1.0, 0.8, 0.6, 0.528, 0.4, 0.2]:
    if pb >= 1.0:
        ratio = 0.0                       # 背压等于总压：无流动
    elif pb >= p_star / p0:
        # 未壅塞：出口压力等于背压，用等熵关系求 M
        M_e = np.sqrt(2 / (GAM - 1) * (pb ** (-(GAM - 1) / GAM) - 1))
        A_r = (1 / M_e) * ((2 / (GAM + 1)) * (1 + 0.5 * (GAM - 1) * M_e ** 2)) ** ((GAM + 1) / (2 * (GAM - 1)))
        ratio = 1.0 / A_r
    else:
        ratio = 1.0                       # 壅塞：流量不再随背压下降
    print(f"  {pb:19.3f}   {ratio:13.4f}")
print("expect: flow rises with falling back pressure until p_b/p0 = 0.528, then stays constant (choked).")

# ----------------------------------------------------------------------
# EXP3：正激波关系
# ----------------------------------------------------------------------
banner("EXP3  normal shock relations")
print("  M1     M2       p2/p1     rho2/rho1   T2/T1    p02/p01")
for M1 in [1.2, 1.5, 2.0, 3.0, 5.0]:
    M2 = np.sqrt((1 + 0.5 * (GAM - 1) * M1 ** 2) / (GAM * M1 ** 2 - 0.5 * (GAM - 1)))
    pr = 1 + 2 * GAM / (GAM + 1) * (M1 ** 2 - 1)
    rr = (GAM + 1) * M1 ** 2 / (2 + (GAM - 1) * M1 ** 2)
    tr = pr / rr
    p0r = pr / tr ** (GAM / (GAM - 1))
    print(f"  {M1:3.1f}   {M2:7.4f}   {pr:8.4f}   {rr:10.4f}   {tr:7.4f}   {p0r:8.4f}")
print("expect: M2 < 1 always; rho2/rho1 -> 6 as M1 -> infinity; p02/p01 < 1 (total pressure lost).")

# ----------------------------------------------------------------------
# FIG 1：等熵关系
# ----------------------------------------------------------------------
Mv = np.linspace(0, 3, 400)
T_r = 1 / (1 + 0.5 * (GAM - 1) * Mv ** 2)
p_r = T_r ** (GAM / (GAM - 1))
r_r = T_r ** (1 / (GAM - 1))
fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.plot(Mv, T_r, label="$T/T_0$", lw=2)
ax.plot(Mv, p_r, label="$p/p_0$", lw=2)
ax.plot(Mv, r_r, label="$\\rho/\\rho_0$", lw=2)
ax.axvline(1.0, color="0.6", ls=":", lw=1.0)
ax.set_xlabel("$M$")
ax.set_ylabel("滞止比")
ax.set_title("等熵流动：马赫数越大，静参数相对滞止值越低")
ax.legend(fontsize=9)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec14_isentropic.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec14_isentropic.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：面积比与喷管形状
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.0))
M2v = np.linspace(0.05, 3.0, 500)
A_r = (1 / M2v) * ((2 / (GAM + 1)) * (1 + 0.5 * (GAM - 1) * M2v ** 2)) ** ((GAM + 1) / (2 * (GAM - 1)))
ax.plot(M2v, A_r, color="#1f6feb", lw=2)
ax.axvline(1.0, color="0.6", ls=":", lw=1.0)
ax.set_xlabel("$M$")
ax.set_ylabel("$A/A^*$")
ax.set_ylim(0, 6)
ax.set_title("面积比：同一个 $A/A^*$ 对应两个马赫数，喉部 $A/A^*=1$")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec14_area_ratio.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec14_area_ratio.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：正激波前后参数
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.0))
M1v = np.linspace(1.0, 5.0, 300)
pr = 1 + 2 * GAM / (GAM + 1) * (M1v ** 2 - 1)
rr = (GAM + 1) * M1v ** 2 / (2 + (GAM - 1) * M1v ** 2)
tr = pr / rr
p0r = pr / tr ** (GAM / (GAM - 1))
ax.plot(M1v, pr, label="$p_2/p_1$", lw=2)
ax.plot(M1v, rr, label="$\\rho_2/\\rho_1$", lw=2)
ax.plot(M1v, tr, label="$T_2/T_1$", lw=2)
ax.plot(M1v, p0r, label="$p_{02}/p_{01}$", lw=2, ls="--")
ax.set_xlabel("$M_1$")
ax.set_ylabel("比值")
ax.set_title("正激波：压强与密度突增，总压必降（熵增）")
ax.legend(fontsize=9)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec14_shock.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec14_shock.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
