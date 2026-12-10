# -*- coding: utf-8 -*-
"""第 08 讲验证脚本：相似准则比尺、Re/Fr 矛盾、pi 定理与自模区。

规模纪律：闭式公式与一维扫描，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec08-01_verify_similarity.py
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
# EXP1：两套相似准则的比尺表
# ----------------------------------------------------------------------
banner("EXP1  scale ratios under Re similarity and Fr similarity")
print("  lambda    Re-law: v_r      Q_r       F_r")
for lam in [1 / 5, 1 / 10, 1 / 25, 1 / 100]:
    vr = 1 / lam
    qr = lam
    fr = 1.0
    print(f"  {lam:6.3f}        {vr:8.3f}   {qr:8.4f}   {fr:8.3f}")
print("\n  lambda    Fr-law: v_r      Q_r       F_r")
for lam in [1 / 5, 1 / 10, 1 / 25, 1 / 100]:
    vr = np.sqrt(lam)
    qr = lam ** 2.5
    fr = lam ** 3
    print(f"  {lam:6.3f}        {vr:8.4f}   {qr:8.6f}   {fr:8.6f}")
print("expect: Re law requires a FAST model (v_m = v/lambda) and gives equal forces;")
print("        Fr law requires a SLOW model (v_m = sqrt(lambda) v) and tiny flows.")

# ----------------------------------------------------------------------
# EXP2：为什么 Re 与 Fr 不能同时满足
# ----------------------------------------------------------------------
banner("EXP2  Re and Fr cannot be satisfied together with one fluid")
nu_proto = 1.0e-6     # 水 20C
nu_air = 1.5e-5
print("  lambda    nu_m/nu needed   nu_m [m2/s]   vs water   vs air")
for lam in [1.0, 0.5, 0.1, 0.05, 0.01]:
    ratio = lam ** 1.5
    nu_m = nu_proto * ratio
    print(f"  {lam:6.3f}      {ratio:10.4f}      {nu_m:.3e}     {nu_m/nu_proto:7.3f}x   {nu_m/nu_air:7.3f}x")
print("expect: a 1:10 model needs nu_m = 3.2e-8 m2/s, i.e. 31.6 times thinner than water.")
print("        no ordinary liquid is that inviscid, so one usually drops Fr or Re and corrects.")

# ----------------------------------------------------------------------
# EXP3：pi 定理 —— 量纲矩阵的秩与 pi 项个数
# ----------------------------------------------------------------------
banner("EXP3  Buckingham pi: F = f(rho, v, d, mu)")
# 量纲：M, L, T
# F: M L T^-2 ; rho: M L^-3 ; v: L T^-1 ; d: L ; mu: M L^-1 T^-1
A = np.array([
    [1, 1, 0, 0, 1],    # M
    [1, -3, 1, 1, -1],  # L
    [-2, 0, -1, 0, -1],  # T
], dtype=float)
rank = np.linalg.matrix_rank(A)
n = A.shape[1]
print("dimensional matrix (rows M,L,T; cols F,rho,v,d,mu):")
print(A)
print(f"rank = {rank}, number of variables n = {n} -> number of pi groups = {n-rank}")
print("choose repeating variables rho, v, d:")
print("  pi1 = F/(rho v^2 d^2)")
print("  pi2 = rho v d / mu = Re")
print("so F = rho v^2 d^2 * phi(Re):  dimensionless drag coefficient depends on Re only.")

# 用圆球阻力经验式验证：Cd 确实是 Re 的函数
Re_demo = np.array([1.0, 10.0, 100.0, 1000.0, 1e4, 1e5])
Cd = 24 / Re_demo + 4 / np.sqrt(Re_demo) + 0.4     # 光滑经验式，1 < Re < 2e5
print("\n  Re        Cd (empirical sphere)")
for r_, c_ in zip(Re_demo, Cd):
    print(f"  {r_:8.0f}   {c_:10.4f}")

# ----------------------------------------------------------------------
# EXP4：自模区 —— 为什么模型不必严格同 Re
# ----------------------------------------------------------------------
banner("EXP4  self-similarity: Cd of a sphere flattens at high Re")
Re = np.logspace(0, 5.3, 400)
Cd = 24 / Re + 4 / np.sqrt(Re) + 0.4
for r0 in [1e3, 1e4, 1e5, 2e5]:
    i = np.argmin(abs(Re - r0))
    print(f"  Re = {r0:8.0f}: Cd = {Cd[i]:.3f}")
print("expect: above Re ~ 1e3 the sphere Cd only drifts from 0.55 to 0.41 - the flow is 'self-similar'.")
print("        a model only needs Re above the self-similar threshold, not exactly equal to the prototype.")

# ----------------------------------------------------------------------
# FIG 1：比尺随 lambda 变化（对数坐标）
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.2))
lam = np.logspace(-2.2, 0, 300)
ax.loglog(lam, 1 / lam, label="Re 相似：$v_m/v=1/\\lambda$", color="#c62828", lw=2)
ax.loglog(lam, np.sqrt(lam), label="Fr 相似：$v_m/v=\\sqrt{\\lambda}$", color="#1f6feb", lw=2)
ax.loglog(lam, lam ** 2.5, label="Fr 相似：$Q_m/Q=\\lambda^{2.5}$", color="#2e7d32", lw=1.6, ls="--")
ax.loglog(lam, lam, label="Re 相似：$Q_m/Q=\\lambda$", color="#c62828", lw=1.6, ls="--")
ax.set_xlabel("缩尺 $\\lambda=L_m/L$")
ax.set_ylabel("模型/原型 比值")
ax.set_title("两套准则给出的比尺完全不同：Re 要快模型，Fr 要慢模型")
ax.legend(fontsize=9)
ax.grid(True, which="both", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec08_scales.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec08_scales.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：圆球 Cd-Re 曲线与自模区
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.2))
ax.loglog(Re, Cd, color="#1f6feb", lw=2)
ax.axhline(0.4, color="#c62828", ls="--", lw=1.2)
ax.text(1.5, 0.46, "高 $Re$ 时段：$C_d\\approx0.4$", fontsize=9, color="#c62828")
ax.axvspan(1e3, 2e5, color="0.85", alpha=0.4)
ax.text(3e3, 3.0, "模型只需落进这一段", fontsize=9, color="0.25")
ax.set_xlabel("$Re$")
ax.set_ylabel("$C_d$")
ax.set_title("圆球阻力系数只依赖于 $Re$，且高 $Re$ 时趋于常数")
ax.grid(True, which="both", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec08_cd_re.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec08_cd_re.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：同时满足 Re 与 Fr 所需的粘度
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 3.8))
lam2 = np.logspace(-2.5, 0, 300)
nu_need = nu_proto * lam2 ** 1.5
ax.loglog(lam2, nu_need, color="#1f6feb", lw=2, label="同时满足 Re 与 Fr 所需 $\\nu_m$")
ax.axhline(nu_proto, color="#c62828", ls="--", lw=1.4, label="水 $\\nu=10^{-6}$")
ax.axhline(nu_air, color="#2e7d32", ls=":", lw=1.4, label="空气 $\\nu=1.5\\times10^{-5}$")
ax.set_xlabel("缩尺 $\\lambda$")
ax.set_ylabel("运动粘度 $\\nu_m$ [m$^2$/s]")
ax.set_title("模型越小，所需粘度越低：普通流体做不到")
ax.legend(fontsize=9)
ax.grid(True, which="both", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec08_nu_need.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec08_nu_need.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
