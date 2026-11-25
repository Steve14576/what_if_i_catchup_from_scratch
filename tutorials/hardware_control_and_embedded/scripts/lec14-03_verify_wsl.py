"""第14讲WSL对照：在Ubuntu的gcc上重跑同一批源文件，核对LP64与UBSan。

只用 /tmp 下的固定构建目录，运行后删除；不改Windows侧文件、不改项目。
规模纪律：一次WSL启动，目标<60秒；首次冷启动可能更久。
证据边界：WSL结果只代表该Linux目标；Windows侧数字仍由lec14-01核对。
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
SRC = COURSE / "scripts/lec14-01_c_basics"
BUILD = "/tmp/lec14_wsl_verify"
COUNT = 0


def check(condition, label):
    global COUNT
    COUNT += 1
    if not condition:
        raise AssertionError(label)


def wsl_path(path: Path) -> str:
    drive = path.drive.rstrip(":").lower()
    rest = path.as_posix().split(":", 1)[1]
    return f"/mnt/{drive}{rest}"


def run_script(script: str):
    return subprocess.run(
        ["wsl.exe", "-e", "bash", "-lc", script],
        capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=300,
    )


def section(output: str, name: str):
    head = f"==={name}==="
    start = output.index(head) + len(head)
    tail = f"==={name}_EXIT="
    end = output.index(tail, start)
    body = output[start:end].strip()
    exit_code = int(re.search(rf"==={name}_EXIT=(\d+)===", output).group(1))
    return body, exit_code


def main():
    sys.stdout.reconfigure(encoding="gbk", errors="backslashreplace")
    if not shutil.which("wsl"):
        raise FileNotFoundError("未找到wsl.exe，无法进行Linux对照")
    source = wsl_path(SRC)
    script = f'''set -u
D="{source}"
B="{BUILD}"
rm -rf "$B"; mkdir -p "$B"
echo "===TYPES==="
gcc -std=c11 -O0 -o "$B/types" "$D/lec14_types.c" && "$B/types"
echo "===TYPES_EXIT=$?==="
echo "===UBSAN==="
gcc -std=c11 -O0 -fsanitize=undefined -fno-sanitize-recover=all -o "$B/ub" "$D/lec14_ub_overflow.c" && "$B/ub" 2>&1
echo "===UBSAN_EXIT=$?==="
echo "===TRAP==="
gcc -std=c11 -O0 -ftrapv -o "$B/trap" "$D/lec14_ub_overflow.c" && "$B/trap" 2>&1
echo "===TRAP_EXIT=$?==="
echo "===CMP==="
gcc -std=c11 -O0 -o "$B/cmp" "$D/lec14_ub_compare.c" && "$B/cmp" 2>&1
echo "===CMP_EXIT=$?==="
rm -rf "$B"
'''
    start = time.perf_counter()
    result = run_script(script)
    if result.returncode != 0:
        raise RuntimeError(f"WSL脚本整体失败：{result.stderr[:400]}")

    types, types_exit = section(result.stdout, "TYPES")
    print("EXP1: same source on Ubuntu (LP64)")
    check(types_exit == 0, "types exits 0")
    for needle in ["sizeof(char)=1", "sizeof(short)=2", "sizeof(int)=4",
                   "sizeof(long)=8", "sizeof(long long)=8", "sizeof(void*)=8",
                   "sizeof(1)=4 sizeof(1L)=8",
                   "LONG_MAX=9223372036854775807",
                   "UINT16_MAX=65535", "INT16_MAX=32767"]:
        check(needle in types, f"LP64 fact: {needle}")
    # 与Windows侧逐项对照：只有long族变了，其余必须一致。
    windows = {"char": 1, "short": 2, "int": 4, "long long": 8, "void*": 8}
    for name, size in windows.items():
        check(f"sizeof({name})={size}" in types, f"unchanged width: {name}")
    check("sizeof(long)=4" not in types, "long is not 4 on LP64")
    print("  [OK] long=8, long long=8, pointer=8; int/short/char unchanged")

    ubsan, ubsan_exit = section(result.stdout, "UBSAN")
    print("EXP2: UBSan reports the overflow at runtime")
    check(ubsan_exit == 1, f"UBSan exit must be 1, got {ubsan_exit}")
    check("runtime error: signed integer overflow" in ubsan, "UBSan message prefix")
    check("2147483647 + 1 cannot be represented in type 'int'" in ubsan,
          "UBSan names the exact expression and type")
    check("lec14_ub_overflow.c:9:7" in ubsan, "UBSan reports source location")
    print("  [OK] exit=1; message names expression, type and source line")

    trap, trap_exit = section(result.stdout, "TRAP")
    print("EXP3: -ftrapv terminates differently on Linux")
    check(trap_exit == 134, f"-ftrapv must abort with 134, got {trap_exit}")
    check(trap == "" or "Aborted" in trap, "abort message may appear on stderr")
    print("  [OK] exit=134 (SIGABRT), not the Windows exit code 3")

    compare, compare_exit = section(result.stdout, "CMP")
    print("EXP4: the optimiser assumption is the same on Linux")
    check(compare_exit == 0 and compare == "greater", "compare still prints greater")
    print("  [OK] greater on both targets")

    print("COMPARE: Windows(LLP64) long=4, LONG_MAX=2147483647, -ftrapv exit=3")
    print("COMPARE: Ubuntu(LP64)  long=8, LONG_MAX=9223372036854775807, -ftrapv exit=134")
    print(f"[OK] checks={COUNT}; seconds={time.perf_counter()-start:.2f}")
    print("LIMIT: Linux target only; Windows numbers remain in lec14-01; no hardware")


if __name__ == "__main__":
    main()
