#!/usr/bin/env bash
# lec01-01_verify_basics.sh
# 01 讲「认识 Linux 与命令行」的真机验证：六条只读命令。
# 规模纪律：目标 < 3 秒。
# 运行：bash scripts/lec01-01_verify_basics.sh
# 输出一律 ASCII，避免 GBK 控制台把非 ASCII 字符解成乱码。

set -u

echo "=== 1. WHERE AM I ==="
cd ~ || exit 1
pwd

echo
echo "=== 2. PATH (first 6 entries) ==="
printenv PATH | tr ':' '\n' | head -6

echo
echo "=== 3. WHERE DOES A COMMAND COME FROM ==="
type ls
type cd

echo
echo "=== 4. TOP LEVEL OF / ==="
ls -1 /

echo
echo "=== 5. HOME AFTER cd ~ ==="
cd ~ || exit 1
pwd

echo
echo "=== 6. MANUAL ==="
command -v man || echo "man not installed; use --help instead"

echo
echo "=== EXPECTED ==="
echo "[1] your home directory, e.g. /home/you"
echo "[2] /usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:..."
echo "[3] ls -> a path like /usr/bin/ls ; cd -> 'a shell builtin'"
echo "[4] around twenty directories, including etc, home, var, proc, sys"
echo "[5] same directory as step 1"
echo "[6] a path like /usr/bin/man"
