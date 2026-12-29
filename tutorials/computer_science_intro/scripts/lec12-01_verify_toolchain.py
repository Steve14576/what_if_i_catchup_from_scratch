# 规模纪律：七组小实验，目标 < 3 秒。
# 第 12 讲（开发环境与工具链）正文引用的全部行为断言。
#   EXP1 绝对路径与相对路径
#   EXP2 命令、参数与退出码
#   EXP3 标准输出 / 标准错误与重定向
#   EXP4 环境变量与 PATH 查找
#   EXP5 文件权限位
#   EXP6 依赖与版本（importlib.metadata）
#   EXP7 版本控制工具与仓库结构（只读）
import importlib.metadata as md
import os
import shutil
import stat
import subprocess
import sys

print("=== EXP1: 绝对路径与相对路径 ===")
print(f"当前工作目录 cwd = {os.getcwd()}")
rel = "scripts/lec12-01_verify_toolchain.py"
print(f"相对路径 {rel} 解析成绝对路径 = {os.path.abspath(rel)}")
print(f"上一层目录 = {os.path.dirname(os.path.abspath(rel))}")
print("check -> " + str(os.path.isabs(os.path.abspath(rel))
                          and os.path.exists(os.path.abspath(rel))))

print()
print("=== EXP2: 命令、参数与退出码 ===")
r_ok = subprocess.run([sys.executable, "-c", "print('hi')"],
                      capture_output=True, text=True)
r_bad = subprocess.run([sys.executable, "-c", "raise SystemExit(3)"],
                       capture_output=True, text=True)
print(f"正常命令：returncode={r_ok.returncode}，stdout={r_ok.stdout.strip()!r}")
print(f"失败命令：returncode={r_bad.returncode}，stdout={r_bad.stdout.strip()!r}")
print("check -> " + str(r_ok.returncode == 0 and r_bad.returncode == 3))

print()
print("=== EXP3: 标准输出 / 标准错误与重定向 ===")
r = subprocess.run(
    [sys.executable, "-c",
     "import sys; print('到标准输出'); print('到标准错误', file=sys.stderr)"],
    capture_output=True, text=True)
print(f"stdout = {r.stdout.strip()!r}")
print(f"stderr = {r.stderr.strip()!r}")
print("check -> " + str("标准输出" in r.stdout and "标准错误" in r.stderr))

print()
print("=== EXP4: 环境变量与 PATH 查找 ===")
print(f"PATH 的前 80 个字符 = {os.environ.get('PATH', '')[:80]}")
for name in ("python", "git"):
    print(f"which({name!r}) = {shutil.which(name)}")
old = os.environ.get("MY_TMP_VAR")
os.environ["MY_TMP_VAR"] = "临时值"
print(f"刚设置的环境变量 = {os.environ['MY_TMP_VAR']!r}")
print("check -> " + str(os.environ["MY_TMP_VAR"] == "临时值"
                          and (old is None or old == "临时值")))

print()
print("=== EXP5: 文件权限位 ===")
p = os.path.abspath(__file__)
mode = os.stat(p).st_mode
print(f"{os.path.basename(p)} 的权限八进制 = {stat.S_IMODE(mode):o}")
print(f"属主可读 = {bool(mode & stat.S_IRUSR)}；"
      f"属主可写 = {bool(mode & stat.S_IWUSR)}；"
      f"属主可执行 = {bool(mode & stat.S_IXUSR)}")
print("check -> " + str(bool(mode & stat.S_IRUSR)))

print()
print("=== EXP6: 依赖与版本 ===")
for pkg in ("pip",):
    try:
        print(f"{pkg} 版本 = {md.version(pkg)}")
    except md.PackageNotFoundError:
        print(f"{pkg} 未安装")
print(f"本解释器版本 = {sys.version.split()[0]}")
print(f"当前解释器路径 = {sys.executable}")
print("check -> " + str(sys.version_info >= (3, 8)))

print()
print("=== EXP7: 版本控制工具与仓库结构（只读） ===")
git = shutil.which("git")
print(f"which('git') = {git}")
if git:
    v = subprocess.run([git, "--version"], capture_output=True, text=True)
    print(f"git --version -> {v.stdout.strip()}")
print(f"当前目录是否已是仓库（存在 .git）= {os.path.isdir('.git')}")
print("check -> " + str(git is None or "git version" in v.stdout))
