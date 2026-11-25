"""第08讲四组SVG/PNG：功能回路、器件端子、参考、电荷与损耗。

对应 ../08_晶体管与功率开关.md 第1、3、4、6节。
matplotlib无头渲染；仅生成本讲，不导入旧代码，不覆盖已有图片。
端子连通检查含G-S误短接、缺失源极返回负例；渲染后仍须目检。
"""
from __future__ import annotations

import math
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "svg.fonttype": "path", "axes.unicode_minus": False})
OUT = Path(__file__).resolve().parents[1] / "figures"
STEMS = ["lec08_fig1_paths", "lec08_fig2_devices", "lec08_fig3_references", "lec08_fig4_charge_losses"]
INK = "#263643"


class Circuit:
    def __init__(self, ax):
        self.ax, self.wires, self.parts = ax, [], {}

    def wire(self, a, b, color=INK):
        self.wires.append((a, b))
        self.ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=1.5)

    def resistor(self, name, a, b):
        self.parts[name] = (a, b)
        middle = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        if a[1] == b[1]:
            self.wire(a, (middle[0]-0.27, middle[1]))
            self.wire((middle[0]+0.27, middle[1]), b)
            self.ax.add_patch(Rectangle((middle[0]-0.27, middle[1]-0.13), 0.54, 0.26,
                                        fill=False, edgecolor=INK, lw=1.5))
            self.ax.text(middle[0], middle[1]+0.27, name, ha="center", fontsize=8)
        else:
            self.wire(a, (middle[0], middle[1]+0.27))
            self.wire((middle[0], middle[1]-0.27), b)
            self.ax.add_patch(Rectangle((middle[0]-0.13, middle[1]-0.27), 0.26, 0.54,
                                        fill=False, edgecolor=INK, lw=1.5))
            self.ax.text(middle[0]-0.20, middle[1], name, ha="right", va="center", fontsize=8)

    def node(self, a):
        self.ax.plot(*a, "o", color=INK, ms=4)

    def ref(self, a):
        x, y = a
        self.ax.plot([x, x], [y, y-0.10], color=INK, lw=1.4)
        for i, width in enumerate([0.20, 0.13, 0.06]):
            yy = y-0.10-i*0.06
            self.ax.plot([x-width, x+width], [yy, yy], color=INK, lw=1.4)
        self.ax.text(x, y-0.40, "REF", fontsize=8, ha="center")

    def verify(self, roles, terminals, resistor_nodes, wires=None):
        segments = self.wires if wires is None else wires
        points = set(roles.values()) | set(terminals)
        for a, b in segments:
            points.update([a, b])
        for a, b in self.parts.values():
            points.update([a, b])
        parent = {p: p for p in points}

        def root(p):
            while parent[p] != p:
                parent[p] = parent[parent[p]]
                p = parent[p]
            return p

        for a, b in segments:
            dx, dy = b[0]-a[0], b[1]-a[1]
            for p in points:
                cross = (p[0]-a[0])*dy-(p[1]-a[1])*dx
                on = abs(cross) < 1e-9 and min(a[0], b[0])-1e-9 <= p[0] <= max(a[0], b[0])+1e-9 and min(a[1], b[1])-1e-9 <= p[1] <= max(a[1], b[1])+1e-9
                if on:
                    parent[root(p)] = root(a)
        assert len({root(p) for p in roles.values()}) == len(roles), "命名节点被误短接"
        for terminal, node in terminals.items():
            assert root(terminal) == root(roles[node]), f"器件端子未接到{node}"
        for name, (first, second) in resistor_nodes.items():
            a, b = self.parts[name]
            assert root(a) == root(roles[first]) and root(b) == root(roles[second]), f"{name}端子连接错误"
            assert root(a) != root(b), f"{name}被导线旁路"


def arrow(ax, a, b, color="C3"):
    ax.annotate("", xy=b, xytext=a, arrowprops={"arrowstyle": "->", "lw": 1.7, "color": color})


def setup(ax, title, xmax=6):
    ax.set(title=title, xlim=(-0.6, xmax), ylim=(-0.70, 4.05))
    ax.set_aspect("equal")
    ax.axis("off")


def save(fig, stem):
    fig.tight_layout()
    for suffix in ["svg", "png"]:
        path = OUT / f"{stem}.{suffix}"
        if path.exists():
            raise FileExistsError("已存在本讲交付物，默认不覆盖")
        fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] {stem}: SVG/PNG")


def paths():
    fig, ax = plt.subplots(figsize=(9, 4.8))
    setup(ax, "Control signal and load power: separate responsibilities", xmax=8.0)
    # 功能图不是实物引脚图，控制连接在功率开关侧面，不旁路负载。
    c = Circuit(ax)
    ax.add_patch(Rectangle((0.1, 1.2), 2.1, 1.0, fill=False, edgecolor="C0", lw=1.8))
    ax.text(1.15, 1.7, "MCU control\n3.3 V, limited current", ha="center", va="center")
    ax.add_patch(Rectangle((4.3, 0.65), 1.8, 1.2, fill=False, edgecolor=INK, lw=1.8))
    ax.text(5.2, 1.25, "Controlled\nswitch", ha="center", va="center")
    c.resistor("L + R load", (5.2, 3.35), (5.2, 2.35))
    c.wire((5.2, 2.35), (5.2, 1.85))
    c.wire((5.2, 3.35), (7.1, 3.35))
    c.wire((5.2, 0.65), (5.2, 0))
    c.wire((5.2, 0), (7.1, 0))
    c.wire((7.1, 3.35), (7.1, 2.05))
    c.wire((7.1, 1.05), (7.1, 0))
    ax.add_patch(Circle((7.1, 1.55), 0.5, fill=False, edgecolor=INK, lw=1.5))
    ax.text(7.1, 1.55, "+\n-", ha="center", va="center", fontsize=10)
    ax.text(7.65, 1.55, "12 V\nload supply", va="center", fontsize=8)
    c.wire((2.2, 1.7), (4.3, 1.7), "C0")
    c.wire((1.15, 1.2), (1.15, 0), "C0")
    c.wire((1.15, 0), (5.2, 0), "C0")
    c.ref((3.4, 0))
    ax.text(3.0, 1.96, "control input", ha="center", color="C0", fontsize=8)
    arrow(ax, (6.2, 2.8), (6.2, 1.95))
    arrow(ax, (6.2, 1.0), (6.2, 0.2))
    ax.text(4.95, 3.62, "load current", ha="center", fontsize=9)
    ax.text(1.3, 3.1, "Signal changes switch state.\nLoad supply provides the energy.", color="C0", fontsize=9)
    save(fig, STEMS[0])


def device_panel(ax, mos):
    setup(ax, "N-channel MOSFET: G referenced to S" if mos else "NPN BJT: B-E current drive", xmax=5.8)
    c = Circuit(ax)
    control, drive_node, drain, source, power = (0, 1.75), (2.35, 1.75), (3.5, 2.45), (3.5, 0.65), (3.5, 3.55)
    c.resistor("Rg" if mos else "Rb", control, (1.4, 1.75))
    c.wire((1.4, 1.75), drive_node)
    c.wire((1.8, 1.75), (1.8, 1.30))
    c.resistor("Rpd" if mos else "Rbe", (1.8, 1.30), (1.8, 0.30))
    c.wire((1.8, 0.30), (1.8, 0))
    critical = (source, (3.5, 0))
    c.wire(*critical)
    c.wire((1.8, 0), (3.5, 0))
    c.ref((2.8, 0))
    c.resistor("LOAD", power, (3.5, 2.75))
    c.wire((3.5, 2.75), drain)
    # 半导体符号内部笔画不是零阻导线，不参与金属导线的连通归并。
    if mos:
        ax.plot([2.35, 2.90], [1.75, 1.75], color=INK, lw=1.5)
        ax.plot([2.90, 2.90], [1.2, 2.20], color=INK, lw=1.8)
        for lower, upper in [(1.2, 1.44), (1.58, 1.82), (1.96, 2.20)]:
            ax.plot([3.1, 3.1], [lower, upper], color=INK, lw=1.8)
        ax.plot([3.5, 3.5, 3.1], [2.45, 2.15, 2.15], color=INK, lw=1.5)
        ax.plot([3.5, 3.5, 3.1], [0.65, 1.25, 1.25], color=INK, lw=1.5)
        ax.text(2.6, 2.05, "G", fontsize=9)
        ax.text(3.73, 2.35, "D", fontsize=9)
        ax.text(3.73, 0.7, "S", fontsize=9)
        ax.text(4.0, 1.60, "body details\nnot shown", fontsize=8)
    else:
        ax.add_patch(Circle((3.18, 1.60), 0.74, fill=False, edgecolor=INK, lw=1.2))
        ax.plot([2.35, 2.8], [1.75, 1.75], color=INK, lw=1.5)
        ax.plot([2.8, 2.8], [1.12, 2.05], color=INK, lw=1.8)
        ax.plot([2.8, 3.5, 3.5], [1.93, 2.25, 2.45], color=INK, lw=1.5)
        ax.plot([2.8, 3.5, 3.5], [1.32, 0.95, 0.65], color=INK, lw=1.5)
        arrow(ax, (3.07, 1.18), (3.5, 0.95), INK)
        ax.text(2.35, 2.05, "B", fontsize=9)
        ax.text(3.75, 2.35, "C", fontsize=9)
        ax.text(3.75, 0.7, "E", fontsize=9)
    c.node((1.8, 1.75))
    ax.text(-0.15, 2.18, "control", fontsize=8)
    ax.text(3.5, 3.83, "+Vs", fontsize=9, ha="center")
    roles = {"CONTROL": control, "DRIVE": drive_node, "SW": drain, "REF": (1.8, 0), "POWER": power}
    terms = {drive_node: "DRIVE", drain: "SW", source: "REF"}
    mapping = {"Rg" if mos else "Rb": ("CONTROL", "DRIVE"), "Rpd" if mos else "Rbe": ("DRIVE", "REF"), "LOAD": ("POWER", "SW")}
    c.verify(roles, terms, mapping)
    if mos:
        for name, segments in [("missing source return", [w for w in c.wires if w != critical]),
                               ("gate source short", c.wires + [(drive_node, source)])]:
            try:
                c.verify(roles, terms, mapping, wires=segments)
            except AssertionError:
                print(f"[OK] topology negative: {name}")
            else:
                raise AssertionError("端子错误负例未显形")


def devices():
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
    device_panel(axes[0], False)
    device_panel(axes[1], True)
    fig.suptitle("Port and metal-wire topology only: load protection must be designed separately", fontsize=10)
    save(fig, STEMS[1])


def references():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4))
    specifications = [("N low-side", "N-ch", "D", "S", "VG=3.3 V", "VS=0 V", "VGS=3.3 V", False),
                      ("N high-side: insufficient drive", "N-ch", "D", "S", "VG=3.3 V", "VS=3.0 V", "VGS=0.3 V", True),
                      ("P high-side: relative pull-down", "P-ch", "S", "D", "VG=8.7 V", "VS=12 V", "VGS=-3.3 V", True)]
    for ax, (title, name, top_port, bottom_port, vg, vs, vgs, high) in zip(axes, specifications):
        setup(ax, title, xmax=4.5)
        c = Circuit(ax)
        ax.add_patch(Rectangle((1.5, 1.3), 1.35, 1.25, fill=False, edgecolor=INK, lw=1.6))
        ax.text(2.15, 1.95, name, ha="center", va="center", fontsize=10)
        ax.text(2.15, 2.34, top_port, ha="center")
        ax.text(2.15, 1.46, bottom_port, ha="center")
        ax.text(1.60, 1.95, "G", va="center", fontsize=8)
        c.wire((0.0, 1.95), (1.5, 1.95), "C0")
        ax.text(-0.05, 2.25, vg, color="C0", fontsize=8)
        if high:
            c.wire((2.15, 2.55), (2.15, 3.40))
            c.wire((2.15, 1.30), (2.15, 1.0))
            c.resistor("LOAD", (2.15, 1.0), (2.15, 0))
        else:
            c.wire((2.15, 2.55), (2.15, 2.75))
            c.resistor("LOAD", (2.15, 3.65), (2.15, 2.75))
            c.wire((2.15, 1.30), (2.15, 0))
        ax.text(2.15, 3.85, "+12 V", ha="center", fontsize=9)
        c.ref((2.15, 0))
        ax.text(3.02, 2.55 if name == "P-ch" else 1.1, vs, fontsize=8)
        ax.text(0.2, 0.32, vgs, color="C3", fontsize=9)
    fig.suptitle("Terminal blocks emphasize reference voltages, not complete high-side drivers", fontsize=10)
    save(fig, STEMS[2])


def charge_losses():
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.1))
    ax = axes[0, 0]
    ax.plot([0, 4, 10, 20], [0, 2, 2, 3.3], "o-")
    ax.axvspan(4, 10, color="C2", alpha=0.15, label="Qgd=6 nC (illustration)")
    ax.set(title="Gate-charge illustration, not a datasheet", xlabel="moved charge (nC)", ylabel="VGS (V)")
    ax.text(5.0, 2.20, "Miller plateau", fontsize=8)
    ax.legend(fontsize=8, loc="upper left")
    ax = axes[0, 1]
    ns = np.linspace(0, 600, 501)
    power = 12 * 2 * (ns / 600)
    ax.plot(ns, power, label="one triangular overlap event")
    ax.fill_between(ns, power, alpha=0.18)
    ax.set(title="Overlap energy: integral of voltage x current", xlabel="time (ns)", ylabel="instantaneous power (W)")
    ax.text(35, 17, "0.5 x 24 W x 0.6 us\n=7.2 uJ per event", fontsize=9)
    ax.legend(fontsize=8, loc="lower right")
    ax = axes[1, 0]
    x = np.array([2, 10, 50])
    losses = 0.5 * 12 * 2 * (2 * 6e-9 / (x * 1e-3)) * 20000
    ax.bar([0, 1, 2], losses, color=["C3", "C0", "C2"], width=0.55)
    ax.set_xticks([0, 1, 2], ["2 mA", "10 mA", "50 mA"])
    ax.set(title="Drive current sensitivity in overlap model", xlabel="plateau drive current", ylabel="switch loss (W)")
    for pos, value in enumerate(losses):
        ax.text(pos, value+0.03, f"{value:g} W", ha="center", fontsize=8)
    ax.set_ylim(0, 1.7)
    ax = axes[1, 1]
    thermal = np.array([35, 70, 140])
    temperatures = 60 + 0.424 * thermal
    ax.plot(thermal, temperatures, "o-")
    ax.set(title="Steady thermal estimate: Ta=60 C, P=0.424 W", xlabel="assumed thetaJA (C/W)", ylabel="estimated Tj (C)")
    for xval, yval in zip(thermal, temperatures):
        ax.annotate(f"{yval:.2f} C", (xval, yval), xytext=(3, 7), textcoords="offset points", fontsize=8)
    ax.set_ylim(68, 130)
    for ax in axes.flat:
        ax.grid(alpha=0.23)
    save(fig, STEMS[3])


def main():
    start = time.perf_counter()
    OUT.mkdir(exist_ok=True)
    for stem in STEMS:
        for suffix in ["svg", "png"]:
            if (OUT / f"{stem}.{suffix}").exists():
                raise FileExistsError("本讲图片已有结果，未经同意不覆盖")
    paths()
    devices()
    references()
    charge_losses()
    print(f"runtime_seconds={time.perf_counter()-start:.3f}")
    print("LIMIT: teaching diagrams and assumptions, not hardware construction approval")


if __name__ == "__main__":
    main()
