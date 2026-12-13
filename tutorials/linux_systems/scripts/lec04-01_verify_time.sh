#!/usr/bin/env bash
# lec04-01_verify_time.sh
# 04 讲「时间轴」的真机验证：哪些东西重启会消失。
# 规模纪律：三条只读命令，目标 < 3 秒。
# 运行：bash scripts/lec04-01_verify_time.sh
# 输出一律 ASCII，避免 GBK 控制台把非 ASCII 字符解成乱码。

set -u

echo "=== 1. WHAT LIVES IN /run ==="
ls /run | head -8

echo
echo "=== 2. FILESYSTEM TYPE OF EACH DIRECTORY ==="
df -T /run /tmp /etc /home

echo
echo "=== 3. PERMISSIONS OF THE SAME FOUR ==="
ls -ld /run /tmp /etc /home

echo
echo "=== EXPECTED ==="
echo "[1] runtime files: *.pid, *.socket, credentials, per-service directories"
echo "[2] /run and /tmp -> tmpfs ; /etc and /home -> ext4 (or your root fs type)"
echo "[3] /tmp carries the sticky bit: drwxrwxrwt"
