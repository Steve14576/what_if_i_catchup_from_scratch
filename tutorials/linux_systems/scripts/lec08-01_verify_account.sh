#!/usr/bin/env bash
# lec08-01_verify_account.sh
# 08 讲「首次进入与账户」的真机验证：身份、语言、时间。
# 规模纪律：六条只读命令，目标 < 3 秒。
# 运行：bash scripts/lec08-01_verify_account.sh
# 输出以 ASCII 为主；locale 与 hostnamectl 的内容原样输出。

set -u

echo "=== 1. WHO AM I ==="
whoami
id

echo
echo "=== 2. LOCALE ==="
locale

echo
echo "=== 3. TIME AND SYNC ==="
timedatectl

echo
echo "=== 4. HOSTNAME AND OS ==="
hostnamectl

echo
echo "=== 5. TIMEZONE SYMLINK ==="
ls -l /etc/localtime

echo
echo "=== EXPECTED ==="
echo "[1] uid starts at 1000 for a normal user; root is 0"
echo "[2] LANG ends with .UTF-8; LC_ALL usually empty"
echo "[3] a Time zone line, NTP service, and the synchronized flag"
echo "[4] Static hostname, OS version, kernel, architecture"
echo "[5] /etc/localtime is a symlink into /usr/share/zoneinfo/"
