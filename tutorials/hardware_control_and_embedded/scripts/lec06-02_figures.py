"""第 06 讲拓扑与响应图，目标 < 8 秒。

对应讲义：../06_暂态、频率响应与基础滤波.md，第 1、2、7、9 节。
生成 lec06_fig1_topologies、fig2_transients、fig3_bode、fig4_scenarios 的 SVG/PNG。
只使用本讲教学模型；拓扑按元件端子和导线连接核对，并用缺线负例测试。
不重跑、不改写其他讲次。图片已存在时默认停止，防止覆盖冻结结果。
"""
from __future__ import annotations

import math
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "svg.fonttype": "path", "axes.unicode_minus": False})
COURSE = Path(__file__).resolve().parents[1]
OUT = COURSE / "figures"
STEMS = ["lec06_fig1_topologies", "lec06_fig2_transients", "lec06_fig3_bode", "lec06_fig4_scenarios"]


class Circuit:
    """画元件的端子与导线，同时保留电气连通检查数据。"""
    def __init__(self, ax):
        self.ax = ax
        self.wires = []
        self.parts = []

    def wire(self, a, b):
        self.wires.append((a, b))
        self.ax.plot([a[0], b[0]], [a[1], b[1]], color="#25313c", lw=1.6)

    def resistor(self, label, a, b):
        self.parts.append((label, a, b))
        if a[1] == b[1]:
            xmid, y = (a[0] + b[0]) / 2, a[1]
            self.wire(a, (xmid - 0.30, y))
            self.wire((xmid + 0.30, y), b)
            self.ax.add_patch(Rectangle((xmid - 0.30, y - 0.16), 0.60, 0.32,
                                        fill=False, edgecolor="#25313c", lw=1.6))
            self.ax.text(xmid, y + 0.30, label, ha="center")
        else:
            x, ymid = a[0], (a[1] + b[1]) / 2
            self.wire(a, (x, ymid + 0.30))
            self.wire((x, ymid - 0.30), b)
            self.ax.add_patch(Rectangle((x - 0.16, ymid - 0.30), 0.32, 0.60,
                                        fill=False, edgecolor="#25313c", lw=1.6))
            self.ax.text(x + 0.27, ymid, label, va="center")

    def capacitor(self, label, a, b):
        self.parts.append((label, a, b))
        if a[1] == b[1]:
            xmid, y = (a[0] + b[0]) / 2, a[1]
            self.wire(a, (xmid - 0.09, y))
            self.wire((xmid + 0.09, y), b)
            for x in [xmid - 0.09, xmid + 0.09]:
                self.ax.plot([x, x], [y - 0.25, y + 0.25], color="#25313c", lw=1.8)
            self.ax.text(xmid, y + 0.38, label, ha="center")
        else:
            x, ymid = a[0], (a[1] + b[1]) / 2
            self.wire(a, (x, ymid + 0.09))
            self.wire((x, ymid - 0.09), b)
            for y in [ymid - 0.09, ymid + 0.09]:
                self.ax.plot([x - 0.25, x + 0.25], [y, y], color="#25313c", lw=1.8)
            self.ax.text(x + 0.35, ymid, label, va="center")

    def ground(self, a):
        # 这是电路参考符号，不表示仪器保护地。
        x, y = a
        self.ax.plot([x, x], [y, y - 0.13], color="#25313c", lw=1.6)
        for index, half in enumerate([0.23, 0.15, 0.07]):
            yy = y - 0.13 - index * 0.07
            self.ax.plot([x - half, x + half], [yy, yy], color="#25313c", lw=1.6)
        self.ax.text(x, y - 0.53, "GND", ha="center", fontsize=8)

    def node(self, a):
        self.ax.plot(*a, "o", color="#25313c", ms=4)

    def validate(self, roles, expected, wires=None):
        segments = self.wires if wires is None else wires
        points = set(roles.values())
        for a, b in segments:
            points.update([a, b])
        for _, a, b in self.parts:
            points.update([a, b])
        parent = {p: p for p in points}

        def root(p):
            while parent[p] != p:
                parent[p] = parent[parent[p]]
                p = parent[p]
            return p

        def union(a, b):
            parent[root(a)] = root(b)

        def on_segment(p, a, b):
            if abs(a[0] - b[0]) < 1e-12:
                return abs(p[0] - a[0]) < 1e-12 and min(a[1], b[1]) - 1e-12 <= p[1] <= max(a[1], b[1]) + 1e-12
            if abs(a[1] - b[1]) < 1e-12:
                return abs(p[1] - a[1]) < 1e-12 and min(a[0], b[0]) - 1e-12 <= p[0] <= max(a[0], b[0]) + 1e-12
            raise AssertionError("这里只使用水平、垂直导线")

        for a, b in segments:
            for p in points:
                if on_segment(p, a, b):
                    union(a, p)
        # 每个命名节点不能被一根误画导线短接到另一个节点。
        role_roots = [root(p) for p in roles.values()]
        assert len(set(role_roots)) == len(role_roots), "命名节点被导线旁路短接"
        for label, a, b in self.parts:
            first, second = expected[label]
            assert root(a) == root(roles[first]), f"{label} 首端未接到 {first}"
            assert root(b) == root(roles[second]), f"{label} 末端未接到 {second}"
            assert root(a) != root(b), f"{label} 被导线直接旁路"


def base_panel(ax, title):
    ax.set_title(title, fontsize=10)
    ax.set_xlim(-0.5, 5.45)
    ax.set_ylim(-0.75, 3.25)
    ax.set_aspect("equal")
    ax.axis("off")


def lowpass_panel(ax, loaded=False):
    c = Circuit(ax)
    inp, out, ref = (0, 2.6), (2.4, 2.6), (0, 0)
    c.wire(inp, (0.7, 2.6))
    c.resistor("R", (0.7, 2.6), (1.7, 2.6))
    c.wire((1.7, 2.6), out)
    critical = (out, (2.4, 1.95))
    c.wire(*critical)
    c.capacitor("C", (2.4, 1.95), (2.4, 0.6))
    c.wire((2.4, 0.6), (2.4, 0))
    c.wire(ref, (2.4, 0))
    c.wire(out, (4.3, 2.6))
    roles = {"IN": inp, "OUT": out, "REF": ref}
    expected = {"R": ("IN", "OUT"), "C": ("OUT", "REF")}
    if loaded:
        c.wire((4.3, 2.6), (4.3, 2.1))
        c.resistor("RL", (4.3, 2.1), (4.3, 0.6))
        c.wire((4.3, 0.6), (4.3, 0))
        c.wire((2.4, 0), (4.3, 0))
        expected["RL"] = ("OUT", "REF")
    c.node(out)
    c.ground((1.2, 0))
    ax.text(-0.12, 2.93, "Vin", fontsize=9)
    ax.text(3.55, 2.87, "Vout", fontsize=9)
    c.validate(roles, expected)
    if not loaded:
        try:
            c.validate(roles, expected, [wire for wire in c.wires if wire != critical])
        except AssertionError:
            print("[OK] topology negative case: missing capacitor connection detected")
        else:
            raise AssertionError("缺线负例未被识别")


def highpass_panel(ax):
    c = Circuit(ax)
    inp, out, ref = (0, 2.6), (2.4, 2.6), (0, 0)
    c.wire(inp, (0.7, 2.6))
    c.capacitor("C", (0.7, 2.6), (1.7, 2.6))
    c.wire((1.7, 2.6), out)
    c.wire(out, (2.4, 2.1))
    c.resistor("R", (2.4, 2.1), (2.4, 0.6))
    c.wire((2.4, 0.6), (2.4, 0))
    c.wire(ref, (2.4, 0))
    c.wire(out, (4.3, 2.6))
    c.node(out)
    c.ground((1.2, 0))
    ax.text(-0.12, 2.93, "Vin", fontsize=9)
    ax.text(3.55, 2.87, "Vout", fontsize=9)
    c.validate({"IN": inp, "OUT": out, "REF": ref}, {"C": ("IN", "OUT"), "R": ("OUT", "REF")})


def cascade_panel(ax):
    c = Circuit(ax)
    inp, v1, v2, ref = (0, 2.6), (1.8, 2.6), (4.0, 2.6), (0, 0)
    c.wire(inp, (0.3, 2.6))
    c.resistor("R1", (0.3, 2.6), (1.3, 2.6))
    c.wire((1.3, 2.6), v1)
    c.wire(v1, (2.4, 2.6))
    c.resistor("R2", (2.4, 2.6), (3.4, 2.6))
    c.wire((3.4, 2.6), v2)
    for label, x in [("C1", 1.8), ("C2", 4.0)]:
        c.wire((x, 2.6), (x, 1.95))
        c.capacitor(label, (x, 1.95), (x, 0.6))
        c.wire((x, 0.6), (x, 0))
        c.node((x, 2.6))
    c.wire(ref, (4.0, 0))
    c.wire(v2, (5.0, 2.6))
    c.ground((1.0, 0))
    ax.text(-0.1, 2.93, "Vin", fontsize=9)
    ax.text(1.8, 2.93, "v1", ha="center")
    ax.text(4.0, 2.93, "v2", ha="center")
    c.validate({"IN": inp, "V1": v1, "V2": v2, "REF": ref},
               {"R1": ("IN", "V1"), "R2": ("V1", "V2"), "C1": ("V1", "REF"), "C2": ("V2", "REF")})


def save(fig, stem):
    fig.tight_layout()
    for suffix in ["svg", "png"]:
        path = OUT / f"{stem}.{suffix}"
        if path.exists():
            raise FileExistsError(f"已有结果不覆盖：{path}")
        fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"[OK] {stem}: SVG/PNG generated")


def topologies():
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.0))
    for ax, title in zip(axes.flat, ["Low-pass: R series, C to reference", "High-pass: C series, R to reference",
                                  "Low-pass with an output load", "Two RC stages directly connected"]):
        base_panel(ax, title)
    lowpass_panel(axes[0, 0])
    highpass_panel(axes[0, 1])
    lowpass_panel(axes[1, 0], loaded=True)
    cascade_panel(axes[1, 1])
    fig.suptitle("Teaching topologies: all output voltages relative to GND", fontsize=12)
    save(fig, STEMS[0])


def transients():
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    x = np.linspace(0, 5, 800)
    axes[0].plot(x, 3.3 * (1 - np.exp(-x)), label="charge: initial 0 V")
    axes[0].plot(x, 3.3 - 2.3 * np.exp(-x), label="charge: initial 1 V")
    axes[0].plot(x, 3.3 * np.exp(-x), label="discharge: initial 3.3 V")
    axes[0].axhline(3.3, color="0.5", ls=":")
    axes[0].set(xlabel="t / tau  (tau = 10 ms)", ylabel="capacitor voltage (V)", title="RC: initial voltage changes the result")
    axes[0].legend(fontsize=8, loc="center right")
    axes[1].plot(x, 0.6 * (1 - np.exp(-x)), color="C0", label="coil current (A)")
    axes[1].set(xlabel="t / tau  (tau = 2 ms)", ylabel="current (A)", title="RL: 6 V, 10 ohm, 20 mH")
    other = axes[1].twinx()
    other.plot(x, 6 * np.exp(-x), color="C2", ls="--", label="inductor voltage (V)")
    other.set_ylabel("inductor voltage (V)", color="C2")
    handles1, labels1 = axes[1].get_legend_handles_labels()
    handles2, labels2 = other.get_legend_handles_labels()
    axes[1].legend(handles1 + handles2, labels1 + labels2, loc="center right", fontsize=8)
    for ax in axes:
        ax.grid(alpha=0.25)
        ax.axvline(1, color="0.6", ls=":")
    save(fig, STEMS[1])


def bode():
    x = np.logspace(-2, 2, 800)
    lp = 1 / np.sqrt(1 + x * x)
    hp = x * lp
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 6), sharex=True)
    axes[0].semilogx(x, 20 * np.log10(lp), label="LP")
    axes[0].semilogx(x, 20 * np.log10(hp), label="HP")
    axes[0].axhline(-3.0103, color="0.55", ls="--", label="cutoff: -3.01 dB")
    axes[0].set(ylabel="amplitude gain (dB)", title="First-order RC: magnitude and phase")
    axes[0].legend(fontsize=8)
    axes[1].semilogx(x, -np.degrees(np.arctan(x)), label="LP phase")
    axes[1].semilogx(x, 90 - np.degrees(np.arctan(x)), label="HP phase")
    axes[1].set(xlabel="frequency ratio f / fc", ylabel="phase (degrees)")
    axes[1].legend(fontsize=8)
    for ax in axes:
        ax.axvline(1, color="0.55", ls=":")
        ax.grid(which="both", alpha=0.25)
        ax.set_xticks([0.01, 0.1, 1, 10, 100])
        ax.set_xticklabels(["0.01", "0.1", "1", "10", "100"])
    save(fig, STEMS[2])


def scenarios():
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.0))
    # 正弦稳态滤波：明确不画暂态叠加。
    t = np.linspace(0, 0.6, 30000)
    tau = 0.0039
    useful = 1.65 + 0.8 * np.sin(2 * math.pi * 5 * t)
    input_signal = useful + 0.1 * np.sin(2 * math.pi * 1000 * t)
    output = np.full_like(t, 1.65)
    for amp, frequency in [(0.8, 5), (0.1, 1000)]:
        ratio = 2 * math.pi * frequency * tau
        output += amp / math.sqrt(1 + ratio * ratio) * np.sin(2 * math.pi * frequency * t - math.atan(ratio))
    ax = axes[0, 0]
    ax.plot(t * 1000, input_signal, color="0.75", lw=0.6, label="input: 5 Hz + 1 kHz")
    ax.plot(t * 1000, output, lw=1.5, label="LP: tau=3.9 ms")
    ax.set(title="Sensor: wanted slow signal, unwanted fast signal", xlabel="time (ms)", ylabel="voltage (V)")
    ax.legend(fontsize=8, loc="upper right")
    # 周期稳态的每段充放电，不用任意正弦替代真实纹波。
    voltage, frequency, duty, tau = 3.3, 20000, 0.3, 0.001
    period = 1 / frequency
    alpha, beta = math.exp(-duty * period / tau), math.exp(-(1 - duty) * period / tau)
    maximum = voltage * (1 - alpha) / (1 - alpha * beta)
    minimum = beta * maximum
    t = np.linspace(0, 4 * period, 2400)
    phase = np.mod(t, period)
    trace = np.where(phase <= duty * period,
                     voltage + (minimum - voltage) * np.exp(-phase / tau),
                     maximum * np.exp(-(phase - duty * period) / tau))
    ax = axes[0, 1]
    ax.plot(t * 1e6, trace, label="RC output, tau=1 ms")
    ax.axhline(0.99, color="C3", ls="--", label="mean = 0.99 V")
    ax.set(title="PWM 20 kHz, D=30%: ripple remains", xlabel="time (us)", ylabel="output voltage (V)")
    ax.legend(fontsize=8, loc="upper right")
    # 单个高脉冲与持续高，使用同一个 RC。
    t = np.linspace(0, 0.030, 1200)
    tau, length = 0.01, 0.001
    peak = 3.3 * (1 - math.exp(-length / tau))
    single = np.where(t <= length, 3.3 * (1 - np.exp(-t / tau)), peak * np.exp(-(t - length) / tau))
    ax = axes[1, 0]
    ax.plot(t * 1000, single, label="one 1 ms high pulse")
    ax.plot(t * 1000, 3.3 * (1 - np.exp(-t / tau)), label="sustained high")
    ax.axhline(2, color="C3", ls="--", label="threshold 2 V")
    ax.set(title="Pulse rejection is not complete debouncing", xlabel="time (ms)", ylabel="output voltage (V)")
    ax.legend(fontsize=8, loc="center right")
    # 高通去除偏置，画的是稳态，不隐藏负电压。
    t = np.linspace(0, 0.1, 1200)
    ratio = math.pi
    phase = math.pi / 2 - math.atan(ratio)
    output = 0.2 * ratio / math.sqrt(1 + ratio * ratio) * np.sin(2 * math.pi * 50 * t + phase)
    ax = axes[1, 1]
    ax.plot(t * 1000, 2 + 0.2 * np.sin(2 * math.pi * 50 * t), color="0.6", label="input: 2 V + 50 Hz")
    ax.plot(t * 1000, output, label="HP output: may be negative")
    ax.axhline(0, color="0.3", lw=0.8)
    ax.set(title="High-pass removes DC, not voltage-range limits", xlabel="time (ms)", ylabel="voltage (V)")
    ax.legend(fontsize=8, loc="center right")
    for ax in axes.flat:
        ax.grid(alpha=0.25)
    save(fig, STEMS[3])


def main():
    start = time.perf_counter()
    OUT.mkdir(exist_ok=True)
    for stem in STEMS:
        for suffix in ["png", "svg"]:
            if (OUT / f"{stem}.{suffix}").exists():
                raise FileExistsError("本讲图形已存在，不覆盖性重跑")
    topologies()
    transients()
    bode()
    scenarios()
    print(f"runtime_seconds={time.perf_counter() - start:.3f}")
    print("LIMIT: teaching diagrams and analytic curves, not physical measurements")


if __name__ == "__main__":
    main()
