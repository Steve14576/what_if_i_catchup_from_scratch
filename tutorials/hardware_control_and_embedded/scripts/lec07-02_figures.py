"""第07讲四组拓扑与曲线图，目标 < 8秒，SVG/PNG同存。

对应讲义：../07_二极管与保护器件.md，第2、4、5节。
本脚本不导入旧讲脚本，不覆盖已有结果。所有参数为教学模型。
元件记录端子，导线记录连接；二极管方向、旁路和缺线负例均检查。
连通检查只是显形常见绘图错误，必须再逐张目检，不证明实物可用。
"""
from __future__ import annotations

import argparse
import math
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "svg.fonttype": "path", "axes.unicode_minus": False})
OUT = Path(__file__).resolve().parents[1] / "figures"
STEMS = ["lec07_fig1_diode_led", "lec07_fig2_rectifier", "lec07_fig3_flyback", "lec07_fig4_clamp_tradeoffs"]
REPLACE_DRAFT = False
COLOR = "#24313e"


class Drawing:
    def __init__(self, ax):
        self.ax = ax
        self.wires = []
        self.parts = {}

    def wire(self, a, b):
        self.wires.append((a, b))
        self.ax.plot([a[0], b[0]], [a[1], b[1]], color=COLOR, lw=1.6)

    def part(self, name, a, b, kind):
        assert name not in self.parts
        self.parts[name] = (a, b, kind)
        a, b = np.array(a, dtype=float), np.array(b, dtype=float)
        delta = b - a
        length = np.linalg.norm(delta)
        direction = delta / length
        normal = np.array([-direction[1], direction[0]])
        middle = (a + b) / 2
        half = 0.30 if kind != "coil" else 0.55
        self.wire(tuple(a), tuple(middle - half * direction))
        self.wire(tuple(middle + half * direction), tuple(b))
        if kind == "diode":
            # a始终是阳极，b始终是阴极；横杠位于阴极一侧。
            triangle = [middle - half * direction + 0.20 * normal,
                        middle - half * direction - 0.20 * normal,
                        middle + half * direction]
            self.ax.add_patch(Polygon(triangle, closed=True, facecolor="white", edgecolor=COLOR, lw=1.6))
            left, right = middle + half * direction + 0.25 * normal, middle + half * direction - 0.25 * normal
            self.ax.plot([left[0], right[0]], [left[1], right[1]], color=COLOR, lw=1.7)
        else:
            corners = [middle - half * direction + 0.18 * normal, middle + half * direction + 0.18 * normal,
                       middle + half * direction - 0.18 * normal, middle - half * direction - 0.18 * normal]
            self.ax.add_patch(Polygon(corners, closed=True, fill=False, edgecolor=COLOR, lw=1.6))
        label_point = middle + 0.38 * normal
        self.ax.text(label_point[0], label_point[1], name, ha="center", va="center", fontsize=9)

    def node(self, a, label=None, offset=(0.0, 0.27)):
        self.ax.plot(*a, "o", color=COLOR, ms=4)
        if label:
            self.ax.text(a[0] + offset[0], a[1] + offset[1], label, ha="center", fontsize=9)

    def reference(self, a):
        x, y = a
        self.ax.plot([x, x], [y, y - 0.15], color=COLOR, lw=1.5)
        for index, width in enumerate([0.25, 0.16, 0.07]):
            yy = y - 0.15 - index * 0.08
            self.ax.plot([x - width, x + width], [yy, yy], color=COLOR, lw=1.5)
        self.ax.text(x, y - 0.57, "REF", ha="center", fontsize=8)

    def verify(self, roles, expected, wires=None, parts=None):
        segments = self.wires if wires is None else wires
        elements = self.parts if parts is None else parts
        points = set(roles.values())
        for a, b in segments:
            points.update([a, b])
        for a, b, _ in elements.values():
            points.update([a, b])
        parent = {p: p for p in points}

        def root(p):
            while parent[p] != p:
                parent[p] = parent[parent[p]]
                p = parent[p]
            return p

        def on(p, a, b):
            dx, dy = b[0] - a[0], b[1] - a[1]
            cross = (p[0] - a[0]) * dy - (p[1] - a[1]) * dx
            return (abs(cross) < 1e-9 and min(a[0], b[0]) - 1e-9 <= p[0] <= max(a[0], b[0]) + 1e-9
                    and min(a[1], b[1]) - 1e-9 <= p[1] <= max(a[1], b[1]) + 1e-9)

        for a, b in segments:
            for p in points:
                if on(p, a, b):
                    parent[root(p)] = root(a)
        assert len({root(p) for p in roles.values()}) == len(roles), "命名节点被导线短接"
        for name, (first, second) in expected.items():
            a, b, kind = elements[name]
            assert root(a) == root(roles[first]), f"{name}首端没有接到{first}"
            assert root(b) == root(roles[second]), f"{name}末端没有接到{second}"
            assert root(a) != root(b), f"{name}被导线旁路"
            if kind == "diode":
                # 有序expected首端A、末端K；不把顺序当无向边。
                assert (first, second) != (second, first)


def setup(ax, title, xmax=6):
    ax.set(title=title, xlim=(-0.8, xmax), ylim=(-0.75, 4.1))
    ax.set_aspect("equal")
    ax.axis("off")


def arrow(ax, a, b, color="C3"):
    ax.annotate("", xy=b, xytext=a, arrowprops={"arrowstyle": "->", "lw": 1.8, "color": color})


def save(fig, stem):
    fig.tight_layout()
    for suffix in ["svg", "png"]:
        path = OUT / f"{stem}.{suffix}"
        if path.exists() and not REPLACE_DRAFT:
            raise FileExistsError("本讲结果已存在，不覆盖重跑")
        fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] {stem} SVG/PNG")


def diode_led():
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.7), gridspec_kw={"width_ratios": [0.8, 1.2, 1.2]})
    ax = axes[0]
    setup(ax, "A to K: forward current", xmax=3.6)
    d = Drawing(ax)
    d.part("D", (0.2, 2), (2.8, 2), "diode")
    ax.text(0.2, 1.65, "A", ha="center")
    ax.text(2.8, 1.65, "K", ha="center")
    arrow(ax, (0.3, 1.1), (2.7, 1.1))
    ax.text(1.5, 0.6, "iD positive: A -> K", ha="center", fontsize=8)
    ax.text(1.5, 2.85, "vD = vA - vK", ha="center", fontsize=9)
    d.verify({"A": (0.2, 2), "K": (2.8, 2)}, {"D": ("A", "K")})
    ax = axes[1]
    x = np.linspace(-1.1, 0.95, 600)
    y = np.where(x <= 0, -0.005, (np.exp(5 * x) - 1) / 140)
    ax.plot(x, y)
    ax.axhline(0, color="0.5", lw=0.8)
    ax.axvline(0, color="0.5", lw=0.8)
    ax.set(title="PN I-V: shape only", xlabel="voltage direction (normalized)", ylabel="current (normalized)", ylim=(-0.08, 0.8))
    ax.text(-0.92, 0.10, "reverse leakage\nnot zero", fontsize=8)
    ax.text(0.18, 0.45, "forward current\nrises nonlinearly", fontsize=8)
    ax.text(0.02, -0.24, "Illustration only, not a datasheet curve", transform=ax.transAxes, fontsize=8)
    ax.grid(alpha=0.25)
    ax = axes[2]
    setup(ax, "LED: one series current", xmax=5.0)
    d = Drawing(ax)
    source, junction, ref = (0, 3), (3.6, 3), (0, 0)
    d.part("R", source, (2.1, 3), "resistor")
    d.wire((2.1, 3), junction)
    d.part("LED", junction, (3.6, 0.6), "diode")
    d.wire((3.6, 0.6), (3.6, 0))
    d.wire(ref, (3.6, 0))
    d.reference((1.3, 0))
    ax.text(-0.05, 3.5, "+5 V", ha="left")
    ax.text(3.9, 2.6, "A")
    ax.text(3.9, 0.9, "K")
    arrow(ax, (4.0, 2.1), (4.6, 2.5), "C2")
    arrow(ax, (4.05, 1.65), (4.65, 2.05), "C2")
    ax.text(0.2, 0.75, "R=390 ohm\nVf=2 V model\nI=7.692 mA", fontsize=8)
    d.verify({"P": source, "N": junction, "REF": ref}, {"R": ("P", "N"), "LED": ("N", "REF")})
    save(fig, STEMS[0])


def rectifier():
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axes[0]
    setup(ax, "Bridge: ordered anode/cathode connections", xmax=7.8)
    d = Drawing(ax)
    a, b, p, n = (0.5, 1.75), (4.5, 1.75), (2.5, 3.35), (2.5, 0.15)
    d.part("D1", a, p, "diode")
    d.part("D2", b, p, "diode")
    d.part("D3", n, a, "diode")
    d.part("D4", n, b, "diode")
    d.wire(p, (6.6, 3.35))
    d.wire((6.6, 3.35), (6.6, 2.85))
    d.part("LOAD", (6.6, 2.85), (6.6, 0.65), "resistor")
    d.wire((6.6, 0.65), (6.6, 0.15))
    d.wire(n, (6.6, 0.15))
    d.node(a, "AC a", offset=(-0.35, 0.35))
    d.node(b, "AC b", offset=(0.45, 0.30))
    d.node(p, "P +", offset=(0, 0.33))
    d.node(n, "N -", offset=(0, -0.4))
    d.verify({"a": a, "b": b, "P": p, "N": n},
             {"D1": ("a", "P"), "D2": ("b", "P"), "D3": ("N", "a"), "D4": ("N", "b"), "LOAD": ("P", "N")})
    ax = axes[1]
    t = np.linspace(0, 0.060, 1800)
    signal = 6 * math.sqrt(2) * np.sin(2 * math.pi * 50 * t)
    ax.plot(t * 1000, signal, color="0.6", label="input: 6 Vrms, 50 Hz")
    ax.plot(t * 1000, np.maximum(signal, 0), ls=":", color="C2", lw=1.4, label="ideal half-wave")
    ax.plot(t * 1000, np.maximum(np.abs(signal) - 1.4, 0), color="C0", lw=1.5, label="bridge: two 0.7 V drops")
    ax.set(title="Unfiltered voltage is not regulated DC", xlabel="time (ms)", ylabel="voltage (V)")
    ax.legend(fontsize=8, loc="lower left")
    ax.grid(alpha=0.25)
    save(fig, STEMS[1])


def flyback_panel(ax, on):
    setup(ax, "Switch ON: diode blocks" if on else "Switch OFF: local freewheel loop", xmax=5.8)
    d = Drawing(ax)
    power, switch_node, ref = (0, 3.35), (2.3, 1.05), (0, 0)
    d.wire(power, (4.6, 3.35))
    d.wire((2.3, 3.35), (2.3, 2.95))
    d.part("L + R", (2.3, 2.95), (2.3, 1.45), "coil")
    d.wire((2.3, 1.45), switch_node)
    critical = (switch_node, (4.6, 1.05))
    d.wire(*critical)
    d.part("D", (4.6, 1.05), (4.6, 3.35), "diode")
    upper, lower = (2.3, 0.82), (2.3, 0.25)
    d.wire(switch_node, upper)
    d.wire(lower, (2.3, 0))
    d.wire(ref, (2.3, 0))
    for point in [upper, lower]:
        ax.add_patch(Circle(point, 0.045, color=COLOR))
    if on:
        ax.plot([lower[0], upper[0]], [lower[1], upper[1]], color=COLOR, lw=1.8)
    else:
        ax.plot([lower[0], lower[0] + 0.31], [lower[1], upper[1] - 0.05], color=COLOR, lw=1.8)
    ax.text(3.0, 0.38, "S", fontsize=9)
    d.wire(power, (0, 2.2))
    d.wire((0, 1.2), ref)
    ax.add_patch(Circle((0, 1.7), 0.5, fill=False, edgecolor=COLOR, lw=1.5))
    ax.text(0, 1.7, "+\n-", va="center", ha="center", fontsize=11)
    ax.text(-0.7, 1.7, "Vs", va="center", ha="center")
    d.reference((0.9, 0))
    d.node((2.3, 3.35))
    d.node(switch_node, "X", offset=(-0.2, 0.0))
    ax.text(4.97, 2.95, "K")
    ax.text(4.97, 1.35, "A")
    expected = {"L + R": ("P", "X"), "D": ("X", "P")}
    roles = {"P": power, "X": switch_node, "REF": ref}
    d.verify(roles, expected)
    # 此处开关是刻意允许的导通器件；不把它的绘图笔画当永久导线。
    arrow(ax, (1.75, 2.8), (1.75, 1.6))
    if on:
        arrow(ax, (2.8, 0.85), (2.8, 0.22))
        ax.text(0.3, 3.6, "current from supply", fontsize=8)
    else:
        arrow(ax, (5.35, 1.4), (5.35, 2.9))
        arrow(ax, (4.15, 3.7), (2.75, 3.7))
        arrow(ax, (2.85, 1.32), (4.1, 1.32))
        ax.text(0.35, 3.65, "iL stays downward", fontsize=8)
        reversed_parts = dict(d.parts)
        a, b, kind = reversed_parts["D"]
        reversed_parts["D"] = (b, a, kind)
        for label, kwargs in [("reversed diode", {"parts": reversed_parts}),
                              ("missing loop wire", {"wires": [w for w in d.wires if w != critical]})]:
            try:
                d.verify(roles, expected, **kwargs)
            except AssertionError:
                print(f"[OK] topology negative: {label}")
            else:
                raise AssertionError("负例未显形")


def flyback():
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    flyback_panel(axes[0], True)
    flyback_panel(axes[1], False)
    save(fig, STEMS[2])


def clamp_tradeoffs():
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7))
    t = np.linspace(0, 0.012, 1200)
    ax = axes[0, 0]
    for voltage in [0.7, 5, 24]:
        current = np.maximum((0.2 + voltage / 60) * np.exp(-t * 60 / 0.2) - voltage / 60, 0)
        ax.plot(t * 1000, current, label=f"Vk={voltage:g} V, node={12+voltage:g} V")
    ax.set(title="Same coil: faster decay costs higher voltage", xlabel="time after opening (ms)", ylabel="coil current (A)")
    ax.legend(fontsize=8)
    ax = axes[0, 1]
    ax.plot([0, 15, 17, 24], [0, 0.001, 0.02, 1], marker="o")
    for x, y, label in [(15, 0.001, "Vrwm"), (17, 0.02, "Vbr"), (24, 1, "Vc at stated pulse")]:
        ax.annotate(label, (x, y), xytext=(x - 7, y + 0.15), fontsize=8,
                    arrowprops={"arrowstyle": "->", "lw": 0.7})
    ax.axvline(20, ls="--", color="C3", label="hypothetical pin limit 20 V")
    ax.set(title="TVS illustration only: three conditions", xlabel="reverse voltage (V)", ylabel="current (A)", ylim=(-0.03, 1.4))
    ax.legend(fontsize=8, loc="upper left")
    ax = axes[1, 0]
    x = np.array([470, 1000, 2200])
    current = (5 - 3.6) / x * 1000
    ax.plot(x, current, "o-", label="injection into live 3.3 V rail")
    ax.plot(x, (5 - 0.3) / x * 1000, "s-", label="initial injection into 0 V rail")
    ax.set(title="Steering diode: current goes into the rail", xlabel="series resistance (ohm)", ylabel="injection current (mA)")
    ax.legend(fontsize=8)
    ax = axes[1, 1]
    hold = [0.5, 0.35]
    ax.bar([0, 1], hold, color=["C0", "C2"], width=0.55, label="assumed hold limit")
    ax.axhline(0.4, color="C3", ls="--", label="normal load 0.4 A")
    ax.set(title="PTC temperature example: not a product curve", ylabel="current (A)", ylim=(0, 0.65))
    ax.set_xticks([0, 1], ["25 C", "60 C\nfactor 0.70 assumed"])
    ax.legend(fontsize=8, loc="upper right")
    for ax in axes.flat:
        ax.grid(alpha=0.23)
    save(fig, STEMS[3])


def main():
    global REPLACE_DRAFT
    parser = argparse.ArgumentParser()
    parser.add_argument("--figure", type=int, choices=[1, 2, 3, 4], help="仅生成指定图")
    parser.add_argument("--replace-draft", action="store_true", help="仅用于尚未交付的本轮工作图；交付后须另获用户同意")
    args = parser.parse_args()
    REPLACE_DRAFT = args.replace_draft
    if REPLACE_DRAFT and args.figure is None:
        parser.error("工作图修复必须指定单张图，禁止默认覆盖全组")
    start = time.perf_counter()
    OUT.mkdir(exist_ok=True)
    selected = [args.figure - 1] if args.figure else list(range(4))
    for index in selected:
        for suffix in ["svg", "png"]:
            if (OUT / f"{STEMS[index]}.{suffix}").exists() and not REPLACE_DRAFT:
                raise FileExistsError("本讲图已存在，未经同意不覆盖")
    functions = [diode_led, rectifier, flyback, clamp_tradeoffs]
    for index in selected:
        functions[index]()
    print(f"runtime_seconds={time.perf_counter() - start:.3f}")
    print("LIMIT: illustrative topology/curves, no hardware operated")


if __name__ == "__main__":
    main()
