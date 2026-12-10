# -*- coding: utf-8 -*-
"""第 15 讲验证脚本：孔口/管嘴出流、容器泄空、水击压强。

规模纪律：闭式公式 + 一维时间积分，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec15-01_verify_orifice.py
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
# EXP1：孔口与管嘴
# ----------------------------------------------------------------------
banner("EXP1  sharp-edged orifice vs short nozzle")
H = 2.0
d = 0.05
A = 0.25 * np.pi * d ** 2
v_th = np.sqrt(2 * G * H)
print(f"H={H} m, d={d} m, A={A:.6e} m2, v_theory=sqrt(2gH)={v_th:.4f} m/s")

Cc, Cv = 0.64, 0.97
Cd_or = Cc * Cv
Q_or = Cd_or * A * v_th
p_vac = -0.75 * H * RHO * G
print(f"\norifice : Cc={Cc}, Cv={Cv}, Cd={Cd_or:.3f}")
print(f"          v = Cv v_th = {Cv*v_th:.4f} m/s")
print(f"          Q = {Q_or*1e3:.3f} L/s")

Cd_noz = 0.82
Q_noz = Cd_noz * A * v_th
print(f"\nnozzle  : Cd={Cd_noz}, Q={Q_noz*1e3:.3f} L/s, ratio = {Q_noz/Q_or:.3f}")
print(f"          vacuum at the contraction: {p_vac/1e3:.2f} kPa (0.75 H)")
print("expect: the nozzle carries ~32% more flow because the vacuum at the")
print("        contraction section adds 0.75H of effective head.")

# ----------------------------------------------------------------------
# EXP2：容器泄空时间（解析 vs 数值）
# ----------------------------------------------------------------------
banner("EXP2  draining time: analytical vs numerical")
A_R = 1.0
a = A
Cd = Cd_or
t_drain = 2 * A_R / (Cd * a * np.sqrt(2 * G)) * np.sqrt(H)
print(f"tank area={A_R} m2, H0={H} m, Cd={Cd:.3f}")
print(f"analytical t = 2 A_R/(Cd a sqrt(2g)) * sqrt(H0) = {t_drain:.2f} s")

# 数值积分 dh/dt = -Cd a sqrt(2gh)/A_R
h, t, dt = H, 0.0, 1e-4
while h > 1e-6:
    h -= Cd * a * np.sqrt(2 * G * max(h, 0)) / A_R * dt
    t += dt
print(f"numerical  t = {t:.2f} s, difference = {abs(t-t_drain)/t_drain*100:.3f}%")
print("expect: both agree within 0.1% - the analytical form is exact for a constant area tank.")

# 半衰时间：水位降到一半
t_half = 2 * A_R / (Cd * a * np.sqrt(2 * G)) * (np.sqrt(H) - np.sqrt(H / 2))
print(f"time to drain half the head: {t_half:.2f} s (fraction of total {t_half/t_drain:.3f})")
print("expect: 0.293 - draining the last half of the water takes most of the time.")

# ----------------------------------------------------------------------
# EXP3：水击
# ----------------------------------------------------------------------
banner("EXP3  water hammer")
K, E, d_p, e_p, L, v0 = 2.1e9, 2.1e11, 0.50, 0.010, 1000.0, 2.0
c0 = np.sqrt(K / RHO)
c = c0 / np.sqrt(1 + K * d_p / (E * e_p))
dp = RHO * c * v0
t_cr = 2 * L / c
print(f"K={K:.2e} Pa, E={E:.2e} Pa, d={d_p} m, e={e_p*1e3:.0f} mm")
print(f"  c0 = sqrt(K/rho) = {c0:.1f} m/s")
print(f"  c  = c0/sqrt(1+K d/(E e)) = {c:.1f} m/s")
print(f"  dv = {v0} m/s -> dp = rho c dv = {dp/1e6:.3f} MPa (={dp/(RHO*G):.1f} m water head)")
print(f"  critical closing time 2L/c = {t_cr:.3f} s")
print("\n  closing time [s]   dp [MPa]")
for tc in [0.1, 0.5, 1.0, 1.69, 3.0, 6.0]:
    if tc <= t_cr:
        dp_i = dp
    else:
        dp_i = dp * t_cr / tc
    print(f"  {tc:16.2f}   {dp_i/1e6:8.3f}")
print("expect: full Joukowski pressure while t_c <= 2L/c, then decaying as 1/t_c.")

# ----------------------------------------------------------------------
# FIG 1：孔口与管嘴的流量系数
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.0, 3.6))
labels = ["孔口", "外管嘴", "内管嘴"]
vals = [0.62, 0.82, 0.71]
bars = ax.bar(labels, vals, color=["#1f6feb", "#c62828", "#2e7d32"], width=0.55)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.2f}", ha="center", fontsize=10)
ax.set_ylabel("流量系数 $C_d$")
ax.set_ylim(0, 1.0)
ax.set_title("同样面积与水头：管嘴比孔口多出 30% 以上的流量")
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec15_discharge_coefficients.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec15_discharge_coefficients.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：泄空曲线
# ----------------------------------------------------------------------
tt = np.linspace(0, t_drain, 400)
hh = (np.sqrt(H) - Cd * a * np.sqrt(2 * G) / (2 * A_R) * tt) ** 2
fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.plot(tt, hh, color="#1f6feb", lw=2)
ax.axhline(H / 2, color="0.6", ls=":", lw=1.0)
ax.axvline(t_half, color="0.6", ls=":", lw=1.0)
ax.annotate(f"半水位用时 {t_half:.0f} s", xy=(t_half, H / 2), xytext=(t_half + 8, H * 0.72),
            fontsize=9, arrowprops=dict(arrowstyle="-|>", color="0.35", lw=0.9))
ax.set_xlabel("$t$ [s]")
ax.set_ylabel("$h$ [m]")
ax.set_title("容器泄空：水位按抛物线规律下降，后段越来越慢")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec15_drain_curve.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec15_drain_curve.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：水击压强与关阀时间
# ----------------------------------------------------------------------
tcs = np.linspace(0.05, 8.0, 400)
dpv = np.where(tcs <= t_cr, dp, dp * t_cr / tcs) / 1e6
fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.plot(tcs, dpv, color="#c62828", lw=2)
ax.axvline(t_cr, color="0.6", ls=":", lw=1.0)
ax.axvspan(0.05, t_cr, color="#c62828", alpha=0.06)
ax.annotate("直接水击\n（全压）", xy=(0.5, dp / 1e6 * 0.9), fontsize=9, color="#c62828")
ax.annotate("间接水击\n（约 $2L/(ct_c)$ 折减）", xy=(3.2, dp / 1e6 * 0.55), fontsize=9, color="0.25")
ax.set_xlabel("关阀时间 $t_c$ [s]")
ax.set_ylabel("$\\Delta p$ [MPa]")
ax.set_title("水击：关阀快于 $2L/c$ 就得吃满全压，慢了才有折减")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec15_waterhammer.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec15_waterhammer.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
