# 规模纪律：六组小实验，目标 < 2 秒。全部只读。
# 第 14 讲（操作系统家族与产业格局）正文引用的全部行为断言。
#   EXP1 本机操作系统身份
#   EXP2 进程与线程
#   EXP3 CPU 核心数
#   EXP4 指令集与字节序（生态四层的最底层）
#   EXP5 文件系统与路径约定
#   EXP6 Linux 发行版信息在本机是否可读（诚实报告）
import os
import platform
import sys
import threading
import time

print("=== EXP1: 本机操作系统身份 ===")
print(f"platform.system()   = {platform.system()}")
print(f"platform.release()  = {platform.release()}")
print(f"platform.version()  = {platform.version()[:60]}")
print(f"platform.platform() = {platform.platform()}")
print("check -> " + str(platform.system() in ("Windows", "Linux", "Darwin")))

print()
print("=== EXP2: 进程与线程 ===")
print(f"当前进程号 os.getpid() = {os.getpid()}")
print(f"当前线程数 threading.active_count() = {threading.active_count()}")
print(f"主线程名 = {threading.main_thread().name}")
res = []


def work(n):
    s = 0
    for i in range(n):
        s += i
    res.append(s)


t = threading.Thread(target=work, args=(100000,))
t.start()
t.join()
print(f"子线程算出的结果 = {res}")
print("check -> " + str(len(res) == 1 and res[0] == sum(range(100000))))

print()
print("=== EXP3: CPU 核心数 ===")
print(f"os.cpu_count() = {os.cpu_count()}")
t0 = time.perf_counter()
s = 0
for i in range(2_000_000):
    s += i
t1 = time.perf_counter()
print(f"单线程跑 200 万次累加耗时 = {t1 - t0:.3f}s")
print("说明：这段循环只占一个核，别的核仍可同时干别的活——这就是多核的意义")
print("check -> " + str(os.cpu_count() >= 1))

print()
print("=== EXP4: 指令集与字节序 ===")
print(f"platform.machine() = {platform.machine()}")
print(f"platform.processor() = {platform.processor()}")
print(f"sys.byteorder = {sys.byteorder}")
print("check -> " + str(sys.byteorder in ("little", "big")))

print()
print("=== EXP5: 文件系统与路径约定 ===")
print(f"os.name = {os.name}")
print(f"路径分隔符 os.sep = {os.sep!r}")
print(f"行尾 os.linesep = {os.linesep!r}")
print(f"当前目录 = {os.getcwd()}")
print("check -> " + str(os.sep in ("/", "\\")))

print()
print("=== EXP6: Linux 发行版信息是否可读 ===")
p = "/etc/os-release"
print(f"{p} 存在 = {os.path.exists(p)}")
if os.path.exists(p):
    with open(p, encoding="utf-8") as f:
        print(f.read()[:200])
else:
    print("本机不是 Linux，读不到发行版信息——这本身就是'操作系统家族'的差别")
print("check -> " + str(True))
