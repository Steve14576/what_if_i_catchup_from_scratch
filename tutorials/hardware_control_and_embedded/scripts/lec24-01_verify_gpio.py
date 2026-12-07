"""第24讲：GPIO配置编码与按键消抖实测（宿主）。
crl_encode配置编码核对；debounce三读法事件数；--audit按skill读者合同；--record拒绝覆盖。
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
SRC = COURSE / "scripts/lec24-01_c_gpio"
BUILD = SRC / "_build_lec24"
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


def build_and_run(name, san=True):
    exe = linux_path(BUILD / name)
    args = ["gcc", "-std=c11", "-O0", "-g", "-Wall", "-Wextra", "-Wpedantic", "-Werror"]
    if san:
        args += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all"]
    args += [f"{linux_path(SRC)}/{name}.c", "-o", exe]
    r = run_wsl(args)
    check(r.returncode == 0, f"compile {name}: {r.stderr}")
    LOG.append(f"COMPILE {name}: {r.stderr}")
    r = run_wsl([exe])
    check(r.returncode == 0 and not r.stderr, f"run {name}: {r.stderr}")
    LOG.append(f"RUN {name}:\n{r.stdout}{r.stderr}")
    return r.stdout


def runtime_checks():
    identity = run_wsl(["gcc", "--version"])
    check(identity.returncode == 0, "gcc available")
    print(identity.stdout.splitlines()[0], flush=True)
    LOG.append(identity.stdout)
    BUILD.mkdir(exist_ok=True)

    out = build_and_run("crl_encode")
    check("PA5 out pushpull 2M : mode=2 cnf=0 nibble=0x2" in out, "PA5 output pushpull encode")
    check("PA0 input pull      : mode=0 cnf=2 nibble=0x8" in out, "PA0 input pull encode")
    check("PA5 after PA0 write : mode=2 cnf=0 (unchanged)" in out, "per-pin fields independent")
    print("[OK] CRL nibble encoding verified: mode/cnf split, per-pin independence", flush=True)

    out = build_and_run("debounce")
    check("raw transitions   : 7" in out, "raw bounce count")
    check("delay-debounced   : 1" in out, "delay debounce single event")
    check("fsm-debounced     : 1" in out, "fsm debounce single event")
    print("[OK] raw bounce=7 events; both debounce methods report exactly 1", flush=True)


def audit():
    text = (COURSE / "24_GPIO、引脚复用与按键输入.md").read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走（脉络图）", 1)[0]
    for term in ["> **前置", "> **预计时间**", "> **一句话定位**", "> **本讲回答什么**",
                 "> **本讲目标（学完你能）**",
                 "> **目标达成 = 末尾\"掌握度自测\"全部打勾。**",
                 "> **怎么学这一讲**", "> **这一讲有真实验证**"]:
        check(term in opening, "reader contract bold fields")
    check("```text" in text.split("## 1 ")[0], "roadmap code block")
    check(len(re.findall(r"^## \d+ ", text, re.M)) == 9, "nine numbered system sections")
    check(len(re.findall(r"^下一站：", text, re.M)) == 10, "ten navigation slots")
    heads = re.findall(r"^\*\*Q24-(\d{2})：", text, re.M)
    check(heads == [f"{n:02d}" for n in range(1, 13)], "twelve exercise heads")
    check(text.count("**参考答案：**") == 17, "answers flat: 12 exercises + 5 homework")
    check("## 掌握度自测（行为化）" in text, "mastery section name")
    check(len(re.findall(r"^- \[ \]", text, re.M)) == 5, "five behavior targets")
    check("## 本讲小结" in text, "summary section name")
    for token in ["<details>", "\u201c", "\u201d", "待回填"]:
        check(token not in text, "format hygiene")
    check(not re.search(r"(?:^|[，。：\s])同上", text, re.M), "no abbreviated head")
    check(text.count("```") % 2 == 0, "paired fences")
    snippets = re.findall(r"<!-- snippet:(\w+) -->\s*```c\n(.*?)```", text, re.S)
    check(len(snippets) == 4, "four tested snippets")
    sources = "\n".join((SRC / n).read_text(encoding="utf-8")
                        for n in ["crl_encode.c", "debounce.c"])
    normalize = lambda s: "\n".join(line.strip() for line in s.strip().splitlines())
    for name, body in snippets:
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
    check("状态：24/80" in guide, "course progress")
    check(re.search(r"\| 24 \| GPIO、引脚复用与按键输入.*\| 已写 \|", plan) is not None,
          "outline progress")
    check(plan.count("### 4.24 第 24 讲") == 1, "one existing cognitive chain")
    check("语言风格与讲解粒度硬要求" in plan, "style discipline recorded")
    for term in ["推挽", "开漏", "上拉", "消抖", "引脚复用"]:
        check(term in aa, "dictionary support")
    for term in ["教学模拟", "未上板", "N1570", "CRL", "CRH", "BSRR", "有效极性"]:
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
    record = COURSE / "sources/lec24/run_results.txt"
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
    print("LIMIT: GPIO encoding and debounce are host simulations; no real pin, "
          "board or oscilloscope was exercised")


if __name__ == "__main__":
    main()
