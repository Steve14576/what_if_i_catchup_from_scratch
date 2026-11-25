"""第15讲验证：WSL Ubuntu gcc，以C11警告检查和UBSan运行合法示例。
目标<60秒；各进程30秒超时，逐组输出；默认不修改讲义或旧脚本。
--audit附加文档只读检查；--record首次保存原样运行/诊断，拒绝覆盖。
构建产物仅在本讲_build_lec15目录，保留待清理；不自动删除用户文件。
语义模型与讲义：15_C控制流、函数与代码组织.md；资料N1570原文已归档。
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
SRC = COURSE / "scripts/lec15-01_c_flow"
BUILD = SRC / "_build_lec15"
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


def execute(arguments):
    command = ["env", "LC_ALL=C", *arguments]
    if os.name == "nt":
        wsl = shutil.which("wsl.exe")
        if not wsl:
            raise FileNotFoundError("未找到WSL入口")
        command = [wsl, "--distribution", "Ubuntu", "--exec", *command]
    result = subprocess.run(command, capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=30)
    return result


def compile_run(name, sources, extra=()):
    BUILD.mkdir(exist_ok=True)
    output = BUILD / name
    # 编译输出可以重复生成；归档源码与原样记录不被改写。
    flags = ["-std=c11", "-O0", "-g", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
             "-fsanitize=undefined", "-fno-sanitize-recover=all"]
    result = execute(["gcc", *flags, *extra, *[linux_path(SRC/s) for s in sources],
                      "-o", linux_path(output)])
    LOG.append(f"COMPILE {name}: exit={result.returncode}\n{result.stderr}")
    check(result.returncode == 0, f"compile {name}: {result.stderr}")
    result = execute([linux_path(output)])
    LOG.append(f"RUN {name}: exit={result.returncode}\n{result.stdout}{result.stderr}")
    check(not result.stderr, f"sanitizer/runtime diagnostics in {name}: {result.stderr}")
    return result


def runtime_checks():
    result = execute(["gcc", "--version"])
    check(result.returncode == 0, "compiler identity")
    print(result.stdout.splitlines()[0], flush=True)
    LOG.append(result.stdout)
    hello = compile_run("hello", ["hello.c"])
    check(hello.returncode == 0 and hello.stdout == "start\nchannel=0\n", "complete hosted program")
    print("[OK] hello: complete main and ordered statements", flush=True)

    result = compile_run("flow", ["flow.c"])
    check(result.returncode == 0, "flow exits0")
    expected = ["alarm", "bool high=1 alarm=1", "retry", "after switch", "configure", "convert",
                "channel=0", "channel=1", "channel=2", "channel=3", "count=4",
                "reverse=3", "reverse=2", "reverse=1", "reverse=0", "step=0", "step=2",
                "accepted=0", "accepted=2", "accepted=3",
                "try=1 ready=0", "try=2 ready=1", "while=0 do=1",
                "default=0", "tail=0", "tail=2",
                "pair=0,0", "round complete=0", "pair=1,0", "round complete=1",
                "short checks=0 result=0", "finish status=-1", "parameter=5", "caller=4",
                "assigned caller=5", "inner=9", "outer=2", "auto=1,1 static=1,2",
                "clamp=0,40,100", "recursive=15", "retry success=2 failure=-1 zero=-1",
                "scan=0,0", "scan=0,1", "returned=-1 caller continues"]
    check(result.stdout.splitlines() == expected, "entire ordered trace, not keyword presence")
    check("tail=1" not in result.stdout and "scan=1" not in result.stdout,
          "continue skips tail; return leaves whole function")
    print("[OK] flow: branches, loops, jumps, value passing, scope and lifetime", flush=True)

    values = [4000, 8000, 16000, 24000]
    for failure_mask in range(16):
        result = compile_run(f"task_{failure_mask}", ["main.c", "sample.c"],
                             [f"-DFAILED_MASK={failure_mask}u"])
        valid = [i for i in range(4) if not (failure_mask & (1 << i))]
        volts = [values[i]*6.144/32768 for i in valid]
        failures = 4-len(valid)
        alarms = sum(v >= 3 for v in volts)
        expected_exit = 0 if valid else 1
        check(result.returncode == expected_exit, "report status vs hosted exit")
        check(f"valid={len(valid)} failures={failures} alarms={alarms}" in result.stdout,
              "valid/fail/alarm counts from independently selected channels")
        for i in range(4):
            line = f"CH{i} failed" if i not in valid else f"CH{i}={values[i]*6.144/32768:.3f}V"
            check(line in result.stdout, "per-channel exact output")
        if valid:
            expected_mean = sum(volts)/len(volts)
            check(f"mean={expected_mean:.3f}V" in result.stdout, "mean excludes failed samples")
            check(f"state={'OK' if failures==0 else 'DEGRADED'}" in result.stdout, "health is not just mean")
        else:
            check("mean=none state=FAILED" in result.stdout, "no divide with zero valid count")
        check(len(valid)+failures == 4, "channel conservation")
    print("[OK] task: all16 failure masks, including no valid readings", flush=True)
    for threshold, expected_alarms in [(2.999,2),(3.001,1)]:
        result = compile_run("threshold_"+str(threshold).replace(".","_"),
                             ["main.c","sample.c"], [f"-DALARM_VOLTS={threshold}"])
        check(result.returncode == 0 and f"alarms={expected_alarms}" in result.stdout,
              "selected3V threshold sensitivity around equality")
    print("[OK] boundary: 2.999/3.000/3.001V threshold changes", flush=True)


def reject_checks():
    diagnostics = [(1,"break statement not within"), (2,"conflicting types"),
                   (3,"ISO C forbids nested functions"), (4,"control reaches end"),
                   (5,"redefinition")]
    for n, expected in diagnostics:
        result = execute(["gcc", "-std=c11", "-O0", "-Wall", "-Wextra", "-Werror",
                          "-pedantic-errors", "-c", f"-DTEST_CASE={n}",
                          linux_path(SRC/"negative.c"), "-o", linux_path(BUILD/f"negative_{n}.o")])
        LOG.append(f"REJECT syntax {n}: exit={result.returncode}\n{result.stderr}")
        check(result.returncode != 0 and expected in result.stderr,
              f"case{n} expected {expected!r}; exit={result.returncode}; diagnostic={result.stderr}")
    # 缺定义与重复定义均为链接失败，不把没有可运行程序写成运行故障。
    for name, sources, expected in [("missing", ["main.c"], "undefined reference"),
                                     ("duplicate", ["main.c","sample.c","duplicate.c"], "multiple definition")]:
        result = execute(["gcc", "-std=c11", *[linux_path(SRC/s) for s in sources],
                          "-o", linux_path(BUILD/name)])
        LOG.append(f"REJECT link {name}: exit={result.returncode}\n{result.stderr}")
        check(result.returncode != 0 and expected in result.stderr, "expected link diagnostic")
    print("[OK] rejects: five source mistakes + missing/duplicate link definitions", flush=True)


def audit():
    text = (COURSE/"15_C控制流、函数与代码组织.md").read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走",1)[0]
    for term in ["前置","预计时间","一句话定位","本讲回答什么","本讲目标","目标达成","怎么学这一讲","真实验证"]:
        check(term in opening, "reader contract")
    check(len(re.findall(r"^## \d+\. ",text,re.M))==10, "ten systematic sections")
    check(len(re.findall(r"^下一站：",text,re.M))==10, "ten navigation slots")
    heads = re.findall(r"^\*\*Q15-(\d{2})：",text,re.M)
    check(heads==[f"{n:02d}" for n in range(1,13)], "unique ordered12exercise heads")
    check(text.count("**参考答案：**")==12, "flat answers")
    check(len(re.findall(r"^- \[ \]",text,re.M))==5, "five behavior targets")
    for token in ["<details>","“","”","待回填"]:
        check(token not in text, "format hygiene")
    check(not re.search(r"(?:^|[，。：\s])同上",text,re.M), "no shortened head")
    check(text.count("```")%2==0, "paired fences")
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)",text)
    check(len(images)==3 and len(set(images))==3, "three distinct ordered pictures")
    for p in images:
        check((COURSE/p).is_file(), "local image link")
    # 标注了片段名的代码与归档源逐字对齐；其他代码块另经编译探针抽查。
    src=(SRC/"flow.c").read_text(encoding="utf-8")
    snippets = re.findall(r"<!-- snippet:(\w+) -->\s*```c\n(.*?)```",text,re.S)
    check(len(snippets)==19 and len({n for n,_ in snippets})==19, "all19 snippet markers tested, not vacuous pass")
    for name, body in snippets:
        saved=re.search(rf"// BEGIN:{name}\n(.*?)// END:{name}",src,re.S)
        check(saved is not None, "source tagged block exists")
        clean=lambda s:"\n".join(line.strip() for line in s.strip().splitlines())
        check(clean(saved.group(1))==clean(body), "lesson literal code matches tested body")
    blocks=re.findall(r"```c\n(.*?)```",text,re.S)
    normalize=lambda s:re.sub(r"\s+", "", re.sub(r"//[^\n]*|/\*.*?\*/", "", s, flags=re.S))
    for filename in ["hello.c","sample.h","sample.c","main.c"]:
        code=normalize((SRC/filename).read_text(encoding="utf-8"))
        check(any(normalize(b)==code for b in blocks), "complete lesson file equals compiled file: "+filename)
    guide=(COURSE/"00_导览.md").read_text(encoding="utf-8-sig")
    plan=(COURSE/"PLAN.md").read_text(encoding="utf-8-sig")
    aa=(COURSE/"AA_一览.md").read_text(encoding="utf-8-sig")
    check("状态：15/80" in guide, "reader progress")
    check(re.search(r"\| 15 \| C 控制流、函数与代码组织.*\| 已写 \|",plan) is not None, "outline progress")
    check(plan.count("### 4.15 第 15 讲")==1, "one existing cognitive chain")
    check("lec15-01_verify_control_flow.py" in plan, "current evidence entry")
    for term in ["控制流","值传递","头文件","存储期"]:
        check(term in aa, "dictionary support")
    check("未上板" in text and "WSL" in text and "N1570" in text, "evidence levels")
    check(hashlib.sha256((COURSE/"sources/lec15/n1570.pdf").read_bytes()).hexdigest()==
          "208969fec021e4f4ce87a1873765298c73e7bbb5209b1c5868967c7adfc8492e", "saved standard draft identity")
    print("[OK] document: structure, literal examples, links and current course files", flush=True)


def main():
    if os.name == "nt":
        sys.stdout.reconfigure(encoding="gbk", errors="backslashreplace", line_buffering=True)
    p=argparse.ArgumentParser()
    p.add_argument("--audit",action="store_true",help="只读检查，不运行旧脚本")
    p.add_argument("--record",action="store_true",help="首次保存本次原样输出，不覆盖")
    args=p.parse_args()
    record=COURSE/"sources/lec15/run_results.txt"
    if args.record and record.exists():
        raise FileExistsError("原样记录已存在，拒绝覆盖")
    start=time.perf_counter()
    runtime_checks()
    reject_checks()
    numerical=COUNT
    if args.audit:
        audit()
    if args.record:
        with record.open("x",encoding="utf-8") as f:
            f.write("\n".join(LOG))
    print(f"[OK] semantic_checks={numerical}; document_checks={COUNT-numerical}; total={COUNT}; seconds={time.perf_counter()-start:.2f}")
    print("LIMIT: C11 on WSL host; no ADC hardware or target firmware. Build files in _build_lec15 need cleanup.")


if __name__=="__main__":
    main()
