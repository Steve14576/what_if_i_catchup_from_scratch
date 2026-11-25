"""第14讲C示例核对：编译五个源文件、运行六次、逐行对照预期。

规模纪律：目标<20秒（本机实测约3秒）；构建目录运行后删除。
工具：课程内tools/w64devkit-2.11.0的GCC，不安装系统程序、不改PATH。
证据边界：x86_64-w64-mingw32的结果不代表AVR/STM32；--audit只读核文档结构。
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
SRC = COURSE / "scripts/lec14-01_c_basics"
BUILD = COURSE / "scripts/.lec14_build"
GCC = COURSE / "tools/w64devkit-2.11.0/bin/gcc.exe"
COUNT = 0


def check(condition, label):
    global COUNT
    COUNT += 1
    if not condition:
        raise AssertionError(label)


def expect(text, needle, label):
    check(needle in text, f"{label}: expected {needle!r} in output")


def compile_one(source, exe, flags=("-O0", "-Wall", "-Wextra", "-pedantic")):
    if not GCC.is_file():
        raise FileNotFoundError("缺少便携GCC，请先运行scripts/lec14-00_fetch_toolchain.py")
    BUILD.mkdir(exist_ok=True)
    command = [str(GCC), "-std=c11", *flags, "-o", str(BUILD / exe), str(SRC / source)]
    result = subprocess.run(command, capture_output=True, text=True, timeout=120)
    check(result.returncode == 0, f"compile {source}: {(result.stderr or result.stdout)[:400]}")
    return result.stderr


def run(exe):
    result = subprocess.run([str(BUILD / exe)], capture_output=True, text=True, timeout=60)
    return result.returncode, result.stdout


def check_types():
    print("EXP1: sizes, ranges, bases, division, floating point")
    compile_one("lec14_types.c", "types.exe")
    code, out = run("types.exe")
    check(code == 0, "types exit code")
    for needle in ["sizeof(char)=1", "sizeof(short)=2", "sizeof(int)=4",
                   "sizeof(long long)=8", "sizeof(double)=8",
                   "CHAR_BIT=8", "INT_MAX=2147483647 INT_MIN=-2147483648",
                   "UINT_MAX=4294967295", "SHRT_MAX=32767 SHRT_MIN=-32768",
                   "INT8_MAX=127 INT16_MAX=32767",
                   "sizeof(int16_t)=2 sizeof(int32_t)=4",
                   "decimal=34179 hex=0x8583 octal=0102603",
                   "7/2=3 7%2=1", "-7/2=-3 -7%2=-1", "1/2=0 1.0/2=0.5",
                   "0.1+0.2 == 0.3 ? 0",
                   "sizeof(1)=4", "sizeof(1.0)=8"]:
        expect(out, needle, "types")
    # long宽度随平台变：这台Windows是4字节，不能推广。
    expect(out, "sizeof(long)=4", "types/platform")
    print("  [OK] 19 output facts; long=4 on this LLP64 target (not a standard guarantee)")


def check_bits():
    print("EXP2: field extraction, clear+set, signed result")
    compile_one("lec14_bits.c", "bits.exe")
    code, out = run("bits.exe")
    check(code == 0, "bits exit code")
    for needle in ["config=0x8583 (34179)", "MUX=0 PGA=2 MODE=1 DR=4",
                   "target=0xC183", "MUX=4 PGA=0 MODE=1 DR=4",
                   "old MUX=4, OR with 3 -> 0xF583 MUX=7",
                   "0xFFFF->-1 0x8000->-32768 0x7FFF->32767",
                   "raw=32767 at +/-6.144V -> 6.143813 V",
                   "int8_t -1 -> unsigned byte 0xFF, widened int -1",
                   "1u<<31=0x80000000", "(1u<<4)|(1u<<0)=0x11"]:
        expect(out, needle, "bits")
    # 逐位独立复算：0x8583取MUX/PGA/MODE/DR，再由目标字段重建。
    config = 0x8583
    fields = {"MUX": (0x7000, 12), "PGA": (0x0E00, 9),
              "MODE": (0x0100, 8), "DR": (0x00E0, 5)}
    values = {k: (config & m) >> s for k, (m, s) in fields.items()}
    check(values == {"MUX": 0, "PGA": 2, "MODE": 1, "DR": 4}, "independent field decode")
    rebuilt = config
    for name, value in (("MUX", 4), ("PGA", 0), ("DR", 4)):
        mask, shift = fields[name]
        rebuilt = (rebuilt & ~mask) | (value << shift)
    check(rebuilt == 0xC183, "independent clear-then-set reproduces 0xC183")
    # 括号必须显式：C里&低于==，这里也按同样语义写清楚。
    old_mux4 = (0x8583 & ~0x7000) | (4 << 12)   # 先把MUX设成4，和源文件一致
    wrong = old_mux4 | (3 << 12)                  # 只OR不清，3叠加到4上
    check(((wrong & 0x7000) >> 12) == 7, "OR without clear gives MUX=7")
    check((wrong & 0x8FFF) == (old_mux4 & 0x8FFF), "OR touches only MUX bits")
    check((0xFFFF - 0x10000) == -1, "0xFFFF as signed16 is -1")
    check(abs(0x7FFF * 6.144 / 32768.0 - 6.143813) < 5e-7, "scaling matches printed 6.143813")
    print("  [OK] 10 output facts plus 4 independent bit checks")


def check_promote():
    print("EXP3: promotion, conversions, logical vs bitwise, precedence")
    warnings = compile_one("lec14_promote.c", "promote.exe")
    code, out = run("promote.exe")
    check(code == 0, "promote exit code")
    for needle in ["a+b as int=300, stored back into uint8_t=44",
                   "-1 < 1   -> 1", "-1 < 1u  -> 0",
                   "0x0F && 0xF0 = 1", "0x0F &  0xF0 = 0x00",
                   "!0 = 1, !5 = 0",
                   "flags & mask == mask   -> 0",
                   "(flags & mask) == mask -> 1",
                   "sizeof('A')=4 sizeof(char)=1"]:
        expect(out, needle, "promote")
    # 三种警告正是正文要讲的三个坑；缺一条就说明源码或选项被改过。
    for warning in ["-Wsign-compare", "-Wtautological-compare", "-Wparentheses"]:
        check(warning in warnings, f"expected compiler warning {warning}")
    check(200 + 100 == 300 and (200 + 100) % 256 == 44, "promotion then narrowing arithmetic")
    # C把-1转换成unsigned后比较；Python没有无符号类型，直接核C的掩码结果。
    check((0xFFFFFFFF < 1) == False, "C unsigned comparison 4294967295<1 is false")
    check((0x04 & (0x04 == 0x04)) == 0, "C precedence: & lower than ==, result 0")
    check((0x04 & 0x04) == 0x04, "parenthesised comparison equals mask")
    print("  [OK] 9 output facts, 3 required warnings, 4 independent checks")


def check_undefined():
    print("EXP4: signed overflow is undefined, shown three ways")
    compile_one("lec14_ub_overflow.c", "ub_plain.exe", flags=("-O0",))
    plain_code, plain_out = run("ub_plain.exe")
    check(plain_code == 0 and plain_out.strip() == "-2147483648",
          "plain build looks like wraparound")
    compile_one("lec14_ub_overflow.c", "ub_trap.exe", flags=("-O0", "-ftrapv"))
    trap_code, _ = run("ub_trap.exe")
    check(trap_code == 3, f"-ftrapv must abort with exit 3, got {trap_code}")
    compile_one("lec14_ub_compare.c", "cmp_o0.exe", flags=("-O0",))
    compile_one("lec14_ub_compare.c", "cmp_o2.exe", flags=("-O2",))
    code0, out0 = run("cmp_o0.exe")
    code2, out2 = run("cmp_o2.exe")
    check(code0 == 0 and code2 == 0, "compare builds exit normally")
    # 实测：两个优化等级都输出greater，因为前端折叠；据实记录，不伪造差异。
    check(out0.strip() == "greater" and out2.strip() == "greater",
          "both optimisation levels print greater on this compiler")
    check(2147483647 + 1 - 4294967296 == -2147483648, "wraparound arithmetic is not the C rule")
    print("  [OK] plain=-2147483648 exit0; -ftrapv exit3; O0/O2 both 'greater'")


def audit():
    text = (COURSE / "14_C类型、数制、表达式与位操作.md").read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走", 1)[0]
    for token in ["前置", "预计时间", "一句话定位", "本讲回答什么", "本讲目标",
                  "目标达成", "怎么学这一讲", "真实验证"]:
        check(token in opening, "opening contract slot")
    check(len(re.findall(r"^## \d+\. ", text, re.M)) == 10, "ten system sections")
    check(len(re.findall(r"^下一站：", text, re.M)) == 10, "ten next stops")
    check(len(re.findall(r"^\*\*Q14-\d{2}：", text, re.M)) == 12, "twelve exercises")
    check(text.count("**参考答案：**") == 12, "twelve flat answers")
    check(len(re.findall(r"^- \[ \]", text, re.M)) == 5, "five behaviour checks")
    check(text.count("```") % 2 == 0, "balanced code fences")
    for forbidden in ["<details>", "待回填", "“", "”"]:
        check(forbidden not in text, "format hygiene")
    check(re.search(r"(?:^|[，。：\s])同上", text, re.M) is None, "no abbreviated exercise head")
    for phrase in ["0x8583", "0xC183", "-ftrapv", "trap_exit=3", "未上板", "w64devkit"]:
        check(phrase in text, f"specific evidence stated: {phrase}")
    for phrase in ["WSL", "UBSan", "134", "9223372036854775807", "lec14-03_verify_wsl.py"]:
        check(phrase in text, f"cross-platform evidence stated: {phrase}")
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    check(len(images) == 2, "two explanatory figures")
    for path in images:
        check((COURSE / path).is_file(), "referenced figure exists")
    for source in ["lec14_types.c", "lec14_bits.c", "lec14_promote.c",
                   "lec14_ub_overflow.c", "lec14_ub_compare.c"]:
        check(source in text, f"source file named: {source}")
    guide = (COURSE / "00_导览.md").read_text(encoding="utf-8-sig")
    check("状态：14/80" in guide, "guide progress")
    plan = (COURSE / "PLAN.md").read_text(encoding="utf-8-sig")
    check("### 4.14 第 14 讲" in plan and plan.count("### 4.14 第 14 讲") == 1,
          "single cognitive chain")
    aa = (COURSE / "AA_一览.md").read_text(encoding="utf-8-sig")
    for token in ["整型提升", "补码", "位掩码"]:
        check(token in aa, f"dictionary entry: {token}")
    check((COURSE / "scripts/lec14-03_verify_wsl.py").is_file(), "WSL cross-check script exists")
    print("AUDIT: contract, 10 sections, 12 exercises, 2 figures, 5 sources, 3 files synced")


def main():
    sys.stdout.reconfigure(encoding="gbk", errors="backslashreplace")
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", action="store_true", help="只读核正文与同步")
    parser.add_argument("--keep-build", action="store_true", help="保留构建目录供人工检查")
    args = parser.parse_args()
    start = time.perf_counter()
    try:
        check_types()
        check_bits()
        check_promote()
        check_undefined()
    finally:
        if not args.keep_build:
            shutil.rmtree(BUILD, ignore_errors=True)
    if args.audit:
        audit()
    print(f"[OK] checks={COUNT}; seconds={time.perf_counter()-start:.2f}")
    print("LIMIT: PC(mingw) results only; no AVR/STM32 compile, no hardware; old scripts not run")


if __name__ == "__main__":
    main()
