"""第16讲：WSL gcc/C11，真实编译运行指针/数组/字符串/记录与编解码。
规模目标<30秒，各进程30秒超时；合法程序ASan+UBSan，错误写法只编译。
--audit增加文档检查；--doc-only不重编；--record首次保存输出，拒绝覆盖。
两级优化共用构建文件不改源码/图；可再生输出位于本讲_build_lec16目录。
讲义：16_C指针、数组、结构体与数据表示.md；图脚本lec16-02_figures.py。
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
SRC = COURSE / "scripts/lec16-01_c_data"
BUILD = SRC / "_build_lec16"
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
    command=["env","LC_ALL=C",*arguments]
    if os.name == "nt":
        wsl=shutil.which("wsl.exe")
        if not wsl:
            raise FileNotFoundError("需要WSL Ubuntu；未运行Windows编译器")
        command=[wsl,"--distribution","Ubuntu","--exec",*command]
    return subprocess.run(command,capture_output=True,text=True,encoding="utf-8",
                          errors="replace",timeout=30)


def runtime_checks():
    identity=execute(["gcc","--version"])
    check(identity.returncode==0,"gcc available")
    print(identity.stdout.splitlines()[0],flush=True)
    LOG.append(identity.stdout)
    BUILD.mkdir(exist_ok=True)
    expected = ["raw=8000 same_target=1", "redirected=9",
                "fixed_target=12000 read_only_target=9 both=12000",
                "array_bytes=8 pointer_bytes=8 capacity=4",
                "next=8000 distance=4 whole_bytes=8", "row_bytes=8 row1_col2=7",
                "alias sees=7", "static_reuse first=8000 second=8000", "overlap=1,1,2,3,4",
                "string_bytes=4 length=3 pointer_bytes=8", "name=XDC label=ADC",
                "formatted=CH2=300 needed=8 truncated=1", "read_fail_keeps=123",
                "capture used=3 channels=0,2,3",
                "layout Sample=8 align=4 offsets=0,2,4 Reordered=12",
                "original=-100 copy=5 pointer_member=-100", "host_word_bytes=34 12",
                "packet=01 02 FF 9C 01 02 03 04",
                "codec: short buffers, invalid headers,112 field corners passed"]
    packet=bytes([1,2])+(-100 & 0xffff).to_bytes(2,"big")+(0x01020304).to_bytes(4,"big")
    check(packet.hex(" ").upper()=="01 02 FF 9C 01 02 03 04","independent Python protocol fixture")
    for optimize in ["-O0","-O2"]:
        executable=BUILD/"data_test.exe"
        flags=["-std=c11",optimize,"-g","-Wall","-Wextra","-Wpedantic","-Werror",
               "-Wno-error=format-truncation",  # 仅保留本例有意截断的诊断，不关闭警告。
               "-fsanitize=address,undefined","-fno-sanitize-recover=all","-fno-pie","-no-pie"]
        result=execute(["gcc",*flags,linux_path(SRC/"test_data.c"),linux_path(SRC/"data.c"),
                        "-o",linux_path(executable)])
        check(result.returncode==0,f"{optimize} compile: {result.stderr}")
        check("-Wformat-truncation" in result.stderr, "deliberate truncation warning preserved")
        LOG.append(f"COMPILE {optimize}: exit={result.returncode}\n{result.stderr}")
        result=execute([linux_path(executable)])
        check(result.returncode==0 and not result.stderr,f"{optimize} runtime: {result.stderr}")
        actual=result.stdout.splitlines()
        check(actual[:-1]==expected,"entire exact trace including host-specific layout")
        found=re.fullmatch(r"CHECKS=(\d+) RESULT=OK",actual[-1])
        check(found is not None and int(found.group(1))>1000,"nonempty C boundary assertions")
        LOG.append(f"RUN {optimize}: exit={result.returncode}\n{result.stdout}{result.stderr}")
        print(f"[OK] {optimize}: {found.group(1)} C conditions, ASan/UBSan clean; full trace matches",flush=True)
    diagnostics = [(1,"read-only"),(2,"read-only"),(3,"array type"),
                   (4,"address of local variable"),(5,"incompatible pointer type"),(6,"sizeof.*array function parameter")]
    for case,pattern in diagnostics:
        result=execute(["gcc","-std=c11","-O0","-Wall","-Wextra","-Wpedantic","-Werror",
                        f"-DTEST_CASE={case}","-c",linux_path(SRC/"negative.c"),
                        "-o",linux_path(BUILD/f"rejected_{case}.o")])
        check(result.returncode!=0 and re.search(pattern,result.stderr,re.I|re.S) is not None,
              f"negative{case}: {result.returncode}: {result.stderr}")
        LOG.append(f"REJECT {case}: exit={result.returncode}\n{result.stderr}")
    print("[OK] six compile rejects; illegal objects never executed",flush=True)
    demo=BUILD/"demo.exe"
    compiled=execute(["gcc","-std=c11","-O0","-g","-Wall","-Wextra","-Wpedantic","-Werror",
                      "-fsanitize=address,undefined","-fno-sanitize-recover=all","-fno-pie","-no-pie",
                      linux_path(SRC/"demo.c"),linux_path(SRC/"data.c"),"-o",linux_path(demo)])
    check(compiled.returncode==0 and not compiled.stderr,"reader demo compile: "+compiled.stderr)
    shown=execute([linux_path(demo)])
    check(shown.returncode==0 and not shown.stderr,"reader demo sanitizer status")
    check(shown.stdout.splitlines()==["capture status=-3 count=3","CH0 raw=4000 V=0.750",
          "CH2 raw=16000 V=3.000","CH3 raw=24000 V=4.500","01 02 FF 9C 01 02 03 04",
          "decoded CH2 raw=-100 tick=16909060"],"complete reader demo output")
    LOG.append("DEMO exit=0\n"+shown.stdout)
    print("[OK] reader demo: capture and wire encode/decode",flush=True)


def audit():
    text=(COURSE/"16_C指针、数组、结构体与数据表示.md").read_text(encoding="utf-8-sig")
    opening=text.split("## 本讲怎么走",1)[0]
    for term in ["前置","预计时间","一句话定位","本讲回答什么","本讲目标","目标达成","怎么学这一讲","真实验证"]:
        check(term in opening,"opening reader contract")
    check(len(re.findall(r"^## \d+\. ",text,re.M))==12,"twelve system sections")
    check(len(re.findall(r"^下一站：",text,re.M))==12,"twelve next stops")
    heads=re.findall(r"^\*\*Q16-(\d{2})：",text,re.M)
    check(heads==[f"{i:02d}" for i in range(1,15)],"fourteen unique complete heads")
    check(text.count("**参考答案：**")==14,"flat answers")
    check(len(re.findall(r"^- \[ \]",text,re.M))==5,"five behavioral targets")
    check(text.count("```")%2==0,"paired fences")
    for token in ["<details>","“","”","待回填","\\(","\\["]:
        check(token not in text,"format hygiene")
    check(not re.search(r"(?:^|[，。：\s])同上",text,re.M),"no shortened problem head")
    snippets=re.findall(r"<!-- snippet:(\w+) -->\s*```c\n(.*?)```",text,re.S)
    expected=set("pointer reset_copy redirect const_pointers array matrix alias overlap string format struct_copy read_raw capture encode decode reuse_function".split())
    check({name for name,_ in snippets}==expected and len(snippets)==len(expected),"16exact snippet markers, not vacuous match")
    codes="\n".join((SRC/n).read_text(encoding="utf-8") for n in ["test_data.c","data.c"])
    normalize=lambda s:"\n".join(line.strip() for line in s.strip().splitlines())
    for name,body in snippets:
        found=re.search(rf"// BEGIN:{name}\n(.*?)// END:{name}",codes,re.S)
        check(found is not None,"matching compiled block")
        check(normalize(found.group(1))==normalize(body),"literal code agrees: "+name)
    h=(SRC/"data.h").read_text(encoding="utf-8").split("\n",1)[1].strip()
    check(h in text,"complete header displayed")
    demo=(SRC/"demo.c").read_text(encoding="utf-8").split("\n",1)[1].strip()
    check(demo in text,"complete tested reader demo displayed")
    images=re.findall(r"!\[[^\]]*\]\(([^)]+)\)",text)
    check(len(images)==4 and len(set(images))==4,"four separate pictures")
    for image in images:
        check((COURSE/image).is_file(),"image exists")
    guide=(COURSE/"00_导览.md").read_text(encoding="utf-8-sig")
    plan=(COURSE/"PLAN.md").read_text(encoding="utf-8-sig")
    aa=(COURSE/"AA_一览.md").read_text(encoding="utf-8-sig")
    check("状态：16/80" in guide,"course progress")
    check(re.search(r"\| 16 \| C 指针、数组、结构体与数据表示.*\| 已写 \|",plan) is not None,"outline progress")
    check(plan.count("### 4.16 第 16 讲")==1,"one existing cognitive chain")
    for term in ["指针","数组转换","字符串","序列化","对齐"]:
        check(term in aa,"dictionary support")
    for term in ["01 02 FF 9C 01 02 03 04","非空","容量","寿命","N1570","未上板"]:
        check(term in text,"specific boundary/fixture")
    check(hashlib.sha256((COURSE/"sources/lec15/n1570.pdf").read_bytes()).hexdigest()==
          "208969fec021e4f4ce87a1873765298c73e7bbb5209b1c5868967c7adfc8492e","old standard source untouched")
    print("[OK] document: snippet equality, interfaces, source identity, links and3coursefiles",flush=True)


def main():
    if os.name=="nt":
        sys.stdout.reconfigure(encoding="gbk",errors="backslashreplace",line_buffering=True)
    p=argparse.ArgumentParser()
    p.add_argument("--audit",action="store_true")
    p.add_argument("--doc-only",action="store_true",help="不编译，仅只读核文档")
    p.add_argument("--record",action="store_true",help="第一次保存输出，拒绝覆盖")
    args=p.parse_args()
    record=COURSE/"sources/lec16/run_results.txt"
    if args.record and record.exists():
        raise FileExistsError("原始记录已经存在，拒绝覆盖")
    start=time.perf_counter()
    if not args.doc_only:
        runtime_checks()
    runtime=COUNT
    if args.audit or args.doc_only:
        audit()
    if args.record:
        record.parent.mkdir(parents=True,exist_ok=True)
        with record.open("x",encoding="utf-8") as f:
            f.write("\n".join(LOG))
    print(f"[OK] run_driver_checks={runtime}; document_checks={COUNT-runtime}; total={COUNT}; seconds={time.perf_counter()-start:.2f}")
    print("LIMIT: hostC11 tests, not hardware; generated executable stays in _build_lec16 pending cleanup")


if __name__=="__main__":
    main()
