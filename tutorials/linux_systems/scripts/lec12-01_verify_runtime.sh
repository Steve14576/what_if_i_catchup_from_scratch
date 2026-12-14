#!/usr/bin/env bash
# lec12-01_verify_runtime.sh
# 12 讲「语言运行时与环境」的真机验证：PATH 里是哪个 python、venv 改了什么、shell 启动文件。
# 规模纪律：全部在 mktemp 建的临时目录里做，结束时删掉；目标 < 10 秒。
# 运行：bash scripts/lec12-01_verify_runtime.sh
# 不装任何包；venv 用 --without-pip，因为本机没装 python3-venv。

set -u

WORK=$(mktemp -d /tmp/lec12.XXXXXX)
VENV="$WORK/venv"

echo "=== 1. WHICH PYTHON IS ON PATH ==="
type -a python3 2>&1
echo "--- is there a bare 'python'? ---"
command -v python || echo "no 'python' on PATH"

echo
echo "=== 2. WHAT python3 ACTUALLY IS ==="
ls -l /usr/bin/python3
echo "--- resolves to ---"
readlink -f /usr/bin/python3
python3 --version

echo
echo "=== 3. /bin AND /usr/bin ==="
ls -ld /bin /usr/bin

echo
echo "=== 4. THE PATH ==="
echo "--- first 160 chars ---"
printenv PATH | cut -c1-160
echo "--- total entries ---"
printenv PATH | tr ':' '\n' | wc -l
echo "--- entries under /mnt/c (Windows) ---"
printenv PATH | tr ':' '\n' | grep -c '^/mnt/c'

echo
echo "=== 5. CREATE A VENV, THE PLAIN WAY ==="
python3 -m venv "$WORK/plain" 2>&1 | head -3 || true
echo "--- what got created anyway ---"
ls "$WORK/plain" 2>&1 | head

echo
echo "=== 6. CREATE A VENV WITHOUT PIP ==="
python3 -m venv --without-pip "$VENV" && echo "created"
ls "$VENV/bin"
echo "--- pyvenv.cfg ---"
cat "$VENV/pyvenv.cfg"

echo
echo "=== 7. WHAT ACTIVATION CHANGES ==="
echo "--- before ---"
command -v python3
echo "--- activate ---"
set +u
# shellcheck disable=SC1091
source "$VENV/bin/activate"
command -v python3
echo "VIRTUAL_ENV=$VIRTUAL_ENV"
python3 -c 'import sys; print("sys.prefix     =", sys.prefix)'
python3 -c 'import sys; print("sys.executable =", sys.executable)'
deactivate
set -u
echo "--- after deactivate ---"
command -v python3

echo
echo "=== 8. SHELL STARTUP FILES ==="
echo "--- /etc/profile.d ---"
ls /etc/profile.d/
echo "--- home dotfiles ---"
ls -a ~ | grep -E '^\.(bashrc|profile|bash_logout|bash_profile)$'
echo "--- does ~/.bash_profile exist? ---"
test -f ~/.bash_profile && echo "yes" || echo "no"

echo
echo "=== 9. CLEAN UP ==="
cd /
rm -rf "$WORK"
echo "removed $WORK"
