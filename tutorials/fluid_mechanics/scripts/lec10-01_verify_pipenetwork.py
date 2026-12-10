# -*- coding: utf-8 -*-
"""第 10 讲验证脚本：突扩损失、管路特性曲线、并联分配、虹吸限高。

规模纪律：闭式公式与一维扫描，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec10-01_verify_pipenetwork.py
输出纪律：控制台只打印 ASCII 记号。
"""

import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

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


def swamee_jain(Re, eps_d):
    return 0.25 / np.log10(eps_d / 3.7 + 5.74 / Re ** 0.9) ** 2


# ----------------------------------------------------------------------
# EXP1：突扩损失 —— (v1-v2)^2/2g 与 zeta
# ----------------------------------------------------------------------
banner("EXP1  sudden expansion: Borda-Carnot loss")
d1, d2, Q = 0.10, 0.20, 0.03
A1, A2 = np.pi * d1 ** 2 / 4, np.pi * d2 ** 2 / 4
v1, v2 = Q / A1, Q / A2
hj = (v1 - v2) ** 2 / (2 * G)
z1 = (1 - A1 / A2) ** 2
print(f"d1={d1} m, d2={d2} m, Q={Q} m3/s")
print(f"  v1 = {v1:.3f} m/s, v2 = {v2:.3f} m/s")
print(f"  hj = (v1-v2)^2/(2g) = {hj:.4f} m")
print(f"  zeta (based on v1) = (1-A1/A2)^2 = {z1:.4f} -> hj = {z1*v1**2/(2*G):.4f} m")
print(f"  check: they agree to {abs(hj - z1*v1**2/(2*G)):.2e} m")

print("\n  A1/A2    zeta_expansion")
for r in [0.1, 0.25, 0.5, 0.75, 0.9]:
    print(f"  {r:5.2f}    {(1-r)**2:8.4f}")
print("expect: zeta -> 1 as the area ratio -> 0 (a pipe discharging into a large tank).")

# ----------------------------------------------------------------------
# EXP2：串联管路与特性曲线
# ----------------------------------------------------------------------
banner("EXP2  series pipeline: system curve H = Hst + S Q^2")
L, d, eps = 50.0, 0.10, 0.1e-3
zeta_sum = 0.5 + 2 * 0.3 + 1.0     # 进口 + 两个弯头 + 出口
Qv = np.array([0.010, 0.015, 0.020, 0.025, 0.030])
nu = 1e-6
print(f"L={L} m, d={d} m, eps={eps*1e3} mm, sum zeta = {zeta_sum}")
print("  Q[L/s]   v[m/s]    Re        lambda    hf[m]   hj[m]   htot[m]")
for q in Qv:
    v = q / (np.pi * d ** 2 / 4)
    Re = v * d / nu
    lam = swamee_jain(Re, eps / d)
    hf = lam * (L / d) * v ** 2 / (2 * G)
    hj = zeta_sum * v ** 2 / (2 * G)
    print(f"  {q*1000:6.1f}   {v:6.3f}  {Re:9.0f}   {lam:.5f}   {hf:6.3f}  {hj:6.3f}  {hf+hj:7.3f}")

# 拟合 S：H = S Q^2（无静扬程）
q0, q1 = Qv[0], Qv[-1]
v_a = q0 / (np.pi * d ** 2 / 4)
v_b = q1 / (np.pi * d ** 2 / 4)
lam_a = swamee_jain(v_a * d / nu, eps / d)
lam_b = swamee_jain(v_b * d / nu, eps / d)
H_a = (lam_a * L / d + zeta_sum) * v_a ** 2 / (2 * G)
H_b = (lam_b * L / d + zeta_sum) * v_b ** 2 / (2 * G)
S_fit = H_b / q1 ** 2
print(f"  single-point impedance S = H/Q^2 at Q={q1*1000:.0f} L/s: {S_fit:.1f} s2/m5")
print(f"  check at Q={q0*1000:.0f} L/s: S Q^2 = {S_fit*q0**2:.3f} m vs computed {H_a:.3f} m")
print("expect: a few percent difference - S itself drifts slowly with Re (lambda changes).")

# ----------------------------------------------------------------------
# EXP3：并联分配 —— 损失相同，流量按 1/sqrt(S) 分
# ----------------------------------------------------------------------
banner("EXP3  parallel branches: same head loss, Q ~ 1/sqrt(S)")
Q_tot = 0.06
for L1, L2 in [(100, 400), (100, 100), (400, 100)]:
    # 同径同粗糙度时 S ~ L（lambda 近似相同）
    ratio = np.sqrt(L2 / L1)
    Q1 = Q_tot * ratio / (1 + ratio)
    Q2 = Q_tot - Q1
    print(f"  L1={L1} m, L2={L2} m -> Q1={Q1*1000:5.1f} L/s, Q2={Q2*1000:5.1f} L/s, Q1/Q2={ratio:.3f}")
print("expect: the shorter branch takes more flow; the ratio goes as sqrt(L2/L1), NOT L2/L1.")
print("        doubling the length of one branch does not halve its flow, it cuts it to 1/sqrt(2).")

# ----------------------------------------------------------------------
# EXP4：虹吸最高点允许高度
# ----------------------------------------------------------------------
banner("EXP4  siphon: allowable crest height")
d_s, Q_s, L_s, zeta_s = 0.05, 0.003, 6.0, 0.8
A_s = np.pi * d_s ** 2 / 4
v_s = Q_s / A_s
lam_s = 0.025
hv = v_s ** 2 / (2 * G)
h_loss = (lam_s * L_s / d_s + zeta_s) * hv
p_atm_head = 10.33
p_v_head = 0.24       # 20C 水的汽化压头
print(f"d={d_s} m, Q={Q_s} m3/s -> v={v_s:.3f} m/s, v^2/2g={hv:.4f} m")
print(f"losses up to the crest = (lambda L/d + sum zeta) v^2/2g = {h_loss:.3f} m")
print(f"atmospheric head = {p_atm_head} m, vapour head = {p_v_head} m")
h_max = p_atm_head - p_v_head - hv - h_loss
print(f"crest height limit (no cavitation) = {h_max:.2f} m above the upstream surface")
print("expect: about 9.5 m by pure theory; practice limits it to 7-8 m because dissolved air")
print("        comes out of solution well before the vapour pressure is reached.")

for hs in [4.0, 6.0, 7.0, 8.0]:
    p_crest = -(hs + hv + h_loss)
    print(f"  crest at {hs:.1f} m -> gauge head at crest = {p_crest:.2f} m, i.e. vacuum {abs(p_crest):.2f} m")

# ----------------------------------------------------------------------
# FIG 1：突扩与回流区
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.add_patch(Rectangle((0, 0.35), 1.2, 0.3, fill=False, lw=1.8))
ax.add_patch(Rectangle((1.2, 0.15), 2.0, 0.7, fill=False, lw=1.8))
xs = np.linspace(1.2, 2.6, 100)
ax.plot(xs, 0.65 + 0.35 * np.exp(-(xs - 1.2) * 3) * np.cos((xs - 1.2) * 2), color="#c62828", lw=1.0, ls="--")
ax.plot(xs, 0.35 - 0.20 * np.exp(-(xs - 1.2) * 3) * np.cos((xs - 1.2) * 2), color="#c62828", lw=1.0, ls="--")
ax.text(1.55, 0.80, "回流区（涡）", fontsize=9, color="#c62828")
ax.plot([0.6, 0.6], [0.35, 0.65], color="#1f6feb", lw=2.5)
ax.plot([2.8, 2.8], [0.15, 0.85], color="#1f6feb", lw=2.5)
ax.text(0.45, 0.72, "$A_1$\n$v_1$", fontsize=9, color="#1f6feb")
ax.text(2.85, 0.72, "$A_2$\n$v_2$", fontsize=9, color="#1f6feb")
for yy in [0.42, 0.5, 0.58]:
    ax.annotate("", xy=(0.95, yy), xytext=(0.2, yy),
                arrowprops=dict(arrowstyle="-|>", color="0.6", lw=1.0))
ax.set_xlim(0, 3.4)
ax.set_ylim(0.05, 0.95)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("突然扩大：水流脱壁形成回流，损失来自这股涡流的耗散")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec10_expansion.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec10_expansion.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：管路特性曲线
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 4.0))
qq = np.linspace(0, 0.035, 200)
ax.plot(qq * 1000, S_fit * qq ** 2, color="#1f6feb", lw=2, label="无静扬程 $H=SQ^2$")
ax.plot(qq * 1000, 10 + S_fit * qq ** 2, color="#c62828", lw=2, label="有静扬程 $H=10+SQ^2$")
ax.set_xlabel("流量 $Q$ [L/s]")
ax.set_ylabel("所需扬程 $H$ [m]")
ax.set_title("管路特性曲线：静扬程抬高起点，阻抗决定陡度")
ax.legend(fontsize=9)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec10_system_curve.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec10_system_curve.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：虹吸
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.add_patch(Rectangle((0.1, 0.0), 1.2, 0.9, fill=False, lw=1.6))
ax.plot([0.1, 1.3], [0.8, 0.8], color="#1f6feb", lw=1.2)
ax.add_patch(Rectangle((3.2, -0.6), 1.2, 0.5, fill=False, lw=1.6))
ax.plot([3.2, 4.4], [-0.35, -0.35], color="#1f6feb", lw=1.2)
xs = [0.9, 0.9, 2.0, 2.0, 3.6]
ys = [0.5, 1.65, 1.65, -0.45, -0.45]
ax.plot(xs, ys, color="k", lw=3, solid_capstyle="round")
ax.plot([2.0], [1.65], "o", color="#c62828", ms=6)
ax.text(2.05, 1.72, "最高点：压强最低", fontsize=9, color="#c62828")
ax.annotate("", xy=(1.75, 1.65), xytext=(1.75, 0.8),
            arrowprops=dict(arrowstyle="<->", color="0.4", lw=1.0))
ax.text(1.45, 1.2, "$h_s$", fontsize=10, color="0.3")
ax.text(0.2, 0.95, "上游水池", fontsize=9)
ax.text(3.3, -0.75, "下游水池", fontsize=9)
ax.set_xlim(-0.1, 4.8)
ax.set_ylim(-0.9, 2.0)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("虹吸：靠大气压把水\"压\"过最高点，高度受真空限制")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec10_siphon.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec10_siphon.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
