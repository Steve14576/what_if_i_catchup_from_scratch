"""第 02 讲图形：波形、有效值与采样。目标 < 8 秒。

对应讲义：../02_工程数量、单位、比率与波形.md
输出：../figures/lec02_fig1_waveforms.svg
      ../figures/lec02_fig2_rms.svg
      ../figures/lec02_fig3_sampling.svg
图内文字只用 ASCII，避免中文字体缺字形；SVG 字体转路径。
"""

from __future__ import annotations

import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

matplotlib.rcParams["svg.fonttype"] = "path"
matplotlib.rcParams["font.family"] = "DejaVu Sans"

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figures"
OUT.mkdir(exist_ok=True)

F = 1000.0          # 1 kHz
T = 1.0 / F
A = 5.0             # 5 V amplitude
DUTY = 0.3          # 30 percent


def sine(t: np.ndarray, amp: float = A) -> np.ndarray:
    return amp * np.sin(2 * np.pi * F * t)


def square(t: np.ndarray, amp: float = A) -> np.ndarray:
    return np.where(np.mod(t, T) < T / 2, amp, -amp)


def pulse(t: np.ndarray, amp: float = A, duty: float = DUTY) -> np.ndarray:
    return np.where(np.mod(t, T) < duty * T, amp, 0.0)


def step(t: np.ndarray, amp: float = A) -> np.ndarray:
    return np.where(t >= 0, amp, 0.0)


def fig1() -> None:
    t = np.linspace(0, 2 * T, 2000)
    fig, axes = plt.subplots(2, 2, figsize=(8.0, 5.2), sharex=True)
    panels = [
        ("Sine, peak 5 V", sine(t), "C0"),
        ("Square, +/-5 V", square(t), "C1"),
        ("Pulse 0/5 V, duty 30%", pulse(t), "C2"),
        ("Step 0 -> 5 V", step(t - T), "C3"),
    ]
    for ax, (title, y, color) in zip(axes.flat, panels):
        ax.plot(t * 1e3, y, color=color, lw=1.8)
        ax.grid(True, alpha=0.3)
        ax.set_title(title, fontsize=10)
        ax.set_ylim(-6, 6)
        ax.set_ylabel("V")
    for ax in axes[1]:
        ax.set_xlabel("time (ms)")
    fig.suptitle("Four basic waveforms, 1 kHz", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / "lec02_fig1_waveforms.svg")
    fig.savefig(OUT / "lec02_fig1_waveforms.png", dpi=150)
    plt.close(fig)


def fig2() -> None:
    t = np.linspace(0, 2 * T, 4000)
    y = pulse(t)
    mean = A * DUTY
    rms = A * np.sqrt(DUTY)
    fig, ax = plt.subplots(figsize=(8.0, 3.4))
    ax.plot(t * 1e3, y, color="C2", lw=1.8, label="pulse, 0/5 V, D=30%")
    ax.axhline(mean, color="C3", ls="--", lw=1.2, label=f"mean = {mean:.2f} V")
    ax.axhline(rms, color="C0", ls=":", lw=1.6, label=f"RMS = {rms:.2f} V")
    ax.set_xlabel("time (ms)")
    ax.set_ylabel("V")
    ax.set_ylim(-0.5, 5.5)
    ax.set_title("Mean and RMS are different quantities", fontsize=11)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="lower right", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "lec02_fig2_rms.svg")
    fig.savefig(OUT / "lec02_fig2_rms.png", dpi=150)
    plt.close(fig)


def fig3() -> None:
    t = np.linspace(0, 20 * T, 6000)
    truth = sine(t)
    fig, axes = plt.subplots(2, 1, figsize=(8.0, 4.8), sharex=True)
    for ax, fs, title in [
        (axes[0], 10000.0, "fs = 10 kHz: shape is visible"),
        (axes[1], 1200.0, "fs = 1.2 kHz: apparent 200 Hz"),
    ]:
        ts = np.arange(0, 20 * T, 1.0 / fs)
        ax.plot(t * 1e3, truth, color="0.75", lw=1.2, label="true 1 kHz")
        ax.plot(ts * 1e3, sine(ts), "o-", color="C1", ms=3, lw=1.0, label="samples")
        ax.set_title(title, fontsize=10)
        ax.set_ylabel("V")
        ax.grid(True, alpha=0.3)
        ax.legend(loc="upper right", fontsize=8)
    axes[1].set_xlabel("time (ms)")
    fig.suptitle("Same signal, two sampling rates", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / "lec02_fig3_sampling.svg")
    fig.savefig(OUT / "lec02_fig3_sampling.png", dpi=150)
    plt.close(fig)


def main() -> int:
    start = time.perf_counter()
    fig1()
    fig2()
    fig3()
    for name in ["lec02_fig1_waveforms.svg", "lec02_fig2_rms.svg", "lec02_fig3_sampling.svg"]:
        path = OUT / name
        print(f"[OK] {name}: {path.stat().st_size} bytes")
    print("expect: mean 1.50 V, RMS 2.74 V; alias 200 Hz at fs = 1.2 kHz")
    print("runtime_seconds:", round(time.perf_counter() - start, 3))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
