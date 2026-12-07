"""第20讲：微控制器内部结构的宿主对照实测。
段错误观察、寄存器操作形态模拟、/proc地址空间分段、编译拒绝。
--audit附加文档只读检查；--record首次保存，拒绝覆盖。
讲义：20_微控制器内部：处理器、存储器、总线与寄存器.md。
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
SRC = COURSE / "scripts/lec20-01_c_mcu"
BUILD = SRC / "_build_lec20"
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


def runtime_checks():
    identity = run_wsl(["gcc", "--version"])
    check(identity.returncode == 0, "gcc available")
    print(identity.stdout.splitlines()[0], flush=True)
    LOG.append(identity.stdout)
    BUILD.mkdir(exist_ok=True)
    lp = linux_path(SRC)
    lb = linux_path(BUILD)

    # 1. Register-operation shape simulation (sequential hardware stand-in)
    exe = linux_path(BUILD / "reg_sim")
    r = run_wsl(["gcc", "-std=c11", "-O0", "-g", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                 f"{lp}/reg_sim.c", "-o", exe])
    check(r.returncode == 0, f"reg_sim compile: {r.stderr}")
    LOG.append(f"COMPILE reg_sim: {r.stderr}")
    r = run_wsl([exe])
    check(r.returncode == 0, f"reg_sim run: {r.stderr}")
    check("status=0x0 (waiting)" in r.stdout, "status before hardware action")
    check("data=0xABC status=0x1" in r.stdout, "data and ready flag after action")
    LOG.append(f"RUN reg_sim:\n{r.stdout}{r.stderr}")
    print("[OK] register operation shape simulated and verified", flush=True)

    # 2. Invalid address access -> SIGSEGV observed
    exe = linux_path(BUILD / "segv_demo")
    r = run_wsl(["gcc", "-std=c11", "-O0", "-Wall", "-Wextra", "-Werror",
                 f"{lp}/segv_demo.c", "-o", exe])
    check(r.returncode == 0, f"segv compile: {r.stderr}")
    r = run_wsl([exe])
    check(r.returncode != 0, "invalid access exits nonzero")
    combined = r.stdout + r.stderr
    check("Segmentation fault" in combined or r.returncode in (139, -11, 11),
          f"SIGSEGV observed, exit={r.returncode}")
    LOG.append(f"RUN segv: exit={r.returncode}\n{r.stdout}{r.stderr}")
    print(f"[OK] reading unmapped address 0x10 crashed (exit={r.returncode})", flush=True)

    # 3. Host address space is region-mapped, not one flat block
    r = run_wsl(["sh", "-c", "head -6 /proc/self/maps"])
    check(r.returncode == 0 and len(r.stdout.strip().splitlines()) >= 3, "maps readable")
    check(re.search(r"^[0-9a-f]+-[0-9a-f]+ ", r.stdout, re.M) is not None,
          "region format addr-addr perms")
    LOG.append(f"/proc/self/maps head:\n{r.stdout}")
    print("[OK] host address space shown as separate mapped regions", flush=True)

    # 4. Compile rejects
    for case in range(1, 5):
        r = run_wsl(["gcc", "-std=c11", "-O0", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                     f"-DTEST_CASE={case}", "-c", f"{lp}/negative.c",
                     "-o", f"{lb}/rejected_{case}.o"])
        LOG.append(f"REJECT {case}: exit={r.returncode}\n{r.stderr}")
        check(r.returncode != 0, f"negative{case} rejected")
    print("[OK] four negative examples rejected at compile", flush=True)


def audit():
    text = (COURSE / "20_微控制器内部：处理器、存储器、总线与寄存器.md").read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走（脉络图）", 1)[0]
    for term in ["> **前置", "> **预计时间**", "> **一句话定位**", "> **本讲回答什么**",
                 "> **本讲目标（学完你能）**",
                 "> **目标达成 = 末尾\"掌握度自测\"全部打勾。**",
                 "> **怎么学这一讲**", "> **这一讲有真实验证**"]:
        check(term in opening, "reader contract bold fields")
    check("```text" in text.split("## 1 ")[0], "roadmap code block")
    check(len(re.findall(r"^## \d+ ", text, re.M)) == 9, "nine numbered system sections")
    check(len(re.findall(r"^下一站：", text, re.M)) == 10, "ten navigation slots")
    heads = re.findall(r"^\*\*Q20-(\d{2})：", text, re.M)
    check(heads == [f"{n:02d}" for n in range(1, 13)], "twelve exercise heads")
    check(text.count("**参考答案：**") == 17, "answers flat: 12 exercises + 5 homework")
    check("## 掌握度自测（行为化）" in text, "mastery section name")
    check(len(re.findall(r"^- \[ \]", text, re.M)) == 5, "five behavior targets")
    check("## 本讲小结" in text, "summary section name")
    for token in ["<details>", "\u201c", "\u201d", "待回填"]:
        check(token not in text, "format hygiene")
    check(not re.search(r"(?:^|[，。：\s])同上", text, re.M), "no abbreviated head")
    check(text.count("```") % 2 == 0, "paired fences")
    check(len(re.findall(r"<!-- snippet:(\w+) -->\s*```c", text)) == 2, "two tested snippets")
    src = (SRC / "reg_sim.c").read_text(encoding="utf-8")
    normalize = lambda s: "\n".join(line.strip() for line in s.strip().splitlines())
    for name, body in re.findall(r"<!-- snippet:(\w+) -->\s*```c\n(.*?)```", text, re.S):
        found = re.search(rf"// BEGIN:{name}\n(.*?)// END:{name}", src, re.S)
        if found:
            check(normalize(found.group(1)) == normalize(body), f"snippet agrees: {name}")
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    check(len(images) == 4 and len(set(images)) == 4, "four distinct pictures")
    for image in images:
        check((COURSE / image).is_file(), "image exists")
    guide = (COURSE / "00_导览.md").read_text(encoding="utf-8-sig")
    plan = (COURSE / "PLAN.md").read_text(encoding="utf-8-sig")
    aa = (COURSE / "AA_一览.md").read_text(encoding="utf-8-sig")
    check(re.search(r"第17讲已按1\.1\.1新标准重写完成|状态：22/80", guide) is not None, "course progress")
    check(re.search(r"\| 20 \| 微控制器内部.*\| 已写 \|", plan) is not None, "outline progress")
    check(plan.count("### 4.20 第 20 讲") == 1, "one existing cognitive chain")
    check("语言风格与讲解粒度硬要求" in plan, "style discipline recorded")
    for term in ["内存映射", "总线", "外设", "时钟", "副作用"]:
        check(term in aa, "dictionary support")
    for term in ["SIGSEGV", "DMA", "Cortex-M", "BusFault", "未上板", "教学模拟",
                 "0x4000", "时钟门控"]:
        check(term in text, "specific boundary")
    check(hashlib.sha256((COURSE / "sources/lec15/n1570.pdf").read_bytes()).hexdigest() ==
          "208969fec021e4f4ce87a1873765298c73e7bbb5209b1c5868967c7adfc8492e",
          "standard source untouched")
    print("[OK] document: contract, snippets, images and 3 course files", flush=True)


def main():
    if os.name == "nt":
        sys.stdout.reconfigure(encoding="gbk", errors="backslashreplace", line_buffering=True)
    p = argparse.ArgumentParser()
    p.add_argument("--audit", action="store_true")
    p.add_argument("--doc-only", action="store_true", help="不编译运行，仅只读核文档")
    p.add_argument("--record", action="store_true", help="首次保存输出，拒绝覆盖")
    args = p.parse_args()
    record = COURSE / "sources/lec20/run_results.txt"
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
    print("LIMIT: register operations are a teaching simulation on the host; "
          "no real MCU register, bus or clock was exercised")


if __name__ == "__main__":
    main()
