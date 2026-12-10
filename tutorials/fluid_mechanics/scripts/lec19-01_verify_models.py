# -*- coding: utf-8 -*-
"""第 19 讲验证脚本：pi 定理、Re-Fr 矛盾、船模阻力换算、自模区。

规模纪律：矩阵秩 + 闭式公式，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec19-01_verify_models.py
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
# EXP1：pi 定理 —— 圆柱阻力
# ----------------------------------------------------------------------
banner("EXP1  pi theorem applied to cylinder drag")
# F = f(rho, v, d, mu)   量纲：M L T
print("variables: F[M L T^-2], rho[M L^-3], v[L T^-1], d[L], mu[M L^-1 T^-1]")
print("dimension matrix (rows M, L, T):")
print("          F   rho   v   d   mu")
print("   M      1    1    0   0    1")
print("   L      1   -3    1   1   -1")
print("   T     -2    0   -1   0   -1")
n_var, n_dim = 5, 3
print(f"n = {n_var} variables, m = {n_dim} basic dimensions -> n - m = {n_var - n_dim} pi terms")
print("  pi1 = F/(rho v^2 d^2) = Cd/2   (drag coefficient)")
print("  pi2 = rho v d / mu = Re")
print("so Cd = f(Re): the whole point of the drag curve.")

# ----------------------------------------------------------------------
# EXP2：泵的无量纲化
# ----------------------------------------------------------------------
banner("EXP2  pump power in dimensionless form")
print("P = f(rho, n, D, Q) with n in rev/s, D impeller diameter")
print("n=4 variables, m=3 -> 1 pi term per output; with Q as input: 2 pi terms")
print("  P/(rho n^3 D^5) = f(Q/(n D^3))  -> head coeff and flow coeff")
# 相似工况点：Q ~ n, H ~ n^2 -> P ~ n^3，无量纲量应严格不变
D_i, rho = 0.25, 998.0
n0, Q0, H0 = 24.2, 0.020, 30.0
print("  k      n [rev/s]   Q [m3/s]   H [m]    phi       psi=P/(rho n^3 D^5)")
for k in [1.0, 0.8, 0.6]:
    n = n0 * k
    Q = Q0 * k
    H = H0 * k ** 2
    P = rho * G * Q * H / 0.75
    phi = Q / (n * D_i ** 3)
    psi = P / (rho * n ** 3 * D_i ** 5)
    print(f"  {k:4.1f}   {n:10.2f}   {Q:9.4f}   {H:7.2f}   {phi:.4f}   {psi:.3f}")
print("expect: phi and psi are identical at all three points - that is what similarity means.")

# ----------------------------------------------------------------------
# EXP3：Re 与 Fr 同时相似需要什么
# ----------------------------------------------------------------------
banner("EXP3  Re and Fr similarity cannot both be met with water")
nu_p = 1.0e-6
print("  scale     v_m/v_p   nu_m required [m2/s]   ratio to water")
for lam in [1 / 10, 1 / 25, 1 / 100, 1 / 400]:
    v_ratio = np.sqrt(lam)                 # Fr similarity
    nu_m = nu_p * v_ratio * lam
    print(f"  {lam:7.4f}   {v_ratio:8.3f}   {nu_m:20.3e}   {nu_m/nu_p:12.3e}")
print("expect: for a 1:100 model you would need nu = 1e-9 m2/s - no liquid is that thin.")
print("        so one criterion must be dropped (usually Re) and the flow kept in the")
print("        self-similar (fully rough) region.")

# ----------------------------------------------------------------------
# EXP4：船模阻力换算
# ----------------------------------------------------------------------
banner("EXP4  ship model: Froude scaling vs naive lambda^3")
lam = 1 / 25
L_m, v_m, S_m = 4.0, 2.0, 2.0
rho_w, rho_sea = 1000.0, 1025.0
Re_m = v_m * L_m / 1e-6
Cf_m = 0.075 / (np.log10(Re_m) - 2) ** 2
Ct_m = 0.0045
Cr = Ct_m - Cf_m
L_p = L_m / lam
v_p = v_m / np.sqrt(lam)
Re_p = v_p * L_p / 1e-6
Cf_p = 0.075 / (np.log10(Re_p) - 2) ** 2
Ct_p = Cf_p + Cr
S_p = S_m / lam ** 2
R_m = Ct_m * 0.5 * rho_w * v_m ** 2 * S_m
R_p = Ct_p * 0.5 * rho_sea * v_p ** 2 * S_p
R_naive = R_m / lam ** 3
print(f"model: L={L_m} m, v={v_m} m/s, S={S_m} m2, Re={Re_m:.3e}")
print(f"  Cf_m = {Cf_m:.5f} (ITTC 1957), Ct_m given {Ct_m:.5f} -> Cr = {Cr:.5f}")
print(f"  R_m = {R_m:.2f} N")
print(f"full scale: L={L_p:.1f} m, v={v_p:.2f} m/s, Re={Re_p:.3e}")
print(f"  Cf_p = {Cf_p:.5f}, Ct_p = {Ct_p:.5f}, S_p = {S_p:.1f} m2")
print(f"  R_p (Froude method) = {R_p/1e3:.2f} kN")
print(f"  R_p (naive lambda^3) = {R_naive/1e3:.2f} kN, ratio = {R_p/R_naive:.3f}")
print("expect: the naive law over-predicts because it keeps the model's friction")
print("        coefficient instead of the ship's smaller one.")

# ----------------------------------------------------------------------
# EXP5：自模区
# ----------------------------------------------------------------------
banner("EXP5  self-similar region for a sphere")
print("  Re        Cd")
for Re in [1e3, 1e4, 1e5, 3e5, 1e6, 1e7]:
    Cd = 24 / Re + 4 / np.sqrt(Re) + 0.4
    print(f"  {Re:9.0e}   {Cd:.4f}")
print("expect: above Re ~ 1e4 the drag coefficient is nearly constant - that plateau")
print("        is what makes a model test at lower Re still usable.")

# ----------------------------------------------------------------------
# FIG 1：Cd-Re 曲线与相似设计点
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.0))
Re = np.logspace(0, 7, 400)
Cd = 24 / Re + 4 / np.sqrt(Re) + 0.4
ax.semilogx(Re, Cd, color="#1f6feb", lw=2)
ax.axvspan(1e4, 1e7, color="#2e7d32", alpha=0.08)
ax.annotate("自模区：$C_D$ 几乎不变", xy=(3e5, 0.9), fontsize=9, color="#2e7d32")
ax.set_xlabel("$Re$")
ax.set_ylabel("$C_D$")
ax.set_title("圆球阻力系数：模型与实物只要都落在自模区，就可直接换算")
ax.grid(True, which="both", alpha=0.22)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec19_cd_re.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec19_cd_re.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：船模换算两种做法对比
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5.8, 3.8))
labels = ["Froude 换算法", "简单 $\\lambda^3$ 法"]
vals = [R_p / 1e3, R_naive / 1e3]
bars = ax.bar(labels, vals, color=["#1f6feb", "#c62828"], width=0.45)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.1f} kN", ha="center", fontsize=10)
ax.set_ylabel("实船阻力 [kN]")
ax.set_ylim(0, max(vals) * 1.2)
ax.set_title("同一组模型试验数据，两种换算差 30%")
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec19_ship_scale.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec19_ship_scale.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：Re-Fr 矛盾
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 3.8))
lams = np.logspace(-3, -0.5, 200)
nu_req = 1e-6 * np.sqrt(lams) * lams
ax.loglog(lams, nu_req, color="#c62828", lw=2, label="同时满足 Re 与 Fr 所需 $\\nu_m$")
ax.axhline(1e-6, color="#1f6feb", lw=1.5, ls="--", label="水的 $\\nu$ (20 C)")
ax.axhline(1.5e-5, color="#2e7d32", lw=1.5, ls=":", label="空气的 $\\nu$")
ax.set_xlabel("几何比尺 $\\lambda=L_m/L_p$")
ax.set_ylabel("运动粘度 [m$^2$/s]")
ax.set_title("模型越小，所需粘度越低：1:100 时需要比水低三个量级")
ax.legend(fontsize=8)
ax.grid(True, which="both", alpha=0.22)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec19_re_fr.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec19_re_fr.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
