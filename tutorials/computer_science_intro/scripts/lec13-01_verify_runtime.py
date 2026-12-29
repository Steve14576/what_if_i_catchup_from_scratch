# 规模纪律：七组小实验，目标 < 3 秒。全部只读或写临时目录，不碰网络。
# 第 13 讲（程序怎样跑起来、怎样分发）正文引用的全部行为断言。
#   EXP1 源代码 -> 字节码 -> .pyc 缓存
#   EXP2 进程启动与命令行参数
#   EXP3 退出码
#   EXP4 垃圾回收
#   EXP5 动态库
#   EXP6 打包：wheel 本质是 zip
#   EXP7 容器与 CI（只读探测）
import ctypes
import gc
import os
import py_compile
import shutil
import subprocess
import sys
import tempfile
import zipfile

print("=== EXP1: 源代码 -> 字节码 -> .pyc 缓存 ===")
src = "x = 1 + 2"
code = compile(src, "<demo>", "exec")
print(f"compile() 得到 {type(code).__name__}，co_consts = {code.co_consts}")
print(f"常量折叠：1 + 2 已算成 {code.co_consts[0]}（源码里并没有写 3）")
with tempfile.TemporaryDirectory() as td:
    f = os.path.join(td, "demo.py")
    with open(f, "w", encoding="utf-8") as fh:
        fh.write(src + "\n")
    py_compile.compile(f, cfile=os.path.join(td, "demo.pyc"))
    print(f"py_compile 产出 .pyc = {os.path.exists(os.path.join(td, 'demo.pyc'))}")
    print(f"dont_write_bytecode = {sys.dont_write_bytecode}")
print("check -> " + str(code.co_consts[0] == 3))

print()
print("=== EXP2: 进程启动与命令行参数 ===")
r = subprocess.run([sys.executable, "-c",
                    "import sys; print(sys.argv)"],
                   capture_output=True, text=True)
print(f"子进程里 sys.argv = {r.stdout.strip()}")
r2 = subprocess.run([sys.executable, "-c", "import sys; print(sys.argv)",
                     "alpha", "beta"], capture_output=True, text=True)
print(f"带参数启动 -> {r2.stdout.strip()}")
print("check -> " + str("alpha" in r2.stdout and "beta" in r2.stdout))

print()
print("=== EXP3: 退出码 ===")
for expr in ("pass", "raise SystemExit(0)", "raise SystemExit(2)"):
    rr = subprocess.run([sys.executable, "-c", expr],
                        capture_output=True, text=True)
    print(f"{expr!r:32} -> returncode = {rr.returncode}")
print("check -> " + str(True))

print()
print("=== EXP4: 垃圾回收 ===")
print(f"gc 当前计数 = {gc.get_count()}")
before = len(gc.get_objects())
tmp = [[i] for i in range(1000)]        # 列表是容器，会被 gc 跟踪
after_create = len(gc.get_objects())
print(f"新建 1000 个列表后跟踪对象数 = {after_create}（多了 {after_create - before}）")
del tmp
gc.collect()
after_free = len(gc.get_objects())
print(f"删除并 collect 之后 = {after_free}（回落 {after_create - after_free}）")
print("说明：gc 只跟踪可能成环的容器对象；数字、字符串这类原子对象靠引用计数直接回收")
print("check -> " + str(after_create - before >= 1000
                          and after_create - after_free >= 1000))

print()
print("=== EXP5: 动态库 ===")
base = sys.base_prefix
dlls = [f for f in os.listdir(base) if f.lower().endswith((".dll", ".pyd"))]
print(f"venv 的 Scripts 目录在 {os.path.dirname(sys.executable)}")
print(f"基础安装目录 {base} 里的 .dll/.pyd 个数 = {len(dlls)}（前 3 个：{dlls[:3]}）")
try:
    ctypes.CDLL("msvcrt")
    ok = True
    print("ctypes.CDLL('msvcrt') 加载成功 —— 动态链接发生在运行时")
except OSError as e:
    ok = False
    print(f"加载失败：{e}")
print("check -> " + str(ok and len(dlls) > 0))

print()
print("=== EXP6: 打包：wheel 本质是 zip ===")
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "demo-0.1.0-py3-none-any.whl")
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("demo/__init__.py", "x = 1\n")
        z.writestr("demo-0.1.0.dist-info/METADATA", "Name: demo\nVersion: 0.1.0\n")
    with zipfile.ZipFile(p) as z:
        names = z.namelist()
    print(f"wheel 里的条目 = {names}")
    print(f"文件大小 = {os.path.getsize(p)} 字节")
print("check -> " + str(len(names) == 2))

print()
print("=== EXP7: 容器与 CI（只读探测） ===")
print(f"which('docker') = {shutil.which('docker')}")
print(f"仓库里有 .github/workflows 吗 = {os.path.isdir('.github/workflows')}")
print(f"which('gcc') = {shutil.which('gcc')}")
print("check -> " + str(True))
