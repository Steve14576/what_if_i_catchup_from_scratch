#!/usr/bin/env bash
# lec03-02_verify_layers.sh
# 03 讲「四层结构」的真机验证：从命令里看见层。
# 规模纪律：四条只读命令，目标 < 3 秒。
# 运行：bash scripts/lec03-02_verify_layers.sh
# 输出一律 ASCII，避免 GBK 控制台把非 ASCII 字符解成乱码。

set -u

echo "=== 1. KERNEL LAYER: uname -r ==="
uname -r

echo
echo "=== 2. HARDWARE INFO THROUGH A KERNEL WINDOW ==="
head -8 /proc/cpuinfo

echo
echo "=== 3. SYSTEM LAYER: systemd version ==="
systemctl --version | head -1

echo
echo "=== 4. SYSTEM TOOLS IN /usr/sbin ==="
ls /usr/sbin | head -6

echo
echo "=== EXPECTED ==="
echo "[1] a kernel version string, e.g. 6.x.y"
echo "[2] CPU model and MHz; hardware info read through /proc"
echo "[3] systemd N (N.x-yubuntu...)"
echo "[4] administrative tools, often aa-* (AppArmor) on Ubuntu"
