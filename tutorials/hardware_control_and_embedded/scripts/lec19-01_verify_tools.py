"""第19讲：工具职责与版本固定的本机实测（返修后审计按skill读者合同）。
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
SRC = COURSE / "scripts/lec19-01_c_tools"
BUILD = SRC / "_build_lec19"
W64GCC = COURSE / "tools/w64devkit-2.11.0/bin/gcc.exe"
W64PKG = COURSE / "tools/w64devkit-x64-2.11.0.7z.exe"
TOOLCHAIN_TXT = COURSE / "tools/TOOLCHAIN.txt"
EXPECTED_SHA = "54c2bb9962e8a30c8270e34c5efc3d5fee579f53087fa7d435b95fbba2af7b2b"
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


def inventory():
    lines = []
    r = run_wsl(["gcc", "--version"])
    check(r.returncode == 0, "wsl gcc runs")
    wsl_ver = r.stdout.splitlines()[0]
    check("15.2.0" in wsl_ver, "wsl gcc version recorded")
    lines.append(f"WSL gcc: {wsl_ver}")
    r = run_windows([str(W64GCC), "--version"])
    check(r.returncode == 0, "w64devkit gcc runs from explicit path")
    win_ver = r.stdout.splitlines()[0]
    check("16.2.0" in win_ver, "w64devkit version recorded")
    r = run_windows([str(W64GCC), "-dumpmachine"])
    check(r.returncode == 0 and "mingw32" in r.stdout, "w64devkit target triple recorded")
    win_target = r.stdout.strip()
    lines.append(f"w64devkit gcc: {win_ver} target={win_target}")
    LOG.extend(lines)
    print(f"[OK] two toolchains identified: {wsl_ver} | {win_ver}", flush=True)

    r = run_windows(["where.exe", "gcc"])
    check(r.returncode != 0, "gcc NOT on Windows PATH (portable install)")
    LOG.append("Windows PATH: no gcc (w64devkit used by explicit path)")
    sha = hashlib.sha256(W64PKG.read_bytes()).hexdigest()
    check(sha == EXPECTED_SHA, "w64devkit package SHA matches frozen record")
    LOG.append(f"w64devkit package SHA-256: {sha}")
    check(TOOLCHAIN_TXT.is_file() and "54c2bb" in TOOLCHAIN_TXT.read_text(encoding="utf-8",
          errors="replace"), "TOOLCHAIN.txt carries the SHA line")
    print("[OK] portable install and frozen SHA verified", flush=True)

    lp = linux_path(SRC / "std_check.c")
    lb = linux_path(BUILD)
    BUILD.mkdir(exist_ok=True)
    r = run_wsl(["gcc", "-std=c11", "-c", lp, "-o", f"{lb}/std11.o"])
    check(r.returncode == 0, f"c11 accepts _Static_assert: {r.stderr}")
    r = run_wsl(["gcc", "-std=c89", "-pedantic-errors", "-c", lp, "-o", f"{lb}/std89.o"])
    check(r.returncode != 0, "c89 rejects the same file")
    LOG.append(f"C11 accept / C89 reject recorded:\n{r.stderr}")
    print("[OK] language standard is a tool configuration", flush=True)

    r = run_wsl(["gcc", "-dumpfullversion", "-dumpversion"])
    check(r.returncode == 0 and r.stdout.strip(), "machine-readable version captured")
    lines.append(f"gcc -dumpversion: {r.stdout.strip()}")
    LOG.append(f"dumpversion: {r.stdout.strip()}")
    print("[OK] machine-readable version channel confirmed", flush=True)


def audit():
    text = (COURSE / "19_开发工具、调试连接与版本固定.md").read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走（脉络图）", 1)[0]
    for term in ["> **前置", "> **预计时间**", "> **一句话定位**", "> **本讲回答什么**",
                 "> **本讲目标（学完你能）**",
                 "> **目标达成 = 末尾\"掌握度自测\"全部打勾。**",
                 "> **怎么学这一讲**", "> **这一讲有真实验证**"]:
        check(term in opening, "reader contract bold fields")
    check("```text" in text.split("## 1 ")[0], "roadmap code block")
    check(len(re.findall(r"^## \d+ ", text, re.M)) == 9, "nine numbered system sections")
    check(len(re.findall(r"^下一站：", text, re.M)) == 10, "ten navigation slots")
    heads = re.findall(r"^\*\*Q19-(\d{2})：", text, re.M)
    check(heads == [f"{n:02d}" for n in range(1, 13)], "twelve exercise heads")
    check(text.count("**参考答案：**") == 17, "answers flat: 12 exercises + 5 homework")
    check("## 掌握度自测（行为化）" in text, "mastery section name")
    check(len(re.findall(r"^- \[ \]", text, re.M)) == 5, "five behavior targets")
    check("## 本讲小结" in text, "summary section name")
    for token in ["<details>", "\u201c", "\u201d", "待回填"]:
        check(token not in text, "format hygiene")
    check(not re.search(r"(?:^|[，。：\s])同上", text, re.M), "no abbreviated head")
    check(text.count("```") % 2 == 0, "paired fences")
    check(len(re.findall(r"<!-- snippet:(\w+) -->\s*```c", text)) == 1, "one tested snippet")
    body = re.search(r"<!-- snippet:(\w+) -->\s*```c\n(.*?)```", text, re.S)
    src = (SRC / "std_check.c").read_text(encoding="utf-8")
    found = re.search(r"// BEGIN:(\w+)\n(.*?)// END:\1", src, re.S)
    if body and found:
        normalize = lambda s: "\n".join(line.strip() for line in s.strip().splitlines())
        check(normalize(found.group(2)) == normalize(body), "snippet agrees with source")
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    check(len(images) == 4 and len(set(images)) == 4, "four distinct pictures")
    for image in images:
        check((COURSE / image).is_file(), "image exists")
    guide = (COURSE / "00_导览.md").read_text(encoding="utf-8-sig")
    plan = (COURSE / "PLAN.md").read_text(encoding="utf-8-sig")
    aa = (COURSE / "AA_一览.md").read_text(encoding="utf-8-sig")
    check(re.search(r"第17讲已按1\.1\.1新标准重写完成|状态：22/80", guide) is not None,
          "course progress")
    check(re.search(r"\| 19 \| 开发工具、调试连接与版本固定.*\| 已写 \|", plan) is not None,
          "outline progress")
    check(plan.count("### 4.19 第 19 讲") == 1, "one existing cognitive chain")
    check("语言风格与讲解粒度硬要求" in plan, "style discipline recorded")
    for term in ["探针", "版本固定", "PATH", "SDK", "许可"]:
        check(term in aa, "dictionary support")
    for term in ["CubeMX", "ST-Link", "SWD", "GPL", "TOOLCHAIN.txt", "SHA-256",
                 "未上板", "w64devkit", "PATH"]:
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
    p.add_argument("--doc-only", action="store_true", help="不执行，仅只读核文档")
    p.add_argument("--record", action="store_true", help="首次保存输出，拒绝覆盖")
    args = p.parse_args()
    record = COURSE / "sources/lec19/run_results.txt"
    if args.record and record.exists():
        raise FileExistsError("原始记录已存在，拒绝覆盖")
    start = time.perf_counter()
    if not args.doc_only:
        inventory()
    runtime = COUNT
    if args.audit or args.doc_only:
        audit()
    if args.record:
        record.parent.mkdir(parents=True, exist_ok=True)
        with record.open("x", encoding="utf-8") as f:
            f.write("\n".join(LOG))
    print(f"[OK] run_checks={runtime}; document_checks={COUNT - runtime}; "
          f"total={COUNT}; seconds={time.perf_counter() - start:.2f}")
    print("LIMIT: no physical probe, driver or target board exercised this lecture")


if __name__ == "__main__":
    main()
