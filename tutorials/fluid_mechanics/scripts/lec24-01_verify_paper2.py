# -*- coding: utf-8 -*-
"""第 24 讲（整卷实战二）答案核算脚本。

规模纪律：闭式公式 + 少量迭代，目标 < 3 秒。
用法：uv run --with numpy --with matplotlib python lec24-01_verify_paper2.py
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


def colebrook(Re, rel_rough):
    lam = 0.02
    for _ in range(50):
        lam_new = 1.0 / (-2.0 * np.log10(rel_rough / 3.7 + 2.51 / (Re * np.sqrt(lam)))) ** 2
        if abs(lam_new - lam) < 1e-12:
            break
        lam = lam_new
    return lam_new


# ----------------------------------------------------------------------
# Q5：单管沿程损失与粗糙度影响
# ----------------------------------------------------------------------
banner("Q5  single pipe: darcy loss and roughness")
d_p, L_p, lam_given, Q_p, eps = 0.15, 800.0, 0.028, 0.030, 1.0e-3
nu = 1.0e-6
A_p = np.pi * d_p ** 2 / 4
v_p = Q_p / A_p
Re_p = v_p * d_p / nu
h_given = lam_given * L_p / d_p * v_p ** 2 / (2 * G)
lam_cb = colebrook(Re_p, eps / d_p)
h_cb = lam_cb * L_p / d_p * v_p ** 2 / (2 * G)
print(f"d={d_p}, L={L_p}, Q={Q_p*1e3:.0f} L/s")
print(f"  v = {v_p:.4f} m/s, Re = {Re_p:.4e}")
print(f"  with lam={lam_given}: h_f = {h_given:.4f} m")
print(f"  eps/d = {eps/d_p:.5f} -> Colebrook lam = {lam_cb:.5f}")
print(f"  with Colebrook: h_f = {h_cb:.4f} m, difference = {(h_cb-h_given)/h_given*100:+.2f}%")
print("expect: the old pipe (eps=1 mm, eps/d=0.0067) gives a lambda well above the")
print("        assumed 0.028, so the loss rises by roughly 20%. Using an assumed lambda")
print("        blindly underestimates the loss of a rough pipe.")

# ----------------------------------------------------------------------
# Q6：串联管
# ----------------------------------------------------------------------
banner("Q6  two pipes in series")
d1, L1, d2, L2, lam_s, H_tot = 0.20, 300.0, 0.15, 200.0, 0.025, 15.0
S1 = 8 * lam_s * L1 / (np.pi ** 2 * G * d1 ** 5)
S2 = 8 * lam_s * L2 / (np.pi ** 2 * G * d2 ** 5)
S_tot = S1 + S2
Q_s = np.sqrt(H_tot / S_tot)
print(f"d1={d1} L1={L1}, d2={d2} L2={L2}, lam={lam_s}, H={H_tot} m")
print(f"  S1 = 8 lam L1/(pi^2 g d^5) = {S1:.4f} s2/m5")
print(f"  S2 = {S2:.4f} s2/m5")
print(f"  S_total = {S_tot:.4f}, Q = sqrt(H/S) = {Q_s*1e3:.4f} L/s")
print(f"  v1 = {Q_s/(np.pi*d1**2/4):.4f}, v2 = {Q_s/(np.pi*d2**2/4):.4f} m/s")
print(f"  h1 = {S1*Q_s**2:.4f} m, h2 = {S2*Q_s**2:.4f} m, sum = {S_tot*Q_s**2:.4f} m")
print("expect: the small-bore section carries most of the loss (S ~ d^-5).")

# ----------------------------------------------------------------------
# Q7：船模换算
# ----------------------------------------------------------------------
banner("Q7  ship model: Froude scaling with friction correction")
lam_m = 1 / 40
L_m, v_m, R_m, S_m = 3.0, 1.8, 15.0, 1.2
rho_w, rho_s = 1000.0, 1025.0
nu_w, nu_s = 1.0e-6, 1.19e-6
Re_m = v_m * L_m / nu_w
Cf_m = 0.075 / (np.log10(Re_m) - 2) ** 2
Ct_m = R_m / (0.5 * rho_w * v_m ** 2 * S_m)
Cr = Ct_m - Cf_m
L_s = L_m / lam_m
v_s = v_m / np.sqrt(lam_m)
Re_s = v_s * L_s / nu_s
Cf_s = 0.075 / (np.log10(Re_s) - 2) ** 2
Ct_s = Cf_s + Cr
S_s = S_m / lam_m ** 2
R_s = Ct_s * 0.5 * rho_s * v_s ** 2 * S_s
R_naive = R_m / lam_m ** 3
print(f"model: L={L_m}, v={v_m}, R={R_m} N, S={S_m} m2, Re={Re_m:.3e}")
print(f"  Cf_m = {Cf_m:.5f}, Ct_m = {Ct_m:.5f}, Cr = {Cr:.5f}")
print(f"ship: L={L_s:.1f} m, v={v_s:.3f} m/s, Re={Re_s:.3e}")
print(f"  Cf_s = {Cf_s:.5f}, Ct_s = {Ct_s:.5f}, S_s={S_s:.1f} m2")
print(f"  R_s (Froude) = {R_s/1e3:.2f} kN")
print(f"  R_s (naive lambda^3) = {R_naive/1e3:.2f} kN, ratio = {R_s/R_naive:.3f}")

# ----------------------------------------------------------------------
# Q8：平板边界层与摩擦阻力
# ----------------------------------------------------------------------
banner("Q8  flat plate boundary layer")
L_f, b_f, U_f, nu_a = 2.0, 3.0, 20.0, 1.5e-5
rho_a = 1.2
Re_L = U_f * L_f / nu_a
x_cr = 5e5 * nu_a / U_f
d_end = 0.37 * L_f / Re_L ** 0.2
Cf_mix = 0.074 / Re_L ** 0.2 - 1700 / Re_L
Cf_turb = 0.074 / Re_L ** 0.2
F_one = 0.5 * rho_a * U_f ** 2 * L_f * b_f * Cf_mix
F_both = 2 * F_one
F_turb_both = 2 * 0.5 * rho_a * U_f ** 2 * L_f * b_f * Cf_turb
print(f"L={L_f} m, b={b_f} m, U={U_f} m/s, nu={nu_a}")
print(f"  Re_L = {Re_L:.4e}, x_cr = {x_cr:.4f} m")
print(f"  delta at x=L (turbulent) = {d_end*1e3:.2f} mm")
print(f"  Cf (mixed) = {Cf_mix:.5f}, Cf (fully turbulent) = {Cf_turb:.5f}")
print(f"  drag, one side = {F_one:.4f} N, both sides = {F_both:.4f} N")
print(f"  fully turbulent both sides = {F_turb_both:.4f} N, increase = {(F_turb_both-F_both)/F_both*100:.2f}%")
print("expect: tripping the boundary layer early raises the drag by about a fifth.")

# ----------------------------------------------------------------------
# FIG：卷面知识分布
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.0, 3.4))
labels = ["概念辨析\n(20 分)", "管路计算\n(30 分)", "相似与边界层\n(50 分)"]
vals = [20, 30, 50]
bars = ax.barh(labels, vals, color=["#90caf9", "#1f6feb", "#c62828"], height=0.5)
for b_, v in zip(bars, vals):
    ax.text(v + 1, b_.get_y() + b_.get_height() / 2, f"{v}%", va="center", fontsize=10)
ax.set_xlim(0, 60)
ax.set_xlabel("分值")
ax.set_title("整卷实战二：分值分布（重点是相似换算与边界层）")
ax.grid(axis="x", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec24_paper2_weights.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec24_paper2_weights.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
