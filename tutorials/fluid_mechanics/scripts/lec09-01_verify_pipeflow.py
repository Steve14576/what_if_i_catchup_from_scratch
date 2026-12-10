# -*- coding: utf-8 -*-
"""第 09 讲验证脚本：层流解析解、Colebrook 迭代、莫迪图、临界雷诺数。

规模纪律：闭式公式 + 一维扫描 + 不动点迭代，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec09-01_verify_pipeflow.py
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


def colebrook(Re, eps_d, tol=1e-10, itmax=100):
    """不动点迭代解 1/sqrt(f) = -2 log10(eps/(3.7d) + 2.51/(Re sqrt f))"""
    f = 0.02
    hist = []
    for _ in range(itmax):
        rhs = -2.0 * np.log10(eps_d / 3.7 + 2.51 / (Re * np.sqrt(f)))
        f_new = 1.0 / rhs ** 2
        hist.append(f_new)
        if abs(f_new - f) < tol:
            return f_new, hist
        f = f_new
    return f, hist


def swamee_jain(Re, eps_d):
    return 0.25 / np.log10(eps_d / 3.7 + 5.74 / Re ** 0.9) ** 2


# ----------------------------------------------------------------------
# EXP1：层流解析解与 Q ~ d^4
# ----------------------------------------------------------------------
banner("EXP1  laminar pipe: profile, Q ~ d^4")
mu, rho, d, L, dp = 0.10, 900.0, 0.010, 2.0, 2000.0
v = d ** 2 * dp / (32 * mu * L)
Q = v * np.pi * d ** 2 / 4
Re = rho * v * d / mu
hf = 32 * mu * L * v / (rho * G * d ** 2)
print(f"oil: mu={mu}, rho={rho}, d={d} m, L={L} m, dp={dp} Pa")
print(f"  mean velocity v = d^2 dp/(32 mu L) = {v:.5f} m/s")
print(f"  flow Q = {Q:.4e} m3/s = {Q*1e6:.2f} mL/s")
print(f"  Re = {Re:.3f} -> laminar")
print(f"  head loss hf = 32 mu L v/(rho g d^2) = {hf:.5f} m ; dp/(rho g) = {dp/(rho*G):.5f} m")
print(f"  u_max/v = 2.000 (parabolic profile)")

print("\nQ vs d^4 at fixed pressure gradient:")
for dd in [0.005, 0.010, 0.020, 0.040]:
    qq = np.pi * dd ** 4 * dp / (128 * mu * L)
    print(f"  d = {dd:.3f} m -> Q = {qq:.4e} m3/s ; Q/d^4 = {qq/dd**4:.4e}")

# ----------------------------------------------------------------------
# EXP2：湍流沿程阻力 —— Colebrook 迭代与显式近似
# ----------------------------------------------------------------------
banner("EXP2  turbulent friction: Colebrook iteration vs Swamee-Jain")
d2, L2, v2, eps = 0.20, 100.0, 1.5, 0.2e-3
nu = 1.0e-6
Re2 = v2 * d2 / nu
eps_d = eps / d2
print(f"d={d2} m, L={L2} m, v={v2} m/s, eps={eps*1e3} mm, nu={nu} -> Re={Re2:.0f}, eps/d={eps_d:.5f}")
lam, hist = colebrook(Re2, eps_d)
print("  iteration history:", " ".join(f"{h:.6f}" for h in hist))
print(f"  Colebrook lambda = {lam:.6f}")
print(f"  Swamee-Jain lambda = {swamee_jain(Re2, eps_d):.6f}")
hf2 = lam * (L2 / d2) * v2 ** 2 / (2 * G)
print(f"  hf = lambda (L/d) v^2/(2g) = {lam:.5f} x {L2/d2:.1f} x {v2**2/(2*G):.5f} = {hf2:.3f} m")
print(f"  wall shear tau_w = lambda rho v^2/8 = {lam*998*v2**2/8:.2f} Pa")

print("\npressure-gradient solving: d=0.15 m, L=50 m, hf=3 m, eps=0.15 mm, water")
d3, L3, hf3, eps3 = 0.15, 50.0, 3.0, 0.15e-3
vv = 1.0
for i in range(6):
    Re3 = vv * d3 / nu
    lam3 = swamee_jain(Re3, eps3 / d3) if Re3 > 4000 else 64 / Re3
    vv_new = np.sqrt(2 * G * hf3 / (lam3 * L3 / d3))
    print(f"  iter {i+1}: v={vv:.4f} -> Re={Re3:.0f}, lambda={lam3:.5f} -> v_new={vv_new:.4f}")
    vv = vv_new
print(f"  converged v = {vv:.3f} m/s, Q = {vv*np.pi*d3**2/4*1000:.2f} L/s")

# ----------------------------------------------------------------------
# EXP3：临界雷诺数对应的流速与流量
# ----------------------------------------------------------------------
banner("EXP3  flow rate at the laminar/turbulent boundary")
print("  d[m]   v_crit[m/s] (water)   Q_crit[L/s]")
for dd in [0.005, 0.01, 0.02, 0.05, 0.10, 0.20]:
    vc = 2300 * nu / dd
    print(f"  {dd:5.3f}   {vc:12.4f}          {vc*np.pi*dd**2/4*1000:10.3f}")
print("expect: only capillary-sized tubes stay laminar at ordinary velocities;")
print("        a 20 mm water pipe turns turbulent at about 0.115 m/s (0.36 L/s).")

# ----------------------------------------------------------------------
# FIG 1：层流速度剖面与剪应力
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5.6, 4.0))
eta = np.linspace(-1, 1, 300)
u_ratio = 2 * (1 - eta ** 2)
ax.plot(u_ratio, eta, color="#1f6feb", lw=2)
ax.axvline(1.0, color="0.6", ls=":", lw=1.0)
ax.axvline(2.0, color="0.6", ls=":", lw=1.0)
ax.text(2.02, 0.05, "$u_{max}=2\\bar v$", fontsize=9, color="0.35")
ax.text(0.98, -0.9, "$\\bar v$", fontsize=9, color="0.35")
ax.set_xlabel("$u/\\bar v$")
ax.set_ylabel("$r/R$")
ax.set_title("圆管层流：抛物线剖面，中心速度为平均速度的两倍")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec09_profile.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec09_profile.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：莫迪图（自制）
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.2, 5.0))
Re_l = np.logspace(2.5, 3.4, 100)
ax.loglog(Re_l, 64 / Re_l, color="#c62828", lw=2.2, label="层流 $\\lambda=64/Re$")
Re_t = np.logspace(3.6, 8, 400)
for ed in [0.0, 0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05]:
    lam_t = np.array([colebrook(r, max(ed, 1e-12))[0] for r in Re_t])
    label = "光滑管" if ed == 0 else f"$\\varepsilon/d={ed}$"
    ax.loglog(Re_t, lam_t, lw=1.6, label=label)
ax.axvspan(2300, 4000, color="0.85", alpha=0.6)
ax.text(2380, 0.055, "过渡区", fontsize=9, color="0.25")
ax.set_xlabel("$Re$")
ax.set_ylabel("沿程阻力系数 $\\lambda$")
ax.set_ylim(0.004, 0.1)
ax.set_xlim(3e2, 1e8)
ax.set_title("莫迪图：层流只与 $Re$ 有关，湍流还取决于相对粗糙度")
ax.grid(True, which="both", alpha=0.25)
ax.legend(fontsize=7, ncol=2, loc="lower left")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec09_moody.png"), dpi=170)
fig.savefig(os.path.join(FIG, "lec09_moody.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：Q ~ d^4
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.0, 3.8))
dd = np.logspace(-3, -1.4, 200)
qq = np.pi * dd ** 4 * dp / (128 * mu * L)
ax.loglog(dd, qq, color="#1f6feb", lw=2)
ax.set_xlabel("管径 $d$ [m]")
ax.set_ylabel("流量 $Q$ [m$^3$/s]")
ax.set_title("层流：压差固定时 $Q\\propto d^4$，直径加倍流量变 16 倍")
ax.grid(True, which="both", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec09_q_d4.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec09_q_d4.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print("done (this script runs in well under 1 s)")
