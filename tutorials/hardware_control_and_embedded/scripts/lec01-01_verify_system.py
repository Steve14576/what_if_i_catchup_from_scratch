"""第 01 讲接口表检查：只读数据、无外部依赖，目标 < 1 秒。

对应讲义：../01_系统全景与项目拆解.md 第 8 节。
所有数值都是为说明方法而设的教学假设值，不对应任何具体商品。
本脚本只检查讲义列出的四项可判定条件，不证明系统能工作。
"""

from __future__ import annotations

import sys
import time

# 教学假设数据：与讲义第 7 节的器件清单逐项一致。
POWER_RATED_A = 1.0
MOTOR_STALL_A = 1.2
MCU_WORKING_A = 0.12

ENCODER_HIGH_V = 5.0
ENCODER_LOW_V = 0.2
MCU_INPUT_ABS_MAX_V = 3.6
MCU_OUTPUT_HIGH_MIN_V = 2.9
DRIVER_INPUT_HIGH_MIN_V = 2.0
DRIVER_INPUT_ABS_MAX_V = 5.5

ENCODER_GROUND_CONNECTED = False
MCU_OUTPUT_MAX_V = 3.3


def report(name: str, status: str, detail: str) -> str:
    return f"[{status}] {name}: {detail}"


def check_current_budget() -> tuple[str, str]:
    peak = MOTOR_STALL_A + MCU_WORKING_A
    detail = (
        f"peak={peak:.2f} A (motor {MOTOR_STALL_A:.2f} + mcu {MCU_WORKING_A:.2f}), "
        f"rated={POWER_RATED_A:.2f} A, margin={POWER_RATED_A - peak:+.2f} A"
    )
    return ("FAIL" if peak > POWER_RATED_A else "OK"), detail


def check_encoder_upper_level() -> tuple[str, str]:
    detail = (
        f"encoder_high={ENCODER_HIGH_V:.2f} V, mcu_input_abs_max={MCU_INPUT_ABS_MAX_V:.2f} V, "
        f"excess={ENCODER_HIGH_V - MCU_INPUT_ABS_MAX_V:+.2f} V"
    )
    return ("FAIL" if ENCODER_HIGH_V > MCU_INPUT_ABS_MAX_V else "OK"), detail


def check_mcu_to_driver_level() -> tuple[str, str]:
    margin = MCU_OUTPUT_HIGH_MIN_V - DRIVER_INPUT_HIGH_MIN_V
    detail = (
        f"mcu_high_min={MCU_OUTPUT_HIGH_MIN_V:.2f} V, driver_high_min={DRIVER_INPUT_HIGH_MIN_V:.2f} V, "
        f"margin={margin:+.2f} V; driver_abs_max={DRIVER_INPUT_ABS_MAX_V:.2f} V, "
        f"mcu_max={MCU_OUTPUT_MAX_V:.2f} V"
    )
    return ("OK" if margin > 0 else "FAIL"), detail


def check_reference_ground() -> tuple[str, str]:
    if ENCODER_GROUND_CONNECTED:
        return "OK", "encoder ground connected; reference shared"
    return "UNKNOWN", "encoder ground not connected; return path missing, reading has no defined reference"


def main() -> int:
    start = time.perf_counter()
    print("=== Lecture 01 interface-table checks (teaching data, not a product) ===")
    checks = [
        ("current budget", check_current_budget, "expect FAIL: 1.32 A > 1.00 A"),
        ("encoder upper level", check_encoder_upper_level, "expect FAIL: 5.0 V > 3.6 V"),
        ("mcu to driver level", check_mcu_to_driver_level, "expect OK: margin +0.9 V"),
        ("reference ground", check_reference_ground, "expect UNKNOWN: ground missing"),
    ]
    counts = {"OK": 0, "FAIL": 0, "UNKNOWN": 0}
    for name, function, expectation in checks:
        status, detail = function()
        counts[status] += 1
        print(report(name, status, detail))
        print(f"    {expectation}")
    print(
        f"summary: OK={counts['OK']} FAIL={counts['FAIL']} UNKNOWN={counts['UNKNOWN']} "
        f"total={sum(counts.values())}"
    )
    print("interpretation: 2 conditions violated, 1 unverifiable, 1 passes")
    print("limit: this does not prove the system works; timing, noise and load are unchecked")
    print(f"runtime_seconds: {time.perf_counter() - start:.4f}")
    return 0 if counts == {"OK": 1, "FAIL": 2, "UNKNOWN": 1} else 1


if __name__ == "__main__":
    sys.exit(main())
