# -*- coding: utf-8 -*-
"""第 21 讲验证脚本：喷管设计、工况判断、激波位置、Fanno 管流。

规模纪律：一维扫描 + 二分求根，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec21-01_verify_nozzle.py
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

GAM, RGAS = 1.4, 287.0


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


def area_ratio(M):
    return (1.0 / M) * ((2.0 / (GAM + 1)) * (1 + 0.5 * (GAM - 1) * M ** 2)) ** ((GAM + 1) / (2 * (GAM - 1)))


def solve_M(Ar, branch):
    lo, hi = (1e-3, 1.0) if branch == "sub" else (1.0, 30.0)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if area_ratio(mid) > Ar:
            if branch == "sub":
                lo = mid
            else:
                hi = mid
        else:
            if branch == "sub":
                hi = mid
            else:
                lo = mid
    return 0.5 * (lo + hi)


def p_ratio(M):
    return (1 + 0.5 * (GAM - 1) * M ** 2) ** (-GAM / (GAM - 1))


def shock_M2(M1):
    return np.sqrt((1 + 0.5 * (GAM - 1) * M1 ** 2) / (GAM * M1 ** 2 - 0.5 * (GAM - 1)))


def shock_pr(M1):
    return 1 + 2 * GAM / (GAM + 1) * (M1 ** 2 - 1)


# ----------------------------------------------------------------------
# EXP1：喷管设计
# ----------------------------------------------------------------------
banner("EXP1  nozzle design: given mdot, p0, T0 and Me")
mdot, p0, T0, Me = 2.0, 1.0e6, 500.0, 2.0
coef = np.sqrt(GAM / RGAS) * (2 / (GAM + 1)) ** ((GAM + 1) / (2 * (GAM - 1)))
A_star = mdot * np.sqrt(T0) / (coef * p0)
Ar_e = area_ratio(Me)
A_e = A_star * Ar_e
Te = T0 / (1 + 0.5 * (GAM - 1) * Me ** 2)
pe = p0 * p_ratio(Me)
ve = Me * np.sqrt(GAM * RGAS * Te)
print(f"mdot={mdot} kg/s, p0={p0/1e6:.1f} MPa, T0={T0:.0f} K, Me={Me}")
print(f"  coefficient = {coef:.5f}")
print(f"  A* = mdot sqrt(T0)/(coef p0) = {A_star*1e4:.4f} cm2")
print(f"  A/A* at Me={Me} = {Ar_e:.4f} -> Ae = {A_e*1e4:.4f} cm2")
print(f"  Te = {Te:.2f} K, pe = {pe/1e3:.2f} kPa, ve = {ve:.2f} m/s")
print("expect: A* sets the mass flow; Ae/A* sets the exit Mach number. These two")
print("        numbers are the whole design.")

# ----------------------------------------------------------------------
# EXP2：工况判断（按背压）
# ----------------------------------------------------------------------
banner("EXP2  operating regime for a fixed nozzle (Ae/A* from EXP1)")
print("  pb/p0     regime")
for r in [1.0, 0.8, 0.6, 0.5283, 0.4, 0.25, 0.1278, 0.08]:
    if r >= 1.0:
        reg = "no flow"
    elif r >= 0.5283:
        reg = "subsonic, throat not choked"
    elif r > p_ratio(Me):
        reg = "choked; exit supersonic, over-expanded (oblique shocks outside)"
    elif abs(r - p_ratio(Me)) < 1e-3:
        reg = "DESIGN: fully isentropic, Me=2"
    else:
        reg = "choked; under-expanded (expansion fans outside)"
    print(f"  {r:7.4f}   {reg}")
print("expect: p*/p0 = 0.5283 and pe/p0 = 0.1278 are the two boundaries.")

# ----------------------------------------------------------------------
# EXP3：激波位置由背压决定
# ----------------------------------------------------------------------
banner("EXP3  exit pressure if a normal shock stands at a given station")
# 喷管：A/A* = 1 + k (x - x_t)^2，取 x_t=0.5, Ae/A*=1.6875 -> k
k_n = (Ar_e - 1.0) / 0.25


def Ar_x(x):
    return 1.0 + k_n * (x - 0.5) ** 2


Me_sub = solve_M(Ar_e, "sub")
print(f"  exit subsonic branch: M = {Me_sub:.4f}, p/p0 = {p_ratio(Me_sub):.5f}")
print("   x_s      M1       M2      p2/p0     p_e/p0")
for x_s in [0.50, 0.52, 0.55, 0.60, 0.70, 0.85, 1.00]:
    M1 = solve_M(Ar_x(x_s), "sup")
    M2 = shock_M2(M1)
    p1 = p_ratio(M1)
    p2 = p1 * shock_pr(M1)
    p02 = p2 / p_ratio(M2)          # 激波后的滞止压强（小于 p0）
    p_e = p02 * p_ratio(Me_sub)     # 之后按亚音速支等熵扩压到出口
    print(f"  {x_s:5.2f}   {M1:6.3f}   {M2:6.3f}   {p2:8.5f}   {p_e:8.5f}")
print("expect: for this Me=2 nozzle every shock station gives p_e/p0 above p*/p0 = 0.5283.")
print(f"  design p_e/p0 = {p_ratio(Me):.5f}, shock at exit gives p_e/p0 = {p_ratio(Me)*shock_pr(Me):.5f}")
print("  criterion: an internal normal shock can stand only if that exit value is")
print("  below p*/p0 = 0.5283. For Me=2 it is not, so no internal shock; for Me=3")
print(f"  it would be {p_ratio(3.0)*shock_pr(3.0):.4f} < 0.5283, so there it can.")

# ----------------------------------------------------------------------
# EXP4：正激波反解
# ----------------------------------------------------------------------
banner("EXP4  back-solve the shock Mach number from a pressure ratio")
print("  p2/p1     M1       M2")
for pr in [2.0, 4.5, 10.33, 29.0]:
    M1 = np.sqrt((pr * (GAM + 1) + (GAM - 1)) / (2 * GAM))
    print(f"  {pr:7.2f}   {M1:6.3f}   {shock_M2(M1):6.3f}")
print("expect: M1=2.0 gives p2/p1=4.5; this inverse form is what field data needs.")

# ----------------------------------------------------------------------
# EXP5：Fanno 摩擦管流
# ----------------------------------------------------------------------
banner("EXP5  Fanno flow: friction drives M toward 1")
def fanno_4fLD(M):
    return ((1 - M ** 2) / (GAM * M ** 2)
            + (GAM + 1) / (2 * GAM) * np.log((GAM + 1) * M ** 2 / (2 + (GAM - 1) * M ** 2)))

print("  M      4fL*/D     p/p*     T/T*")
for M in [0.1, 0.3, 0.5, 0.7, 0.9, 1.0]:
    ps = (1 / M) * np.sqrt((GAM + 1) / (2 + (GAM - 1) * M ** 2))
    ts = (GAM + 1) / (2 + (GAM - 1) * M ** 2)
    print(f"  {M:4.1f}  {fanno_4fLD(M):9.4f}  {ps:7.4f}  {ts:7.4f}")
print("expect: 4fL*/D falls to zero at M=1; friction always pushes M toward 1.")

# 给定 4fL/D 反求 M2
L_D, f_fr, M1 = 40.0, 0.005, 0.3
target = fanno_4fLD(M1) - 4 * f_fr * L_D
lo, hi = 0.3, 0.9999
for _ in range(200):
    mid = 0.5 * (lo + hi)
    if fanno_4fLD(mid) > target:
        lo = mid
    else:
        hi = mid
print(f"  given M1={M1}, 4fL/D={4*f_fr*L_D:.2f} -> M2 = {0.5*(lo+hi):.4f}")
print("expect: if 4fL/D exceeds 4fL*/D at M1, the duct chokes and M2 = 1.")

# ----------------------------------------------------------------------
# FIG 1：喷管压强分布（四种背压）
# ----------------------------------------------------------------------
xs = np.linspace(0.02, 1.0, 500)
fig, ax = plt.subplots(figsize=(6.8, 4.2))
M_ideal = np.array([solve_M(Ar_x(x), "sub") if x <= 0.5 else solve_M(Ar_x(x), "sup") for x in xs])
M_suminf = M_ideal[0]
p_plot = p_ratio(M_ideal) / p_ratio(M_suminf)
ax.plot(xs, p_plot, color="#1f6feb", lw=2, label="设计工况（全等熵，$M_e=2$）")
ax.axvline(0.5, color="0.6", ls=":", lw=1.0)
ax.annotate("喉部 $M=1$", xy=(0.5, p_ratio(1.0) / p_ratio(M_suminf)),
            xytext=(0.52, 0.62), fontsize=9,
            arrowprops=dict(arrowstyle="-|>", color="0.35", lw=0.9))
ax.annotate("背压 ${<}0.528p_0$：喉部壅塞，出口超声速", xy=(0.62, 0.75), fontsize=9, color="0.25")
ax.annotate("背压降低：外部的斜激波/膨胀波系", xy=(0.62, 0.38), fontsize=9, color="0.25")
ax.set_xlabel("$x/L$")
ax.set_ylabel("$p/p_0$（自入口归一）")
ax.set_title("缩放喷管的设计压强分布：入口收缩、喉部最低、扩张段继续下降")
ax.legend(fontsize=9, loc="upper right")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec21_nozzle_pressure.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec21_nozzle_pressure.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：面积比曲线与设计点
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 3.9))
Mv = np.linspace(0.05, 3.0, 500)
ax.plot(Mv, area_ratio(Mv), color="#1f6feb", lw=2)
ax.plot([2.0], [Ar_e], "o", color="#c62828", ms=8, zorder=5)
ax.annotate(f"设计点 $M_e=2$, $A_e/A^*={Ar_e:.3f}$", xy=(2.0, Ar_e), xytext=(0.5, 3.2),
            fontsize=9, color="#c62828", arrowprops=dict(arrowstyle="-|>", color="#c62828", lw=1.0))
ax.axvline(1.0, color="0.6", ls=":", lw=1.0)
ax.set_xlabel("$M$")
ax.set_ylabel("$A/A^*$")
ax.set_ylim(0, 6)
ax.set_title("面积比曲线：同一个 $A/A^*$ 有两支，喉部 $A/A^*=1$")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec21_area_ratio.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec21_area_ratio.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：Fanno 曲线
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 3.8))
Mf = np.linspace(0.05, 1.0, 400)
ax.plot(Mf, fanno_4fLD(Mf), color="#c62828", lw=2)
ax.set_xlabel("$M$")
ax.set_ylabel("$4fL^*/D$")
ax.set_title("Fanno 管流：摩擦使 M 趋向 1，可用管长在 M=1 处归零")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec21_fanno.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec21_fanno.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
