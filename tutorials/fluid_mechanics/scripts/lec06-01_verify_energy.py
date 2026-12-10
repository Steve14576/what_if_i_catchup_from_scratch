# -*- coding: utf-8 -*-
"""第 06 讲验证脚本：总流能量方程、动能修正系数、水头线、泵功率。

规模纪律：一维数值积分与闭式公式，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec06-01_verify_energy.py
输出纪律：控制台只打印 ASCII 记号。
"""

import os
import time

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False
matplotlib.rcParams["svg.fonttype"] = "path"

T0 = time.perf_counter()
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
# EXP1：动能修正系数的数值积分
# ----------------------------------------------------------------------
banner("EXP1  kinetic energy correction factor alpha")
eta = np.linspace(0, 1, 200000)[1:]     # eta = r/R
dA = (2 * np.pi * eta) * (1.0 / len(eta))

# 层流：u/vbar = 2(1 - eta^2)
f_lam = 2 * (1 - eta ** 2)
alpha_lam = np.sum(f_lam ** 3 * dA) / np.pi

# 1/7 次方律：u/umax = (1-eta)^(1/7)，vbar/umax = 2n^2/((n+1)(2n+1))
n = 7.0
f_turb = (1 - eta) ** (1 / n)
vbar_ratio = 2 * n ** 2 / ((n + 1) * (2 * n + 1))
alpha_turb = np.sum((f_turb / vbar_ratio) ** 3 * dA) / np.pi

# 均匀流
alpha_uni = 1.0

print(f"laminar  u/vbar = 2(1-eta^2): alpha = {alpha_lam:.4f} (analytic 2.0000)")
print(f"1/7 law  u/umax = (1-eta)^(1/7): vbar/umax = {vbar_ratio:.4f}, alpha = {alpha_turb:.4f}")
print(f"uniform  profile: alpha = {alpha_uni:.4f}")
print("expect: laminar 2.0, turbulent about 1.06, uniform 1.0")
print("        using the mean velocity in v^2/2g UNDERESTIMATES the true kinetic energy flux.")

# ----------------------------------------------------------------------
# EXP2：泵送系统的能量方程与水头线
# ----------------------------------------------------------------------
banner("EXP2  pump system: energy balance and head lines")
Q, d, H_lift, h_loss = 0.02, 0.10, 20.0, 6.5
A_pipe = np.pi * d ** 2 / 4
v = Q / A_pipe
hv = v ** 2 / (2 * G)
H_p = H_lift + h_loss           # 两水面均为大气压且速度为零
P_e = RHO * G * Q * H_p
eta_p = 0.72
P_shaft = P_e / eta_p
print(f"Q = {Q} m3/s, d = {d} m -> v = {v:.3f} m/s, v^2/2g = {hv:.4f} m")
print(f"lift = {H_lift} m, total loss = {h_loss} m -> pump head H_p = {H_p} m")
print(f"effective power = rho g Q H = {P_e:.0f} W = {P_e/1e3:.2f} kW")
print(f"shaft power at eta = {eta_p}: {P_shaft/1e3:.2f} kW")
print(f"balance check: H_p - h_loss - lift = {H_p - h_loss - H_lift:.3e} m (expect 0)")

# 沿程水头线：泵后 26.5 m，到上池 20 m，线性下降（损失沿程均布）
s = np.linspace(0, 1, 200)
EGL = np.concatenate([[0.0, H_p], H_p - h_loss * s])
HGL = np.concatenate([[0.0, H_p], H_p - h_loss * s]) - hv
print(f"EGL start {EGL[0]:.2f} m, after pump {EGL[1]:.2f} m, end {EGL[-1]:.2f} m")
print(f"pump adds {H_p:.1f} m; friction removes {h_loss:.1f} m; net gain = {H_p-h_loss:.1f} m = lift")

# ----------------------------------------------------------------------
# EXP3：水轮机出力和水头
# ----------------------------------------------------------------------
banner("EXP3  turbine output")
z_up, z_down, Q_t, h_loss_t, eta_t = 80.0, 5.0, 2.0, 4.0, 0.90
H_t = z_up - z_down - h_loss_t
P_t = RHO * G * Q_t * H_t * eta_t
print(f"gross head = {z_up - z_down:.1f} m, loss = {h_loss_t} m -> net head = {H_t} m")
print(f"P = rho g Q H eta = {P_t/1e6:.3f} MW")
print("expect: 1.25 MW class - a small hydro unit")

# ----------------------------------------------------------------------
# EXP4：沿程损失与局部损失谁占主导（L/d 的作用）
# ----------------------------------------------------------------------
banner("EXP4  friction vs minor loss share vs L/d")
lam, zeta = 0.03, 3.0
print("  L/d     h_f/h_j      minor share")
for Ld in [10, 30, 100, 300, 1000, 3000]:
    hf = lam * Ld
    hj = zeta
    print(f"  {Ld:5.0f}   {hf/hj:9.2f}   {hj/(hf+hj)*100:8.1f} %")
print("expect: short pipes are dominated by minor losses; long pipes by friction.")
print("        this is why textbook 'long pipe' formulas drop the minor term.")

# ----------------------------------------------------------------------
# FIG 1：泵送系统与水头线
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.0, 4.4))
# 下池
ax.add_patch(Rectangle((-0.6, -0.5), 1.6, 0.9, fill=False, lw=1.6))
ax.plot([-0.6, 1.0], [0.4, 0.4], color="#1f6feb", lw=1.2)
# 上池
ax.add_patch(Rectangle((5.0, 19.6), 1.6, 1.0, fill=False, lw=1.6))
ax.plot([5.0, 6.6], [20.4, 20.4], color="#1f6feb", lw=1.2)
# 管路：泵 -> 上池
pipe_x = [0.4, 1.2, 1.2, 5.0]
pipe_y = [0.25, 0.25, 19.9, 19.9]
ax.plot(pipe_x, pipe_y, color="0.55", lw=3.0, zorder=1)
ax.plot([1.2, 1.2], [0.25, 1.4], color="0.55", lw=3.0, zorder=1)
# 泵
ax.add_patch(Rectangle((0.95, 1.4), 0.5, 0.8, facecolor="white", edgecolor="k", lw=1.8, zorder=3))
ax.text(1.42, 1.62, "泵 $H_p$", fontsize=9)
# 水头线
xx = [0.0, 1.2, 1.2, 5.8]
egl = [0.0, 0.0, H_p, 20.0]
hgl = [0.0, 0.0, H_p - hv, 20.0 - hv]
ax.plot(xx, egl, color="#c62828", lw=2, ls="--", label="总水头线 EGL", zorder=4)
ax.plot(xx, hgl, color="#2e7d32", lw=2, zorder=4, label="测压管水头线 HGL")
ax.annotate("", xy=(2.6, 23.4), xytext=(2.6, 19.9),
            arrowprops=dict(arrowstyle="<->", color="0.4", lw=1.0))
ax.text(2.7, 21.4, "$v^2/2g$", fontsize=9, color="0.3")
ax.text(-0.55, 0.58, "下池", fontsize=9)
ax.text(5.15, 18.75, "上池", fontsize=9)
ax.text(3.15, 15.2, "EGL 从 26.5 m 降到 20.0 m，降幅正好是损失 6.5 m",
        fontsize=9, color="#c62828")
ax.set_xlim(-0.8, 7.2)
ax.set_ylim(-1.0, 25.0)
ax.set_xlabel("沿程位置（示意）")
ax.set_ylabel("水头 [m]")
ax.set_title("泵把总水头抬高 $H_p$，沿程损失又把它消耗掉")
ax.legend(fontsize=9, loc="lower right")
ax.grid(alpha=0.2)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec06_egl_hgl.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec06_egl_hgl.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：三种速度剖面的 u/vbar
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.0, 4.0))
eta2 = np.linspace(-1, 1, 400)
ax.plot(2 * (1 - eta2 ** 2), eta2, label="层流抛物线：$\\alpha=2.00$", color="#c62828", lw=2)
ax.plot((1 - np.abs(eta2)) ** (1 / 7) / vbar_ratio, eta2, label="湍流 1/7 律：$\\alpha=1.06$", color="#1f6feb", lw=2)
ax.plot(np.ones_like(eta2), eta2, label="均匀流：$\\alpha=1$", color="0.4", lw=1.6, ls="--")
ax.axvline(1.0, color="0.7", lw=0.8, ls=":")
ax.set_xlabel("$u/\\bar v$")
ax.set_ylabel("$r/R$")
ax.set_title("速度越不均匀，$\\alpha$ 越大：用平均流速算动能会偏小")
ax.legend(fontsize=9, loc="upper right")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec06_alpha.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec06_alpha.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：沿程与局部损失占比
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 3.8))
Ld = np.logspace(0.7, 3.7, 300)
hf = lam * Ld
hj = zeta * np.ones_like(Ld)
share = hj / (hf + hj) * 100
ax.semilogx(Ld, share, color="#1f6feb", lw=2)
ax.axhline(50, color="0.6", ls=":", lw=1.0)
for x0, lab in [(10, "$L/d=10$"), (100, "$L/d=100$"), (1000, "$L/d=1000$")]:
    j = np.argmin(abs(Ld - x0))
    ax.plot([x0], [share[j]], "o", color="#c62828")
    ax.annotate(f"{lab}: {share[j]:.0f}%", (x0, share[j]), textcoords="offset points",
                xytext=(-10, 10), fontsize=9, color="#c62828")
ax.set_xlabel("长径比 $L/d$")
ax.set_ylabel("局部损失占比 [%]")
ax.set_title("短管靠局部损失说话，长管靠沿程损失说话")
ax.grid(True, which="both", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec06_loss_share.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec06_loss_share.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print(f"runtime = {time.perf_counter() - T0:.2f} s")
