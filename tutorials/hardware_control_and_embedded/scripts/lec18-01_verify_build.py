"""第18讲：WSL gcc四阶段构建实测、符号与段核对、map文件、链接错误、
objcopy固件格式转换、w64devkit交叉编译PE对照。
--audit附加文档只读检查；--record首次保存输出，拒绝覆盖。
讲义：18_从源代码到固件：编译、链接与启动.md。
"""
from __future__ import annotations
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
SRC = COURSE / "scripts/lec18-01_c_build"
BUILD = SRC / "_build_lec18"
W64GCC = COURSE / "tools/w64devkit-2.11.0/bin/gcc.exe"
COUNT = 0
LOG = []


def check(condition, label):
    global COUNT
    COUNT += 1
    if not condition:
        raise AssertionError(label)


def linux_path(path):
    path = path.resolve()
    if os.name != "nt":
        return str(path)
    return "/mnt/" + path.drive[0].lower() + path.as_posix().split(":", 1)[1]


def run_wsl(arguments):
    command = ["env", "LC_ALL=C", *arguments]
    if os.name == "nt":
        wsl = shutil.which("wsl.exe")
        if not wsl:
            raise FileNotFoundError("需要WSL Ubuntu")
        command = [wsl, "--distribution", "Ubuntu", "--exec", *command]
    return subprocess.run(command, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=60)


def run_windows(arguments):
    return subprocess.run(arguments, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=60)


def runtime_checks():
    identity = run_wsl(["gcc", "--version"])
    check(identity.returncode == 0, "wsl gcc available")
    print(identity.stdout.splitlines()[0], flush=True)
    LOG.append(identity.stdout)
    BUILD.mkdir(exist_ok=True)
    stage = SRC / "build_stage.c"
    lp = linux_path(stage)
    lb = linux_path(BUILD)

    # 1. Four stages with distinct artifacts
    r = run_wsl(["gcc", "-std=c11", "-E", lp, "-o", f"{lb}/stage.i"])
    check(r.returncode == 0, f"preprocess: {r.stderr}")
    text = (BUILD / "stage.i").read_text(encoding="utf-8", errors="replace")
    check("#include" not in text, "no include directives remain")
    check(len(text.splitlines()) > 500, "stdio declarations expanded")
    check("extern int printf" in text or "printf" in text, "printf declared")
    r = run_wsl(["gcc", "-std=c11", "-O0", "-S", lp, "-o", f"{lb}/stage.s"])
    check(r.returncode == 0, f"assemble-source: {r.stderr}")
    text = (BUILD / "stage.s").read_text(encoding="utf-8", errors="replace")
    check(".globl" in text and "square" in text, "assembly text features")
    r = run_wsl(["gcc", "-std=c11", "-O0", "-c", lp, "-o", f"{lb}/stage.o"])
    check(r.returncode == 0, f"compile: {r.stderr}")
    r = run_wsl(["gcc", "-std=c11", "-O0", lp, "-o", f"{lb}/stage"])
    check(r.returncode == 0, f"link: {r.stderr}")
    r = run_wsl(["file", f"{lb}/stage.o", f"{lb}/stage"])
    check("relocatable" in r.stdout, "object is relocatable")
    check("pie executable" in r.stdout or "executable" in r.stdout, "linked is executable")
    LOG.append(f"FILE stages:\n{r.stdout}")
    r = run_wsl([f"{lb}/stage"])
    check(r.returncode == 0 and r.stdout.strip() == "L18 init=100 zero=1 limit=32 square=49",
          f"stage output: {r.stdout!r}")
    LOG.append(f"RUN stage: {r.stdout}")
    print("[OK] four stages produce four distinct artifacts", flush=True)

    # 2. Sections and symbols
    r = run_wsl(["readelf", "-h", f"{lb}/stage"])
    check("Advanced Micro Devices X86-64" in r.stdout, "machine is x86-64")
    entry = re.search(r"Entry point address:\s+0x([0-9a-f]+)", r.stdout)
    check(entry is not None and int(entry.group(1), 16) != 0, "entry nonzero")
    LOG.append(f"READELF header:\n{r.stdout}")
    r = run_wsl(["nm", f"{lb}/stage"])
    symbols = r.stdout
    check(re.search(r"\bT main\b", symbols) is not None, "main in text")
    check(re.search(r"\bT square\b", symbols) is not None, "square in text")
    check(re.search(r"\bD initialized\b", symbols) is not None, "initialized in data")
    check(re.search(r"\bB uninitialized\b", symbols) is not None, "uninitialized in bss")
    check(re.search(r"\bR limit\b", symbols) is not None, "const in rodata")
    check(re.search(r"\b_start\b", symbols) is not None, "crt0 _start present")
    LOG.append(f"NM:\n{symbols}")
    print("[OK] symbols resolve into text/data/bss/rodata", flush=True)

    # 3. Link map
    r = run_wsl(["gcc", "-std=c11", "-O0", "-Wl,-Map," + f"{lb}/stage.map", lp,
                 "-o", f"{lb}/stage_m"])
    check(r.returncode == 0, f"map link: {r.stderr}")
    text = (BUILD / "stage.map").read_text(encoding="utf-8", errors="replace")
    check(".text" in text and "main" in text and "_start" in text, "map lists sections and symbols")
    LOG.append("MAP: sections and symbols confirmed")
    print("[OK] link map records section allocation", flush=True)

    # 4. Multi-file link and run
    r = run_wsl(["gcc", "-std=c11", "-O0", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                 linux_path(SRC / "app.c"), linux_path(SRC / "sensor_lib.c"),
                 "-o", f"{lb}/app"])
    check(r.returncode == 0, f"multi-file: {r.stderr}")
    r = run_wsl([f"{lb}/app"])
    check(r.returncode == 0 and r.stdout.strip() == "scaled=16", f"app run: {r.stdout!r}")
    LOG.append(f"RUN app: {r.stdout}")
    print("[OK] two translation units link and run", flush=True)

    # 5. Link-time rejects
    r = run_wsl(["gcc", "-std=c11", linux_path(SRC / "duplicate_a.c"),
                 linux_path(SRC / "duplicate_b.c"), "-o", f"{lb}/dup"])
    check(r.returncode != 0 and "multiple definition" in r.stderr, "duplicate symbol rejected")
    LOG.append(f"REJECT duplicate:\n{r.stderr}")
    r = run_wsl(["gcc", "-std=c11", linux_path(SRC / "missing.c"), "-o", f"{lb}/miss"])
    check(r.returncode != 0 and "undefined reference" in r.stderr, "undefined reference rejected")
    LOG.append(f"REJECT undefined:\n{r.stderr}")
    r = run_wsl(["gcc", "-std=c11", linux_path(SRC / "sensor_lib.c"), "-o", f"{lb}/nomain"])
    check(r.returncode != 0 and "_start" in r.stderr and "main" in r.stderr,
          "no-main rejected inside crt0 _start")
    LOG.append(f"REJECT no-main (crt0 evidence):\n{r.stderr}")
    print("[OK] three link rejects recorded", flush=True)

    # 6. Firmware format conversion
    r = run_wsl(["objcopy", "-O", "binary", f"{lb}/stage", f"{lb}/stage.bin"])
    check(r.returncode == 0, "objcopy bin")
    r = run_wsl(["objcopy", "-O", "ihex", f"{lb}/stage", f"{lb}/stage.hex"])
    check(r.returncode == 0, "objcopy hex")
    hex_text = (BUILD / "stage.hex").read_text(encoding="utf-8", errors="replace")
    lines = [l for l in hex_text.splitlines() if l]
    check(all(line.startswith(":") for line in lines), "hex records start with colon")
    check(len(lines) > 1, "hex has multiple records")
    check(hex_text.strip().endswith(":00000001FF"), "hex ends with EOF record")
    bin_size = (BUILD / "stage.bin").stat().st_size
    check(bin_size > 0, "bin nonempty")
    check(bin_size < (BUILD / "stage").stat().st_size, "bin smaller than full ELF")
    LOG.append(f"HEX first/last: {lines[0]} ... {lines[-1]}; bin={bin_size} bytes")
    print("[OK] ELF converted to address-carrying HEX and bare BIN", flush=True)

    # 7. Cross compilation to Windows PE with w64devkit
    check(W64GCC.is_file(), "w64devkit gcc exists (frozen lecture-14 tool)")
    r = run_windows([str(W64GCC), "-std=c11", "-O0", "-c", str(stage),
                     "-o", str(BUILD / "stage_win.o")])
    check(r.returncode == 0, f"cross compile: {r.stderr}")
    LOG.append(f"CROSS compile (w64devkit): exit={r.returncode}\n{r.stderr}")
    r = run_wsl(["file", f"{lb}/stage_win.o", f"{lb}/stage.o"])
    check("MS Windows" in r.stdout or "PE" in r.stdout or "COFF" in r.stdout,
          "cross output is Windows object")
    check("ELF" in r.stdout, "host output is ELF")
    LOG.append(f"CROSS vs HOST:\n{r.stdout}")
    print("[OK] same source, two targets: PE object vs ELF object", flush=True)


def audit():
    text = (COURSE / "18_从源代码到固件：编译、链接与启动.md").read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走（脉络图）", 1)[0]
    for term in ["> **前置", "> **预计时间**", "> **一句话定位**", "> **本讲回答什么**",
                 "> **本讲目标（学完你能）**",
                 "> **目标达成 = 末尾\"掌握度自测\"全部打勾。**",
                 "> **怎么学这一讲**", "> **这一讲有真实验证**"]:
        check(term in opening, "reader contract bold fields")
    check("```text" in text.split("## 1 ")[0], "roadmap code block")
    check(len(re.findall(r"^## \d+ ", text, re.M)) == 9, "nine numbered system sections")
    check(len(re.findall(r"^下一站：", text, re.M)) == 10, "ten navigation slots")
    heads = re.findall(r"^\*\*Q18-(\d{2})：", text, re.M)
    check(heads == [f"{n:02d}" for n in range(1, 13)], "twelve exercise heads")
    check(text.count("**参考答案：**") == 17, "answers flat: 12 exercises + 5 homework")
    check("## 掌握度自测（行为化）" in text, "mastery section name")
    check(len(re.findall(r"^- \[ \]", text, re.M)) == 5, "five behavior targets")
    check("## 本讲小结" in text, "summary section name")
    for token in ["<details>", "\u201c", "\u201d", "待回填"]:
        check(token not in text, "format hygiene")
    check(not re.search(r"(?:^|[，。：\s])同上", text, re.M), "no abbreviated head")
    check(text.count("```") % 2 == 0, "paired fences")
    check(len(re.findall(r"<!-- snippet:(\w+) -->\s*```c", text)) == 3, "three tested snippets")
    sources = "\n".join((SRC / n).read_text(encoding="utf-8")
                        for n in ["build_stage.c", "sensor_lib.c", "app.c"])
    normalize = lambda s: "\n".join(line.strip() for line in s.strip().splitlines())
    for name, body in re.findall(r"<!-- snippet:(\w+) -->\s*```c\n(.*?)```", text, re.S):
        found = re.search(rf"// BEGIN:{name}\n(.*?)// END:{name}", sources, re.S)
        if found:
            check(normalize(found.group(1)) == normalize(body), f"literal code agrees: {name}")
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    check(len(images) == 4 and len(set(images)) == 4, "four distinct pictures")
    for image in images:
        check((COURSE / image).is_file(), "image exists")
    guide = (COURSE / "00_导览.md").read_text(encoding="utf-8-sig")
    plan = (COURSE / "PLAN.md").read_text(encoding="utf-8-sig")
    aa = (COURSE / "AA_一览.md").read_text(encoding="utf-8-sig")
    check(re.search(r"第17讲已按1\.1\.1新标准重写完成|状态：22/80", guide) is not None, "course progress")
    check(re.search(r"\| 18 \| 从源代码到固件.*\| 已写 \|", plan) is not None, "outline progress")
    check(plan.count("### 4.18 第 18 讲") == 1, "one existing cognitive chain")
    for term in ["向量表", "链接脚本", "交叉编译", "启动文件", "重定位"]:
        check(term in aa, "dictionary support")
    for term in ["readelf", "objcopy", "_start", "ELF", "HEX", "BIN", "交叉编译",
                 "未上板", "w64devkit", "map"]:
        check(term in text, "specific boundary")
    check(hashlib.sha256((COURSE / "sources/lec15/n1570.pdf").read_bytes()).hexdigest() ==
          "208969fec021e4f4ce87a1873765298c73e7bbb5209b1c5868967c7adfc8492e",
          "standard source untouched")
    print("[OK] document: structure, snippets, images and 3 course files", flush=True)


def main():
    if os.name == "nt":
        sys.stdout.reconfigure(encoding="gbk", errors="backslashreplace", line_buffering=True)
    p = argparse.ArgumentParser()
    p.add_argument("--audit", action="store_true")
    p.add_argument("--doc-only", action="store_true", help="不编译运行，仅只读核文档")
    p.add_argument("--record", action="store_true", help="首次保存输出，拒绝覆盖")
    args = p.parse_args()
    record = COURSE / "sources/lec18/run_results.txt"
    if args.record and record.exists():
        raise FileExistsError("原始记录已存在，拒绝覆盖")
    start = time.perf_counter()
    if not args.doc_only:
        runtime_checks()
    runtime = COUNT
    if args.audit or args.doc_only:
        audit()
    if args.record:
        record.parent.mkdir(parents=True, exist_ok=True)
        with record.open("x", encoding="utf-8") as f:
            f.write("\n".join(LOG))
    print(f"[OK] run_checks={runtime}; document_checks={COUNT - runtime}; "
          f"total={COUNT}; seconds={time.perf_counter() - start:.2f}")
    print("LIMIT: host ELF/PE evidence, not MCU vector table or linker script; "
          "generated files stay in _build_lec18 pending cleanup")


if __name__ == "__main__":
    main()
