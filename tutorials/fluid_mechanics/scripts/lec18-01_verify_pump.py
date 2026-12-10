# -*- coding: utf-8 -*-
"""第 18 讲验证脚本：泵工作点、变速调节、汽蚀余量、节流与变速能耗、水击防护。

规模纪律：闭式公式 + 一维扫描，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec18-01_verify_pump.py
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

# 泵：H = H0 - a Q^2 ；管路：H = z + S Q^2
H0, A_COEF = 40.0, 2.5e4
Z_STAT, S_SYS = 15.0, 3.75e4
ETA = 0.75


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


# ----------------------------------------------------------------------
# EXP1：工作点
# ----------------------------------------------------------------------
banner("EXP1  operating point: pump curve meets system curve")
Q_op = np.sqrt((H0 - Z_STAT) / (A_COEF + S_SYS))
H_op = H0 - A_COEF * Q_op ** 2
print(f"pump : H = {H0} - {A_COEF:.0f} Q^2")
print(f"system: H = {Z_STAT} + {S_SYS:.0f} Q^2")
print(f"  Q_op = sqrt((H0 - z)/(a + S)) = {Q_op*1e3:.4f} L/s")
print(f"  H_op = {H_op:.4f} m  (check system: {Z_STAT + S_SYS*Q_op**2:.4f} m)")
print(f"  power = rho g Q H / eta = {RHO*G*Q_op*H_op/ETA/1e3:.4f} kW")
print("expect: the intersection is the only point where both curves are satisfied.")

# ----------------------------------------------------------------------
# EXP2：变速调节（相似定律）
# ----------------------------------------------------------------------
banner("EXP2  speed change: H ~ n^2, Q ~ n")
print("  n/n0     Q [L/s]    H [m]     P [kW]")
for k in [1.0, 0.9, 0.8, 0.7]:
    Q_k = np.sqrt((H0 * k ** 2 - Z_STAT) / (A_COEF + S_SYS))
    H_k = Z_STAT + S_SYS * Q_k ** 2
    P_k = RHO * G * Q_k * H_k / ETA / 1e3
    print(f"  {k:5.2f}   {Q_k*1e3:8.2f}   {H_k:7.3f}   {P_k:7.3f}")
print("expect: flow falls faster than n because the static lift z does not scale.")

# ----------------------------------------------------------------------
# EXP3：汽蚀余量
# ----------------------------------------------------------------------
banner("EXP3  NPSH available vs suction lift")
p_atm, p_v, h_fs = 101.3e3, 2.34e3, 0.8
hs_atm = (p_atm - p_v) / (RHO * G)
npsh_r = 4.0
print(f"(p_atm - p_v)/(rho g) = {hs_atm:.3f} m")
print("  H_s [m]   NPSH_a [m]   margin [m]   status")
for hs in [2.0, 4.0, 5.0, 6.0, 7.0]:
    npsh_a = hs_atm - hs - h_fs
    margin = npsh_a - npsh_r
    status = "OK" if margin >= 0.5 else "CAVITATION RISK"
    print(f"  {hs:7.1f}   {npsh_a:10.3f}   {margin:10.3f}   {status}")
print(f"max allowed suction lift (margin 0.5 m) = {hs_atm - h_fs - npsh_r - 0.5:.3f} m")
print("expect: beyond about 4.8 m of suction lift the pump cavitates.")

# ----------------------------------------------------------------------
# EXP4：节流调节 vs 变速调节（同一流量）
# ----------------------------------------------------------------------
banner("EXP4  throttling vs speed control at the same flow")
Q_t = Q_op * 0.705          # 目标流量，约为原工作点的 70.5%
# 节流：泵仍在原曲线上，靠加大 S 达到该流量
H_pump_t = H0 - A_COEF * Q_t ** 2
P_thr = RHO * G * Q_t * H_pump_t / ETA / 1e3
valve_loss = H_pump_t - (Z_STAT + S_SYS * Q_t ** 2)
# 变速：改变泵曲线，使工作点正好落在原管路曲线上
k_req = np.sqrt((Q_t ** 2 * (A_COEF + S_SYS) + Z_STAT) / H0)
H_vfd = Z_STAT + S_SYS * Q_t ** 2
P_vfd = RHO * G * Q_t * H_vfd / ETA / 1e3
print(f"target flow = {Q_t*1e3:.3f} L/s (70.5% of {Q_op*1e3:.1f})")
print(f"  throttling: pump head {H_pump_t:.3f} m, valve eats {valve_loss:.3f} m, P = {P_thr:.3f} kW")
print(f"  VFD       : speed ratio {k_req:.4f}, head {H_vfd:.3f} m, P = {P_vfd:.3f} kW")
print(f"  saving    = {P_thr - P_vfd:.3f} kW ({(P_thr-P_vfd)/P_thr*100:.1f}% of the throttled power)")
print("expect: throttling burns the surplus head in the valve; the VFD does not need it.")

# ----------------------------------------------------------------------
# EXP5：水击防护所需的关阀时间
# ----------------------------------------------------------------------
banner("EXP5  required closing time to cut the surge")
L, c, v0, rho_w = 1000.0, 1184.0, 2.0, 998.0
dp_full = rho_w * c * v0
t_r = 2 * L / c
print(f"L={L} m, c={c} m/s, v0={v0} m/s -> dp_full = {dp_full/1e6:.3f} MPa, period 2L/c = {t_r:.3f} s")
print("  target dp [MPa]   required t_c [s]")
for tgt in [2.0, 1.5, 1.0, 0.5, 0.3]:
    t_req = dp_full * t_r / (tgt * 1e6)
    marker = "" if t_req > t_r else "  (<= period: already direct surge)"
    print(f"  {tgt:15.1f}   {t_req:15.3f}{marker}")
print("expect: halving the surge needs roughly doubling the closing time.")

# ----------------------------------------------------------------------
# FIG 1：泵曲线与管路曲线
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.6, 4.2))
qq = np.linspace(0, 0.026, 300)
ax.plot(qq * 1e3, H0 - A_COEF * qq ** 2, color="#1f6feb", lw=2, label="泵特性 $H=H_0-aQ^2$")
ax.plot(qq * 1e3, Z_STAT + S_SYS * qq ** 2, color="#c62828", lw=2, label="管路特性 $H=z+SQ^2$")
ax.plot([Q_op * 1e3], [H_op], "o", color="#2e7d32", ms=8, zorder=5)
ax.annotate(f"工作点\n{Q_op*1e3:.0f} L/s, {H_op:.0f} m", xy=(Q_op * 1e3, H_op),
            xytext=(13.5, 9.5), fontsize=9, color="#2e7d32",
            arrowprops=dict(arrowstyle="-|>", color="#2e7d32", lw=1.0))
ax.set_xlabel("$Q$ [L/s]")
ax.set_ylabel("$H$ [m]")
ax.set_title("工作点：泵曲线与管路曲线的唯一交点")
ax.legend(fontsize=9)
ax.set_xlim(0, 26)
ax.set_ylim(0, 45)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec18_operating_point.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec18_operating_point.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：变速后的工作点族
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.6, 4.2))
for k, col in [(1.0, "#1f6feb"), (0.85, "#4a90d9"), (0.7, "#90b8e0")]:
    ax.plot(qq * 1e3, H0 * k ** 2 - A_COEF * qq ** 2, color=col, lw=2, label=f"$n/n_0={k}$")
ax.plot(qq * 1e3, Z_STAT + S_SYS * qq ** 2, color="#c62828", lw=2, ls="--", label="管路特性")
for k in [1.0, 0.85, 0.7]:
    Qk = np.sqrt((H0 * k ** 2 - Z_STAT) / (A_COEF + S_SYS))
    if Qk > 0:
        ax.plot([Qk * 1e3], [Z_STAT + S_SYS * Qk ** 2], "o", color="#2e7d32", ms=6, zorder=5)
ax.set_xlabel("$Q$ [L/s]")
ax.set_ylabel("$H$ [m]")
ax.set_title("降速：泵曲线整体下移，工作点沿管路曲线左移")
ax.legend(fontsize=9)
ax.set_xlim(0, 26)
ax.set_ylim(0, 45)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec18_speed_control.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec18_speed_control.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：节流与变速的能耗对比
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.0, 3.8))
labels = ["节流", "变速"]
vals = [P_thr, P_vfd]
bars = ax.bar(labels, vals, color=["#c62828", "#2e7d32"], width=0.45)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.05, f"{v:.2f} kW", ha="center", fontsize=10)
ax.set_ylabel("轴功率 [kW]")
ax.set_ylim(0, max(vals) * 1.25)
ax.set_title("同一流量：变速比节流省 30% 以上的电")
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec18_throttle_vs_vfd.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec18_throttle_vs_vfd.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
