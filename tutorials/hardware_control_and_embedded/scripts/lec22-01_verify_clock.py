"""第22讲：F103时钟树配置算术实测。
时钟计算器四组配置核对（72MHz经典/超限x2/HSI路径）、3编译拒绝。
--audit附加文档只读检查；--record首次保存，拒绝覆盖。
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
SRC = COURSE / "scripts/lec22-01_c_clock"
BUILD = SRC / "_build_lec22"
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
    exe = linux_path(BUILD / "clock_calc")
    r = run_wsl(["gcc", "-std=c11", "-O0", "-g", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                 "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                 f"{linux_path(SRC)}/clock_calc.c", "-o", exe])
    check(r.returncode == 0, f"compile: {r.stderr}")
    LOG.append(f"COMPILE: {r.stderr}")
    r = run_wsl([exe])
    check(r.returncode == 0 and not r.stderr, f"run: {r.stderr}")
    check("cfg72: r=0 sys=72000000 ahb=72000000 apb1=36000000 apb2=72000000 "
          "tim2=72000000 tim1=72000000" in r.stdout, "72MHz path exact")
    check("cfg128: r=-1 (expect -1)" in r.stdout, "PLL over-limit rejected")
    check("cfg_apb1: r=-2 (expect -2)" in r.stdout, "APB1 over-limit rejected")
    check("cfg48: r=0 sys=48000000 apb1=24000000 tim2=48000000" in r.stdout,
          "HSI 48MHz path, APB1 half, timer x2 rule")
    LOG.append(f"RUN:\n{r.stdout}{r.stderr}")
    print("[OK] clock arithmetic verified: 72MHz path, two over-limit rejects, HSI path", flush=True)

    for case in range(1, 4):
        extra = ["-Wconversion"] if case == 3 else []
        r = run_wsl(["gcc", "-std=c11", "-O0", "-Wall", "-Wextra", "-Wpedantic", *extra,
                     "-Werror", f"-DTEST_CASE={case}", "-c",
                     f"{linux_path(SRC)}/negative.c",
                     "-o", f"{linux_path(BUILD)}/rejected_{case}.o"])
        LOG.append(f"REJECT {case}: exit={r.returncode}\n{r.stderr}")
        check(r.returncode != 0, f"negative{case} rejected")
    print("[OK] three negative examples rejected at compile", flush=True)


def audit():
    text = (COURSE / "22_时钟、复位、启动配置与电源状态.md").read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走（脉络图）", 1)[0]
    for term in ["> **前置", "> **预计时间**", "> **一句话定位**", "> **本讲回答什么**",
                 "> **本讲目标（学完你能）**",
                 "> **目标达成 = 末尾\"掌握度自测\"全部打勾。**",
                 "> **怎么学这一讲**", "> **这一讲有真实验证**"]:
        check(term in opening, "reader contract bold fields")
    check("```text" in text.split("## 1 ")[0], "roadmap code block")
    check(len(re.findall(r"^## \d+ ", text, re.M)) == 9, "nine numbered system sections")
    check(len(re.findall(r"^下一站：", text, re.M)) == 10, "ten navigation slots")
    heads = re.findall(r"^\*\*Q22-(\d{2})：", text, re.M)
    check(heads == [f"{n:02d}" for n in range(1, 13)], "twelve exercise heads")
    check(text.count("**参考答案：**") == 17, "answers flat: 12 exercises + 5 homework")
    check("## 掌握度自测（行为化）" in text, "mastery section name")
    check("## 本讲小结" in text, "summary section name")
    check(len(re.findall(r"^- \[ \]", text, re.M)) == 5, "five behavior targets")
    for token in ["<details>", "“", "”", "待回填"]:
        check(token not in text, "format hygiene")
    check(not re.search(r"(?:^|[，。：\s])同上", text, re.M), "no abbreviated head")
    check(text.count("```") % 2 == 0, "paired fences")
    check(len(re.findall(r"<!-- snippet:(\w+) -->\s*```c", text)) == 2, "two tested snippets")
    src = (SRC / "clock_calc.c").read_text(encoding="utf-8")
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
    check(re.search(r"\| 22 \| 时钟、复位、启动配置与电源状态.*\| 已写 \|", plan) is not None,
          "outline progress")
    check(plan.count("### 4.22 第 22 讲") == 1, "one existing cognitive chain")
    check("语言风格与讲解粒度硬要求" in plan, "style discipline recorded")
    for term in ["时钟树", "PLL", "BOOT", "低功耗", "分频"]:
        check(term in aa, "dictionary support")
    for term in ["HSI", "HSE", "SYSCLK", "APB1", "BOOT0", "72MHz", "2026-11",
                 "未上板", "WFI", "Sleep"]:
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
    record = COURSE / "sources/lec22/run_results.txt"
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
    print("LIMIT: clock tree arithmetic verified on host; no real oscillator, RCC or board "
          "exercised; register-level clock bring-up remains for hardware lectures")


if __name__ == "__main__":
    main()
