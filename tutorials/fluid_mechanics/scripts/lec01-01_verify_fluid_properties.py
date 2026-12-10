# -*- coding: utf-8 -*-
"""第 01 讲验证脚本：流体物性与模型判据。

规模纪律：全部为手算量级的闭式/一维积分，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec01-01_verify_fluid_properties.py
输出纪律：控制台只打印 ASCII 记号（[OK] / ^2 / -> / <=），避免 GBK 控制台报错。
"""

import time
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False
matplotlib.rcParams["svg.fonttype"] = "path"

T0 = time.perf_counter()
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(FIG, exist_ok=True)

G = 9.81
RHO_W = 998.0
MU_W_20 = 1.002e-3
SIGMA_W = 0.0728


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


# ----------------------------------------------------------------------
# EXP1：轴与轴承间隙内的粘性力矩 —— 解析 vs 沿周向数值积分
# ----------------------------------------------------------------------
banner("EXP1  journal bearing: viscous torque, analytic vs numerical")
d = 0.10          # 轴直径 m
L = 0.20          # 轴承长度 m
delta = 0.15e-3   # 径向间隙 m
n_rpm = 600.0     # 转速 r/min
mu = 0.20         # 动力粘度 Pa.s

u = np.pi * d * n_rpm / 60.0        # 轴表面线速度
grad = u / delta                    # 间隙内速度近似线性 -> 剪切率
tau = mu * grad                     # 壁面切应力
A = np.pi * d * L                   # 侧表面积
F = tau * A
M_analytic = F * d / 2.0
P_analytic = M_analytic * (2 * np.pi * n_rpm / 60.0)

# 数值版：把周向分成 N 份，逐面积元积分力矩（绕轴）
N = 20000
th = (np.arange(N) + 0.5) * 2 * np.pi / N
dA = np.full(N, (d / 2.0) * (2 * np.pi / N) * L)   # 每个面积元（向量，供求和）
M_num = np.sum(tau * dA * (d / 2.0))

print(f"surface speed u        = {u:.4f} m/s")
print(f"shear rate du/dy       = {grad:.1f} 1/s")
print(f"wall shear tau         = {tau:.1f} Pa")
print(f"force F                = {F:.2f} N")
print(f"torque  analytic       = {M_analytic:.3f} N.m")
print(f"torque  numerical      = {M_num:.3f} N.m")
print(f"power   P = M*omega    = {P_analytic:.1f} W")
print(f"power   P = F*u        = {F*u:.1f} W   (should match)")
print("expect: analytic == numerical (uniform gap, linear profile);")
print("        P = M*omega == F*u, both are the same work rate.")

# EXP1c：放松"间隙均匀"这一条假设，看力矩涨多少
# 偏心轴承：间隙随周向变化 delta(theta) = delta0*(1 - eps*cos(theta))
print("\n[eccentric bearing] torque ratio vs eccentricity eps:")
print("   eps    M/M0(numerical)   M/M0(1/sqrt(1-eps^2))")
for eps in [0.0, 0.3, 0.5, 0.8, 0.9]:
    delta_th = delta * (1 - eps * np.cos(th))
    tau_th = mu * u / delta_th
    M_e = np.sum(tau_th * dA * (d / 2.0))
    print(f"  {eps:4.1f}      {M_e/M_analytic:10.4f}        {1/np.sqrt(1-eps**2):10.4f}")
print("expect: eccentricity raises torque; eps=0.9 -> about 2.3x (the gap is thin on one side)")
print("        this is why a worn bearing runs hot: the model is the same, the gap is not uniform.")

# EXP1d：锥形间隙（沿轴向线性变化），比较"按平均间隙算"的误差
L_cone = L
d1, d2 = 0.15e-3, 0.17e-3
z = np.linspace(0, L_cone, 20001)
delta_z = d1 + (d2 - d1) * z / L_cone
tau_z = mu * u / delta_z
M_cone = np.trapezoid(tau_z * np.pi * d * (d / 2.0), z)
M_avg = mu * u / ((d1 + d2) / 2.0) * np.pi * d * L_cone * (d / 2.0)
print(f"\n[conical gap] exact = {M_cone:.4f} N.m, mean-gap approx = {M_avg:.4f} N.m")
print(f"              relative error = {(M_cone/M_avg - 1)*100:+.2f} %")
print("expect: a 13% gap variation gives only about 0.1% error for the mean-gap estimate;")
print("        averaging the gap is fine, averaging the shear stress is not.")

# EXP1b：反问题 —— 由实测力矩反求粘度（作业 A2 的自检）
M_meas = 0.60
d2, L2, dl2, n2 = 0.10, 0.15, 0.5e-3, 300.0
u2 = np.pi * d2 * n2 / 60.0
grad2 = u2 / dl2
A2 = np.pi * d2 * L2
mu_fit = M_meas / (grad2 * A2 * d2 / 2.0)
print(f"[inverse] from M={M_meas} N.m at {n2:.0f} r/min -> mu = {mu_fit:.4f} Pa.s")
print("expect: 0.0811 Pa.s (oil-like), verify by forward substitution:")
M_back = mu_fit * grad2 * A2 * d2 / 2.0
print(f"         back-substituted M = {M_back:.3f} N.m  [OK]" if abs(M_back - M_meas) < 1e-9 else "         [FAIL]")

# ----------------------------------------------------------------------
# EXP2：毛细上升 —— 圆管与平行板，检验 h 与 1/r 成正比
# ----------------------------------------------------------------------
banner("EXP2  capillary rise: h ~ 1/r check (tube) and tube vs plates")
r_list = np.array([0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0]) * 1e-3   # 半径 m
h_tube = 2 * SIGMA_W / (RHO_W * G * r_list)
print("  r[mm]    h_tube[mm]   h*r[mm^2*1e-3]")
for r, h in zip(r_list, h_tube):
    print(f"  {r*1e3:6.3f}   {h*1e3:9.4f}      {h*r*1e6:8.4f}")
ratio = h_tube * r_list
print(f"h*r spread = {ratio.max() - ratio.min():.3e} m^2  (expect ~0 -> h ~ 1/r)")

gap = 1.0e-3   # 平行板间距（不是半径！）
h_p = 2 * SIGMA_W / (RHO_W * G * gap)
print(f"parallel plates, gap={gap*1e3:.1f} mm -> h = {h_p*1e3:.2f} mm")
print(f"round tube with diameter={gap*1e3:.1f} mm -> h = {2*SIGMA_W/(RHO_W*G*gap/2)*1e3:.2f} mm")
print("expect: plate gap d behaves like a tube of radius d (NOT diameter d/2);")
print("        same gap d gives plate h = 2 x tube h (radius d/2).")

# ----------------------------------------------------------------------
# EXP3：压缩性判据 —— 水要多大压强才变 1%？空气到 Ma 多少才变 5%？
# ----------------------------------------------------------------------
banner("EXP3  compressibility: water dV/V and air density vs Mach")
K_W = 2.19e9
dp = 10.0e6
dVV = dp / K_W
print(f"water: dp = {dp/1e6:.0f} MPa -> dV/V = {dVV*100:.3f} % ; density change {dVV*100:.3f} %")
dp_1pct = 0.01 * K_W
print(f"water: 1% volume change needs dp = {dp_1pct/1e6:.2f} MPa (= {dp_1pct/(RHO_W*G):.0f} m water head)")

gamma = 1.4
Ma = np.linspace(0.01, 1.0, 400)
rho_ratio = (1 + 0.5 * (gamma - 1) * Ma ** 2) ** (-1 / (gamma - 1))
T_ratio = (1 + 0.5 * (gamma - 1) * Ma ** 2) ** (-1)
drop5 = 1 - rho_ratio
idx = np.argmax(drop5 >= 0.05)
print(f"air isentropic: density drop 5% first reached at Ma = {Ma[idx]:.3f}")
print(f"   at Ma=0.30 -> drop {drop5[np.argmin(abs(Ma-0.30))]*100:.2f} %")
print(f"   at Ma=0.50 -> drop {drop5[np.argmin(abs(Ma-0.50))]*100:.2f} %")
print(f"   at Ma=0.70 -> drop {drop5[np.argmin(abs(Ma-0.70))]*100:.2f} %")
print("expect: the 0.3 rule of thumb corresponds to about 4-5% density change.")

# ----------------------------------------------------------------------
# EXP4：粘度随温度 —— 液体变稀、气体变稠
# ----------------------------------------------------------------------
banner("EXP4  viscosity vs temperature: liquid down, gas up")


def mu_water(TK):
    return 2.414e-5 * 10 ** (247.8 / (TK - 140.0))


def mu_air(TK):
    return 1.458e-6 * TK ** 1.5 / (TK + 110.4)


print("  T[C]    mu_water[mPa.s]   mu_air[uPa.s]")
for TC in [0, 20, 40, 60, 80, 100]:
    TK = TC + 273.15
    print(f"  {TC:4d}    {mu_water(TK)*1e3:12.3f}   {mu_air(TK)*1e6:12.3f}")
print("expect: water mu falls by ~5x from 0C to 100C; air mu rises by ~1.4x.")
print(f"water 20C nu = mu/rho = {mu_water(293.15)/RHO_W:.3e} m^2/s")
print(f"air   20C nu = mu/rho = {mu_air(293.15)/1.204:.3e} m^2/s")

# ----------------------------------------------------------------------
# FIG 1：两平板间的线性速度分布
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.axhline(0, color="k", lw=2.5)
ax.axhline(1, color="k", lw=2.5)
xs = np.linspace(0, 1, 6)
for y in xs[1:]:
    v = y
    ax.annotate("", xy=(v, y), xytext=(0, y),
                arrowprops=dict(arrowstyle="-|>", color="#1f6feb", lw=1.6))
ax.plot([0, 1], [0, 1], color="#c62828", ls="--", lw=1.2)
ax.text(0.52, 0.44, "u(y) = U y/h", color="#c62828", fontsize=11, rotation=33)
ax.set_xlim(-0.05, 1.25)
ax.set_ylim(-0.18, 1.22)
ax.set_xlabel("速度 u")
ax.set_ylabel("y（垂直于壁面）")
ax.set_title("下板静止、上板以 U 平移：间隙内速度线性分布，切应力处处相同")
ax.text(1.02, 1.02, "上板 U", fontsize=10)
ax.text(1.02, -0.12, "下板 0（无滑移）", fontsize=10)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec01_couette_profile.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec01_couette_profile.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：毛细上升高度与管径
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.2))
D_mm = np.logspace(np.log10(0.1), np.log10(10.0), 200)
h_t = 4 * SIGMA_W / (RHO_W * G * D_mm * 1e-3) * 1e3      # 圆管：直径 D
h_p = 2 * SIGMA_W / (RHO_W * G * D_mm * 1e-3) * 1e3      # 平行板：间距 d = D
ax.loglog(D_mm, h_t, label="圆管，直径 D", color="#1f6feb", lw=2)
ax.loglog(D_mm, h_p, label="平行板，间距 d = D", color="#c62828", lw=2, ls="--")
ax.axhline(1.0, color="0.5", lw=0.9, ls=":")
ax.text(0.12, 1.15, "1 mm：肉眼可见的界线", color="0.35", fontsize=9)
ax.set_xlabel("特征尺寸 [mm]（圆管取直径，平板取间距）")
ax.set_ylabel("上升高度 h [mm]")
ax.set_title("同一直径/间距下，圆管比平行板高出一倍：毛细上升与尺寸成反比")
ax.grid(True, which="both", alpha=0.25)
ax.legend(loc="upper right")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec01_capillary.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec01_capillary.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：空气密度相对变化与马赫数
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.plot(Ma, drop5 * 100, color="#1f6feb", lw=2)
ax.axhline(5, color="#c62828", lw=1.0, ls="--")
ax.axvline(Ma[idx], color="#c62828", lw=1.0, ls="--")
ax.plot([Ma[idx]], [drop5[idx] * 100], "o", color="#c62828")
ax.text(Ma[idx] + 0.03, 5.8, f"Ma = {Ma[idx]:.2f}, 5%", color="#c62828", fontsize=10)
ax.set_xlabel("马赫数 Ma")
ax.set_ylabel("密度相对下降 [%]")
ax.set_title("等熵流动中密度随马赫数的下降：Ma=0.3 对应约 4.5%")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec01_mach_density.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec01_mach_density.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print(f"runtime = {time.perf_counter() - T0:.2f} s")
