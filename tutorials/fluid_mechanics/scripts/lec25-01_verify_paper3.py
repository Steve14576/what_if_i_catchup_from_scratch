# -*- coding: utf-8 -*-
"""第 25 讲（整卷实战三）答案核算脚本。

规模纪律：闭式公式，目标 < 3 秒。
用法：uv run --with numpy --with matplotlib python lec25-01_verify_paper3.py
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
GAM, RGAS = 1.4, 287.0


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


def area_ratio(M):
    return (1.0 / M) * ((2.0 / (GAM + 1)) * (1 + 0.5 * (GAM - 1) * M ** 2)) ** ((GAM + 1) / (2 * (GAM - 1)))


def p_ratio(M):
    return (1 + 0.5 * (GAM - 1) * M ** 2) ** (-GAM / (GAM - 1))


# ----------------------------------------------------------------------
# Q5：喷管设计 + 工况
# ----------------------------------------------------------------------
banner("Q5  nozzle sizing and operating regime")
mdot, p0, T0, Me = 1.2, 600e3, 350.0, 1.8
coef = np.sqrt(GAM / RGAS) * (2 / (GAM + 1)) ** ((GAM + 1) / (2 * (GAM - 1)))
A_star = mdot * np.sqrt(T0) / (coef * p0)
Ar = area_ratio(Me)
A_e = A_star * Ar
Te = T0 / (1 + 0.5 * (GAM - 1) * Me ** 2)
pe = p0 * p_ratio(Me)
ve = Me * np.sqrt(GAM * RGAS * Te)
print(f"mdot={mdot}, p0={p0/1e3:.0f} kPa, T0={T0:.0f} K, Me={Me}")
print(f"  coefficient = {coef:.5f}")
print(f"  A* = {A_star*1e4:.4f} cm2, A/A* = {Ar:.4f}, Ae = {A_e*1e4:.4f} cm2")
print(f"  Te = {Te:.2f} K, pe = {pe/1e3:.2f} kPa, ve = {ve:.2f} m/s")
print(f"  p*/p0 = {p_ratio(1.0):.4f}, pe/p0 = {p_ratio(Me):.4f}")
for pb in [400.0, 200.0, 100.0, 80.0]:
    r = pb / p0 * 1e3
    if r >= p_ratio(1.0):
        reg = "subsonic (not choked)"
    elif r > p_ratio(Me):
        reg = "choked, over-expanded outside"
    elif abs(r - p_ratio(Me)) < 5e-3:
        reg = "design point"
    else:
        reg = "choked, under-expanded outside"
    print(f"  pb={pb:.0f} kPa (pb/p0={r:.4f}) -> {reg}")

# ----------------------------------------------------------------------
# Q6：梯形明渠
# ----------------------------------------------------------------------
banner("Q6  trapezoidal open channel")
b_c, m_s, h_c_, n_m, J = 2.0, 1.0, 0.8, 0.022, 0.0009
A_c = h_c_ * (b_c + m_s * h_c_)
chi = b_c + 2 * h_c_ * np.sqrt(1 + m_s ** 2)
R_c = A_c / chi
v_c = (1 / n_m) * R_c ** (2 / 3) * J ** 0.5
Q_c = A_c * v_c
Fr = v_c / np.sqrt(G * h_c_)
q_c = Q_c / b_c
h_cr = (q_c ** 2 / G) ** (1 / 3)
E_c = h_c_ + v_c ** 2 / (2 * G)
print(f"b={b_c}, m={m_s}, h={h_c_}, n={n_m}, J={J}")
print(f"  A = {A_c:.4f} m2, chi = {chi:.4f} m, R = {R_c:.4f} m")
print(f"  v = {v_c:.4f} m/s, Q = {Q_c:.4f} m3/s")
print(f"  Fr = {Fr:.4f} -> {'subcritical' if Fr < 1 else 'supercritical'}")
print(f"  q = {q_c:.4f} m2/s, h_c = {h_cr:.4f} m, E = {E_c:.4f} m")

# ----------------------------------------------------------------------
# Q7：泵 + 管 + 喷嘴 + 射流反力
# ----------------------------------------------------------------------
banner("Q7  pump, pipe, nozzle and the jet force")
Q7, d_p, L_p, lam, d_n, z_l, eta = 0.008, 0.08, 60.0, 0.024, 0.04, 10.0, 0.70
A_p = np.pi * d_p ** 2 / 4
A_n = np.pi * d_n ** 2 / 4
v_p = Q7 / A_p
v_n = Q7 / A_n
h_f = lam * L_p / d_p * v_p ** 2 / (2 * G)
h_j = 0.5 * v_p ** 2 / (2 * G)
H_p = z_l + v_n ** 2 / (2 * G) + h_f + h_j
P_sh = RHO * G * Q7 * H_p / eta
F_plate = RHO * Q7 * v_n
F_bucket = 2 * RHO * Q7 * v_n
print(f"Q={Q7*1e3:.0f} L/s, pipe d={d_p} L={L_p} lam={lam}, nozzle d={d_n}, lift={z_l} m")
print(f"  v_pipe = {v_p:.4f} m/s, v_nozzle = {v_n:.4f} m/s")
print(f"  h_f = {h_f:.4f} m, h_j = {h_j:.4f} m")
print(f"  H_p = z + v_n^2/2g + h_w = {H_p:.4f} m")
print(f"  shaft power = {P_sh/1e3:.4f} kW")
print(f"  jet force on a flat plate = {F_plate:.2f} N")
print(f"  jet force on a 180 deg bucket = {F_bucket:.2f} N")

# ----------------------------------------------------------------------
# Q8：水击
# ----------------------------------------------------------------------
banner("Q8  water hammer in a steel pipe")
L8, d8, e8, E8, K8, v08, p_work = 600.0, 0.30, 0.008, 2.1e11, 2.1e9, 1.5, 0.4e6
c0 = np.sqrt(K8 / RHO)
ratio = K8 * d8 / (E8 * e8)
c = c0 / np.sqrt(1 + ratio)
dp_full = RHO * c * v08
t_r = 2 * L8 / c
dp_ind = dp_full * t_r / 2.0
print(f"L={L8} m, d={d8} m, e={e8*1e3:.0f} mm")
print(f"  c0 = {c0:.1f} m/s, K d/(E e) = {ratio:.4f}, c = {c:.1f} m/s")
print(f"  dp_full = {dp_full/1e6:.4f} MPa, period 2L/c = {t_r:.4f} s")
print(f"  closing in 2 s -> dp = {dp_ind/1e6:.4f} MPa")
print(f"  peak pressure = working {p_work/1e6:.2f} + dp = {(p_work+dp_ind)/1e6:.4f} MPa")

# ----------------------------------------------------------------------
# FIG：本卷涉及的讲次与分值
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.6, 4.0))
lect = ["05 伯努利", "06 能量方程", "07 动量", "09 管流", "10 局部损失", "14 可压缩", "15 水击", "22 明渠"]
score = [6, 8, 6, 5, 3, 20, 20, 20]
y = np.arange(len(lect))
ax.barh(y, score, color="#1f6feb", height=0.55)
ax.set_yticks(y)
ax.set_yticklabels(lect, fontsize=9)
ax.set_xlabel("本卷中涉及的分值")
ax.set_title("整卷实战三：计算题的落点（概念题 20 分另计，共 100 分）")
ax.grid(axis="x", alpha=0.25)
for yy, s in zip(y, score):
    ax.text(s + 0.4, yy, str(s), va="center", fontsize=9)
ax.set_xlim(0, 24)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec25_paper3_coverage.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec25_paper3_coverage.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
