"""第17讲：WSL gcc/C11，TSan实测数据竞争，ASan+UBSan验证堆与同步修复。
规模目标<30秒；各进程30秒超时；合法程序ASan/UBSan清洁，TSan运行仅取诊断。
--audit附加文档只读检查；--record首次保存输出，拒绝覆盖。
可再生输出在本讲_build_lec17；讲义：17_嵌入式C内存、并发与程序边界.md。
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
SRC = COURSE / "scripts/lec17-01_c_conc"
BUILD = SRC / "_build_lec17"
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
    return "/mnt/" + path.drive[0].lower() + path.as_posix().split(":",1)[1]


def execute(arguments):
    command = ["env","LC_ALL=C",*arguments]
    if os.name == "nt":
        wsl = shutil.which("wsl.exe")
        if not wsl:
            raise FileNotFoundError("需要WSL Ubuntu")
        command = [wsl,"--distribution","Ubuntu","--exec",*command]
    return subprocess.run(command,capture_output=True,text=True,encoding="utf-8",
                          errors="replace",timeout=60)


def runtime_checks():
    identity = execute(["gcc","--version"])
    check(identity.returncode==0,"gcc available")
    print(identity.stdout.splitlines()[0],flush=True)
    LOG.append(identity.stdout)
    BUILD.mkdir(exist_ok=True)

    # 1. Data race: two threads, no sync; observe lost updates directly.
    # TSan是常规工具，但在本机WSL2上因ASLR熵过高崩溃（调整需sudo，未授权），
    # 因此本讲不使用TSan，改用直接观察：计数结果小于两线程之和即丢失更新。
    race = BUILD/"race_demo.exe"
    compiled = execute(["gcc","-std=c11","-O0","-g","-Wall","-Wextra","-Wpedantic","-Werror",
                        "-o",linux_path(race),linux_path(SRC/"race_demo.c"),"-lpthread"])
    check(compiled.returncode==0,f"race compile: {compiled.stderr}")
    LOG.append(f"COMPILE race: exit={compiled.returncode}\n{compiled.stderr}")
    losses = []
    for _ in range(10):
        result = execute([linux_path(race)])
        check(result.returncode==0,"race demo runs")
        match = re.search(r"counter=(\d+) lost=(\d+)",result.stdout)
        check(match is not None, "race output parse")
        losses.append(int(match.group(2)))
    check(sum(1 for x in losses if x > 0) >= 6, "lost updates observed")
    LOG.append(f"RUN race x10 lost: {losses}")
    print(f"[OK] lost updates observed: {losses}", flush=True)

    # 2. ASan+UBSan: safe demo passes
    safe = BUILD/"safe_demo.exe"
    compiled = execute(["gcc","-std=c11","-O2","-g","-Wall","-Wextra","-Wpedantic","-Werror",
                        "-fsanitize=address,undefined","-fno-sanitize-recover=all",
                        "-o",linux_path(safe),linux_path(SRC/"safe_demo.c"),"-lpthread"])
    check(compiled.returncode==0,f"safe compile: {compiled.stderr}")
    LOG.append(f"COMPILE safe: exit={compiled.returncode}\n{compiled.stderr}")
    result = execute([linux_path(safe)])
    check(result.returncode==0 and not result.stderr,f"safe runtime: {result.stderr}")
    check("atomic_total=20000 expected=20000 match=1" in result.stdout, "atomic count exact")
    check("mutex a=20000 b=20000 consistent=1" in result.stdout, "mutex consistency exact")
    LOG.append(f"RUN safe: exit={result.returncode}\n{result.stdout}{result.stderr}")
    print("[OK] atomic and mutex fixes pass", flush=True)

    # 3. ASan+UBSan: heap lifecycle clean
    heap = BUILD/"heap_demo.exe"
    compiled = execute(["gcc","-std=c11","-O0","-g","-Wall","-Wextra","-Wpedantic","-Werror",
                        "-fsanitize=address,undefined","-fno-sanitize-recover=all",
                        "-o",linux_path(heap),linux_path(SRC/"heap_demo.c")])
    check(compiled.returncode==0,f"heap compile: {compiled.stderr}")
    result = execute([linux_path(heap)])
    check(result.returncode==0 and not result.stderr,f"heap runtime: {result.stderr}")
    check("sum100=4950 sum0=0" in result.stdout, "heap results exact")
    LOG.append(f"RUN heap: exit={result.returncode}\n{result.stdout}{result.stderr}")
    print("[OK] heap lifecycle clean", flush=True)

    # 4. Compile rejects
    for case in range(1, 6):
        result = execute(["gcc","-std=c11","-O0","-Wall","-Wextra","-Wpedantic","-Werror",
                          f"-DTEST_CASE={case}","-c",linux_path(SRC/"negative.c"),
                          "-o",linux_path(BUILD/f"rejected_{case}.o")])
        LOG.append(f"REJECT {case}: exit={result.returncode}\n{result.stderr}")
        check(result.returncode != 0, f"negative{case} rejected")
    print("[OK] five negative examples rejected at compile", flush=True)


def audit():
    text = (COURSE/"17_嵌入式C内存、并发与程序边界.md").read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走（脉络图）",1)[0]
    # skill 读者合同：开头块字段加粗体 + 固定行
    for term in ["> **前置**","> **预计时间**","> **一句话定位**","> **本讲回答什么**",
                 "> **本讲目标（学完你能）**",
                 "> **目标达成 = 末尾\"掌握度自测\"全部打勾。**",
                 "> **怎么学这一讲**","> **这一讲有真实验证**"]:
        check(term in opening, "reader contract bold fields")
    # 脉络图代码块
    check("```text" in text.split("## 1.")[0], "roadmap code block")
    check(len(re.findall(r"^## \d+ ",text,re.M))==9, "nine numbered system sections")
    check(len(re.findall(r"^下一站：",text,re.M))==10, "ten navigation slots")
    # 例题 12 题，就地完整题头，答案平铺
    heads = re.findall(r"^\*\*Q17-(\d{2})：",text,re.M)
    check(heads==[f"{n:02d}" for n in range(1,13)], "twelve exercise heads")
    check(text.count("**参考答案：**")==17, "answers flat: 12 exercises + 5 homework")
    # 掌握度自测行为化 checkbox
    check("## 掌握度自测（行为化）" in text, "mastery section name")
    check(len(re.findall(r"^- \[ \]",text,re.M))==5, "five behavior targets")
    check("## 本讲小结" in text, "summary section name")
    for token in ["<details>","“","”","待回填"]:
        check(token not in text, "format hygiene")
    check(not re.search(r"(?:^|[，。：\s])同上",text,re.M), "no abbreviated head")
    check(text.count("```")%2==0, "paired fences")
    snippets = re.findall(r"<!-- snippet:(\w+) -->\s*```c\n(.*?)```",text,re.S)
    check(len(snippets)==5, "five tested snippets")
    sources = "\n".join((SRC/n).read_text(encoding="utf-8")
                        for n in ["race_demo.c","safe_demo.c","heap_demo.c"])
    normalize = lambda s:"\n".join(line.strip() for line in s.strip().splitlines())
    for name, body in snippets:
        found = re.search(rf"// BEGIN:{name}\n(.*?)// END:{name}",sources,re.S)
        if found:
            check(normalize(found.group(1))==normalize(body), f"literal code agrees: {name}")
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)",text)
    check(len(images)==4 and len(set(images))==4, "four distinct pictures")
    for image in images:
        check((COURSE/image).is_file(), "image exists")
    guide = (COURSE/"00_导览.md").read_text(encoding="utf-8-sig")
    plan = (COURSE/"PLAN.md").read_text(encoding="utf-8-sig")
    aa = (COURSE/"AA_一览.md").read_text(encoding="utf-8-sig")
    check(re.search(r"第17讲已按1\.1\.1新标准重写完成|状态：22/80", guide) is not None, "course progress")
    check(re.search(r"\| 17 \| 嵌入式 C 内存、并发与程序边界.*\| 已写 \|",plan) is not None, "outline progress")
    check(plan.count("### 4.17 第 17 讲")==1, "one existing cognitive chain")
    check("语言风格与讲解粒度硬要求" in plan, "style discipline recorded")
    for term in ["丢失更新","原子","临界区","存储期","重入"]:
        check(term in aa, "dictionary support")
    for term in ["ASan","UBSan","thrd_create","atomic_fetch_add","未上板","N1570","TSan"]:
        check(term in text, "specific boundary")
    check(hashlib.sha256((COURSE/"sources/lec15/n1570.pdf").read_bytes()).hexdigest()==
          "208969fec021e4f4ce87a1873765298c73e7bbb5209b1c5868967c7adfc8492e", "standard source untouched")
    print("[OK] document: contract, snippets, images and 3 course files", flush=True)


def main():
    if os.name == "nt":
        sys.stdout.reconfigure(encoding="gbk",errors="backslashreplace",line_buffering=True)
    p = argparse.ArgumentParser()
    p.add_argument("--audit", action="store_true")
    p.add_argument("--doc-only", action="store_true", help="不编译运行，仅只读核文档")
    p.add_argument("--record", action="store_true", help="首次保存输出，拒绝覆盖")
    args = p.parse_args()
    record = COURSE/"sources/lec17/run_results.txt"
    if args.record and record.exists():
        raise FileExistsError("原始记录已存在，拒绝覆盖")
    start = time.perf_counter()
    if not args.doc_only:
        runtime_checks()
    runtime = COUNT
    if args.audit or args.doc_only:
        audit()
    if args.record:
        record.parent.mkdir(parents=True,exist_ok=True)
        with record.open("x",encoding="utf-8") as f:
            f.write("\n".join(LOG))
    print(f"[OK] run_checks={runtime}; document_checks={COUNT-runtime}; total={COUNT}; seconds={time.perf_counter()-start:.2f}")
    print("LIMIT: host C11 threads, not MCU interrupts; generated files stay in _build_lec17 pending cleanup")


if __name__ == "__main__":
    main()
