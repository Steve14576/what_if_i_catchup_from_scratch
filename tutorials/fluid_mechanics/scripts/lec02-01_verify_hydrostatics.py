# -*- coding: utf-8 -*-
"""第 02 讲验证脚本：静压强场、压强的三种表示、液柱式测压计。

规模纪律：闭式公式 + 一维扫点，目标 < 5 秒。
用法：uv run --with numpy --with matplotlib python lec02-01_verify_hydrostatics.py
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
RHO_W = 998.0
RHO_HG = 13550.0
RHO_AIR = 1.204
RHO_OIL = 850.0
P_ATM = 101325.0


def banner(t):
    print("\n" + "=" * 62)
    print(t)
    print("=" * 62)


# ----------------------------------------------------------------------
# EXP1：静压随深度线性；大气压的等温解与线性近似的误差
# ----------------------------------------------------------------------
banner("EXP1  hydrostatic pressure: linear in depth; atmosphere approx error")
print("  h[m]   p_gauge[kPa]   p_abs[kPa]")
for h in [0.0, 1.0, 5.0, 10.0, 50.0]:
    p = RHO_W * G * h
    print(f"  {h:5.1f}   {p/1e3:10.2f}     {(p+P_ATM)/1e3:10.2f}")
print(f"slope dp/dh = rho*g = {RHO_W*G:.1f} Pa/m (linear, exact for constant rho)")

print("\nair column vs water column, 10 m:")
print(f"  air : {RHO_AIR*G*10:.1f} Pa")
print(f"  water: {RHO_W*G*10:.1f} Pa")

print("\nisothermal atmosphere p=p0*exp(-g z/(R T)), T=293 K, R=287:")
print("   z[m]   exact[kPa]   linear[kPa]   diff[Pa]   diff/drop[%]")
T_K, R_GAS = 293.0, 287.0
for z in [10.0, 100.0, 1000.0, 3000.0]:
    exact = P_ATM * np.exp(-G * z / (R_GAS * T_K))
    linear = P_ATM - RHO_AIR * G * z
    drop = P_ATM - exact
    rel = abs(linear - exact) / drop * 100 if drop > 0 else 0.0
    print(f"  {z:7.0f}   {exact/1e3:9.2f}     {linear/1e3:9.2f}     {abs(linear-exact):8.1f}   {rel:10.2f}")
print("expect: linear is excellent below ~1 km, visibly wrong by 3 km.")

# ----------------------------------------------------------------------
# EXP2：U 形管测压计 —— 由读数反算容器压强，再正算回代
# ----------------------------------------------------------------------
banner("EXP2  U-tube manometer: solve then back-substitute")
h_hg = 0.25          # 水银面高差 m
H_conn = 0.5         # 箱底到低侧水银面之间的水柱高 m
H_water = 1.5        # 箱底到水面 m
p_bottom = RHO_HG * G * h_hg - RHO_W * G * H_conn
p_surface = p_bottom - RHO_W * G * H_water
print(f"mercury h = {h_hg} m, water column above the gauge {H_conn} m")
print(f"p_bottom(gauge) = {p_bottom:.0f} Pa = {p_bottom/1e3:.2f} kPa")
print(f"water above {H_water} m -> p_surface(gauge) = {p_surface:.0f} Pa = {p_surface/1e3:.2f} kPa")
check = p_surface + RHO_W * G * (H_water + H_conn) - RHO_HG * G * h_hg
print(f"residual of the loop equation = {check:.3e} Pa  (expect 0)")
print(f"absolute pressure at bottom = {(p_bottom+P_ATM)/1e3:.1f} kPa")

print("\npressure-difference manometer, water pipe + mercury, h=0.1 m:")
dp = (RHO_HG - RHO_W) * G * 0.1
print(f"  dp = (rho_m - rho_f) g h = ({RHO_HG:.0f}-{RHO_W:.0f})*9.81*0.1 = {dp:.0f} Pa = {dp/1e3:.2f} kPa")
print(f"  if one wrongly used rho_m*g*h alone: {RHO_HG*G*0.1/1e3:.2f} kPa (overestimates by the fluid column)")

print("\nvacuum: p_v = 40 kPa")
print(f"  p_abs = {(P_ATM-40000)/1e3:.2f} kPa")
print(f"  vacuum head = {40000/(RHO_W*G):.2f} m water = {40000/(RHO_HG*G)*1e3:.0f} mm mercury")

# ----------------------------------------------------------------------
# EXP3：斜管微压计的放大倍数
# ----------------------------------------------------------------------
banner("EXP3  inclined manometer: amplification 1/sin(alpha)")
dp_target = 20.0     # Pa
rho_alc = 800.0
h_vert = dp_target / (rho_alc * G)
print(f"dp = {dp_target} Pa, fluid rho = {rho_alc} kg/m3 -> vertical head h = {h_vert*1e3:.2f} mm")
print("  alpha[deg]   l[mm]    l/h")
for a in [5.0, 10.0, 15.0, 30.0, 60.0, 90.0]:
    l = h_vert / np.sin(np.radians(a))
    print(f"  {a:9.0f}   {l*1e3:7.2f}   {l/h_vert:6.3f}")
print(f"at alpha=15 deg: {h_vert/np.sin(np.radians(15))*1e3:.2f} mm, amplification {1/np.sin(np.radians(15)):.3f}")
print("resolution: 1 mm reading on the inclined tube = 1*sin(alpha) mm of head")
for a in [15.0, 30.0]:
    dpa = rho_alc * G * 1e-3 * np.sin(np.radians(a))
    print(f"  alpha={a:4.0f} deg -> 1 mm reading means {dpa:.2f} Pa")

# ----------------------------------------------------------------------
# EXP4：等压面垂直于质量力（含非重力场）
# ----------------------------------------------------------------------
banner("EXP4  isobaric surface is perpendicular to body force")
a_acc = 2.0   # 水平加速度 m/s^2
slope = a_acc / G
print(f"body force f=(a,0,-g) with a={a_acc} m/s2 -> isobar slope dz/dx = a/g = {slope:.4f}")
print(f"  tilt angle = {np.degrees(np.arctan(slope)):.2f} deg")
x = np.linspace(0, 3, 7)
z = slope * x
# 沿等压面走，dp 应为 0
dp_along = RHO_W * (a_acc * np.gradient(x) - G * np.gradient(z))
print(f"  max |dp| along the sampled isobar = {np.max(np.abs(dp_along)):.2e} Pa (expect ~0)")
print("expect: 自由面（也是等压面）随加速度倾斜，斜率 a/g；重力场 a=0 时退化为水平面。")

# ----------------------------------------------------------------------
# FIG 1：静压随深度，以及绝对/表/真空三种表示
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 4.6))
h = np.linspace(0, 10, 200)
p_g = RHO_W * G * h / 1e3
ax.plot(p_g, h, color="#1f6feb", lw=2.2, label="表压强 $p_g=\\rho g h$")
ax.plot(p_g + P_ATM / 1e3, h, color="#c62828", lw=1.6, ls="--", label="绝对压强 $p_{abs}=p_{atm}+\\rho g h$")
ax.axvline(P_ATM / 1e3, color="0.6", lw=0.9, ls=":")
ax.text(P_ATM / 1e3 + 2, 0.3, "大气压 101.3 kPa", fontsize=9, color="0.35")
ax.invert_yaxis()
ax.set_xlabel("压强 [kPa]")
ax.set_ylabel("深度 h [m]（向下为正）")
ax.set_title("静压随深度线性增加：斜率就是 $\\gamma=\\rho g$")
ax.grid(alpha=0.25)
ax.legend(loc="lower right", fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec02_pressure_depth.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec02_pressure_depth.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 2：U 形管测压计示意
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 4.4))
ax.add_patch(Rectangle((0.15, 2.1), 1.2, 1.5, fill=False, lw=2))
ax.plot([0.15, 1.35], [2.9, 2.9], color="#1f6feb", lw=1.2)
ax.text(0.2, 3.05, "容器内水，深 $H$", fontsize=9)
# 测压管：从容器底向下，再 U 形回转
ax.plot([0.75, 0.75], [2.1, 1.5], color="k", lw=1.6)
ax.plot([0.75, 0.75], [1.5, 0.8], color="#1f6feb", lw=1.6)
ax.plot([0.75, 0.75], [0.8, 0.55], color="0.35", lw=1.6)          # 水银左支
ax.plot([0.75, 1.55], [0.55, 0.55], color="0.35", lw=1.6)          # U 形底
ax.plot([1.55, 1.55], [0.55, 1.02], color="0.35", lw=1.6)          # 水银右支
ax.plot([1.55, 1.55], [1.02, 1.35], color="k", lw=1.6)             # 开口管
ax.plot([0.75, 1.55], [0.8, 0.8], ls="--", color="#c62828", lw=1.0)
ax.plot([0.75, 1.55], [1.02, 1.02], ls="--", color="#c62828", lw=1.0)
ax.annotate("", xy=(1.62, 1.02), xytext=(1.62, 0.8),
            arrowprops=dict(arrowstyle="<->", color="#c62828", lw=1.2))
ax.text(1.68, 0.89, "$h$", color="#c62828", fontsize=11)
ax.text(1.0, 0.70, "水银", fontsize=9, color="0.3")
ax.text(0.80, 1.55, "水", fontsize=9, color="#1f6feb")
ax.text(1.58, 1.42, "通大气", fontsize=9)
ax.text(0.62, 0.86, "等压面", fontsize=8, color="#c62828")
ax.set_xlim(0, 2.4)
ax.set_ylim(0.35, 3.5)
ax.axis("off")
ax.set_title("U 形管测压计：在同一水平面上取等压面，两边列压强相等")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec02_utube.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec02_utube.svg"))
plt.close(fig)

# ----------------------------------------------------------------------
# FIG 3：斜管放大倍数
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 4.0))
alpha = np.linspace(5, 90, 300)
ax.semilogy(alpha, 1 / np.sin(np.radians(alpha)), color="#1f6feb", lw=2)
for a in [15, 30]:
    ax.plot([a], [1 / np.sin(np.radians(a))], "o", color="#c62828")
    ax.annotate(f"{a}°: {1/np.sin(np.radians(a)):.2f}×", (a, 1 / np.sin(np.radians(a))),
                textcoords="offset points", xytext=(8, -4), fontsize=9, color="#c62828")
ax.set_xlabel("斜管倾角 α [°]")
ax.set_ylabel("放大倍数 $l/h=1/\\sin\\alpha$")
ax.set_title("斜管把液柱拉长：倾角越小，读数越灵敏，量程越小")
ax.grid(True, which="both", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "lec02_incline.png"), dpi=160)
fig.savefig(os.path.join(FIG, "lec02_incline.svg"))
plt.close(fig)

print(f"\nfigures written to: {os.path.abspath(FIG)}")
print(f"runtime = {time.perf_counter() - T0:.2f} s")
