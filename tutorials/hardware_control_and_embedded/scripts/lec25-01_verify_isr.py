"""第25讲：中断响应延迟实测（宿主信号）与事件合并模拟。
--audit按skill读者合同；--record首次保存拒绝覆盖。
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
SRC = COURSE / "scripts/lec25-01_c_isr"
BUILD = SRC / "_build_lec25"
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


def build_and_run(name, extra_flags=None):
    exe = linux_path(BUILD / name)
    args = ["gcc", "-std=c11", "-O0", "-g", "-Wall", "-Wextra", "-Wpedantic", "-Werror"]
    if extra_flags:
        args += extra_flags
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

    # 1. ISR latency: signal interrupts main loop, measure delay
    out = build_and_run("isr_latency", ["-lrt"])
    m = re.search(r"latency=(\d+) us", out)
    check(m is not None, "latency output parse")
    latency = int(m.group(1))
    check(0 < latency < 100000, f"latency plausible (got {latency} us)")
    check("main loop iterations=" in out, "main loop ran before interrupt")
    print(f"[OK] signal interrupted main loop after {latency} us", flush=True)

    # 2. Event merge simulation
    out = build_and_run("event_merge")
    check("arrived=5 isr_entries=3 processed=3 lost_or_merged=2" in out,
          "event merge arithmetic")
    print("[OK] 5 events, 3 ISR entries, 2 merged", flush=True)


def audit():
    text = (COURSE / "25_中断、优先级与事件处理.md").read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走（脉络图）", 1)[0]
    for term in ["> **前置", "> **预计时间**", "> **一句话定位**", "> **本讲回答什么**",
                 "> **本讲目标（学完你能）**",
                 "> **目标达成 = 末尾\"掌握度自测\"全部打勾。**",
                 "> **怎么学这一讲**", "> **这一讲有真实验证**"]:
        check(term in opening, "reader contract bold fields")
    check("```text" in text.split("## 1 ")[0], "roadmap code block")
    check(len(re.findall(r"^## \d+ ", text, re.M)) == 9, "nine numbered system sections")
    check(len(re.findall(r"^下一站：", text, re.M)) == 10, "ten navigation slots")
    heads = re.findall(r"^\*\*Q25-(\d{2})：", text, re.M)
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
    check(len(snippets) == 2, "two tested snippets")
    sources = "\n".join((SRC / n).read_text(encoding="utf-8")
                        for n in ["isr_latency.c", "event_merge.c"])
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
    check("状态：25/80" in guide, "course progress")
    check(re.search(r"\| 25 \| 中断、优先级与事件处理.*\| 已写 \|", plan) is not None,
          "outline progress")
    check(plan.count("### 4.25 第 25 讲") == 1, "one existing cognitive chain")
    check("语言风格与讲解粒度硬要求" in plan, "style discipline recorded")
    check("开场纪律" in plan, "opening discipline recorded")
    for term in ["中断", "优先级", "挂起", "ISR", "嵌套"]:
        check(term in aa, "dictionary support")
    for term in ["教学模拟", "未上板", "N1570", "NVIC", "EXTI", "volatile", "sig_atomic_t"]:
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
    record = COURSE / "sources/lec25/run_results.txt"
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
    print("LIMIT: host signal approximates interrupt; no real NVIC, EXTI or board exercised")


if __name__ == "__main__":
    main()
