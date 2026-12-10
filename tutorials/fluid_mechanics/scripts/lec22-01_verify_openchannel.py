# -*- coding: utf-8 -*-
"""第 22 讲验证脚本：曼宁公式、临界水深、比能曲线、水跃、堰流。

规模纪律：闭式公式 + 一维扫描，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec22-01_verify_openchannel.py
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
# EXP1：梯形渠道均匀流（曼宁）
# ----------------------------------------------------------------------
banner("EXP1  trapezoidal channel, uniform flow by Manning")
b, m_s, h, n_m, J = 3.0, 1.5, 1.2, 0.025, 0.001
A = h * (b + m_s * h)
chi = b + 2 * h * np.sqrt(1 + m_s ** 2)
R = A / chi
v = (1 / n_m) * R ** (2 / 3) * J ** 0.5
Q = A * v
Fr = v / np.sqrt(G * h)
print(f"b={b} m, side slope m={m_s}, depth h={h} m, n={n_m}, J={J}")
print(f"  A = h(b+mh) = {A:.4f} m2")
print(f"  wetted perimeter chi = b+2h sqrt(1+m^2) = {chi:.4f} m")
print(f"  hydraulic radius R = {R:.4f} m")
print(f"  v = (1/n) R^(2/3) J^(1/2) = {v:.4f} m/s")
print(f"  Q = A v = {Q:.4f} m3/s")
print(f"  Fr = v/sqrt(gh) = {Fr:.4f} -> {'subcritical (slow)' if Fr < 1 else 'supercritical (fast)'}")
print("expect: a typical canal runs at Fr far below 1 - gravity waves outrun the flow.")

# ----------------------------------------------------------------------
# EXP2：临界水深与比能
# ----------------------------------------------------------------------
banner("EXP2  critical depth and specific energy")
q = Q / b
h_c = (q ** 2 / G) ** (1 / 3)
E_min = 1.5 * h_c
print(f"unit discharge q = Q/b = {q:.4f} m2/s")
print(f"  h_c = (q^2/g)^(1/3) = {h_c:.4f} m")
print(f"  E_min = 1.5 h_c = {E_min:.4f} m")
print(f"  at the given depth h={h} m: E = h + q^2/(2gh^2) = {h + q**2/(2*G*h**2):.4f} m")
print("expect: at a fixed q the specific energy has a minimum at h_c; two depths share")
print("        the same E - this is why a sluice gate can jump from slow to fast flow.")

# ----------------------------------------------------------------------
# EXP3：水跃
# ----------------------------------------------------------------------
banner("EXP3  hydraulic jump: conjugate depths and energy loss")
h1, v1 = 0.30, 6.0
Fr1 = v1 / np.sqrt(G * h1)
h2 = h1 * (np.sqrt(1 + 8 * Fr1 ** 2) - 1) / 2
dE = (h2 - h1) ** 3 / (4 * h1 * h2)
print(f"h1={h1} m, v1={v1} m/s -> Fr1 = {Fr1:.4f}")
print(f"  h2/h1 = (sqrt(1+8Fr1^2)-1)/2 = {h2/h1:.4f} -> h2 = {h2:.4f} m")
print(f"  energy loss dE = (h2-h1)^3/(4 h1 h2) = {dE:.4f} m")
print(f"  relative loss = {dE/(h1 + v1**2/(2*G))*100:.2f}% of upstream specific energy")
print("expect: a jump at Fr1 about 3.5 destroys a large fraction of the kinetic energy -")
print("        that is exactly what stilling basins are for.")

# ----------------------------------------------------------------------
# EXP4：堰流
# ----------------------------------------------------------------------
banner("EXP4  sharp-crested weir")
b_w, H_w, m_w = 2.0, 0.40, 0.42
Q_w = m_w * b_w * np.sqrt(2 * G) * H_w ** 1.5
print(f"b={b_w} m, head H={H_w} m, coefficient m={m_w}")
print(f"  Q = m b sqrt(2g) H^(3/2) = {Q_w:.4f} m3/s")
for Hx in [0.2, 0.4, 0.6]:
    print(f"  H={Hx:.1f} m -> Q = {m_w*b_w*np.sqrt(2*G)*Hx**1.5:.4f} m3/s")
print("expect: Q grows as H^1.5 - doubling the head multiplies the flow by 2.83.")

# ----------------------------------------------------------------------
# EXP5：比能曲线两支
# ----------------------------------------------------------------------
banner("EXP5  specific energy curve: two branches for one energy")
for Ex in [1.5, 2.0, 3.0]:
    # 解 h + q^2/(2gh^2) = E 的两根：f 在 (0,hc) 上递减，在 (hc,inf) 上递增
    f = lambda hh: hh + q ** 2 / (2 * G * hh ** 2) - Ex
    h_sub = float("nan")
    if Ex > E_min:
        lo, hi = 1e-6, h_c
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if f(mid) > 0:
                lo = mid
            else:
                hi = mid
        h_sub = 0.5 * (lo + hi)
    h_sup = float("nan")
    if Ex > E_min:
        lo, hi = h_c, 50.0
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if f(mid) > 0:
                hi = mid
            else:
                lo = mid
        h_sup = 0.5 * (lo + hi)
    Fr_s = q / (h_sup * np.sqrt(G * h_sup))
    print(f"  E={Ex:.2f} m -> h_sub={h_sub:.4f} m, h_sup={h_sup:.4f} m (Fr at h_sup = {Fr_s:.3f})")

# ----------------------------------------------------------------------
# FIG 1：梯形断面
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5.6, 3.4))
from matplotlib.patches import Polygon
pts = [(0, 0), (b, 0), (b + m_s * h, h), (-m_s * h, h)]
ax.add_patch(Polygon(pts, closed=True, facecolor="#8ecae6", edgecolor="0.25", lw=2))
ax.plot([0, b], [0, 0], color="0.25", lw=3)
ax.annotate("$b$", xy=(b / 2 - 0.15, -0.16), fontsize=11)
ax.annotate("$h$", xy=(-m_s * h - 0.42, h / 2), fontsize=11)
ax.annotate("$1:m$", xy=(-m_s * h * 0.45, h * 0.62), fontsize=10)
ax.annotate("水面", xy=(b * 0.55, h + 0.10), fontsize=9, color="0.35")
ax.set_aspect("equal")
ax.set_xlim(-2.4, 5.8)
ax.set_ylim(-0.45, 1.75)
ax.axis("off")
ax.set_title("梯形断面：$A=h(b+mh)$，$\\chi=b+2h\\sqrt{1+m^2}$")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec22_section.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec22_section.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：比能曲线
# ----------------------------------------------------------------------
hh = np.linspace(0.15, 3.2, 500)
E = hh + q ** 2 / (2 * G * hh ** 2)
fig, ax = plt.subplots(figsize=(6.0, 4.0))
ax.plot(E, hh, color="#1f6feb", lw=2)
ax.plot([E_min], [h_c], "o", color="#c62828", ms=7, zorder=5)
ax.annotate("临界点 $Fr=1$\n$h_c$ , $E_{min}$", xy=(E_min, h_c), xytext=(E_min + 0.9, h_c + 0.25),
            fontsize=9, color="#c62828", arrowprops=dict(arrowstyle="-|>", color="#c62828", lw=1.0))
ax.annotate("缓流支 $Fr<1$", xy=(2.6, 2.2), fontsize=9, color="0.25")
ax.annotate("急流支 $Fr>1$", xy=(2.6, 0.35), fontsize=9, color="0.25")
ax.axhline(h_c, color="0.6", ls=":", lw=1.0)
ax.set_xlabel("比能 $E$ [m]")
ax.set_ylabel("水深 $h$ [m]")
ax.set_title("比能曲线：同一个 $E$ 有两个水深，临界点把流态分成两支")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec22_specific_energy.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec22_specific_energy.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：水跃共轭水深与损失
# ----------------------------------------------------------------------
Fr = np.linspace(1.05, 8, 300)
ratio = (np.sqrt(1 + 8 * Fr ** 2) - 1) / 2
fig, ax1 = plt.subplots(figsize=(6.2, 3.9))
ax1.plot(Fr, ratio, color="#1f6feb", lw=2, label="$h_2/h_1$")
ax1.set_xlabel("$Fr_1$")
ax1.set_ylabel("$h_2/h_1$", color="#1f6feb")
ax2 = ax1.twinx()
loss = (ratio - 1) ** 3 / (4 * ratio)
ax2.plot(Fr, loss, color="#c62828", lw=2, ls="--", label="$\\Delta E/h_1$")
ax2.set_ylabel("$\\Delta E/h_1$", color="#c62828")
ax1.set_title("水跃：$Fr_1$ 越大，共轭水深比与能量损失都急剧增大")
ax1.grid(alpha=0.2)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec22_jump.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec22_jump.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
