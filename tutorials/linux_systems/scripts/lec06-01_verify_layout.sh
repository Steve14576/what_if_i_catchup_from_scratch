#!/usr/bin/env bash
# lec06-01_verify_layout.sh
# 06 讲「安装与磁盘布局」的真机验证：在你现有的机器上认出布局。
# 规模纪律：四条只读命令，目标 < 3 秒。
# 运行：bash scripts/lec06-01_verify_layout.sh
# 输出一律 ASCII 为主；/etc/fstab 的内容原样输出。

set -u

echo "=== 1. PARTITIONS AND FILESYSTEMS: lsblk -f ==="
lsblk -f

echo
echo "=== 2. WHAT THE SYSTEM PLANS TO MOUNT: /etc/fstab ==="
cat /etc/fstab

echo
echo "=== 3. MEMORY AND SWAP: free -h ==="
free -h

echo
echo "=== 4. WHERE SWAP LIVES: swapon --show ==="
swapon --show

echo
echo "=== EXPECTED ==="
echo "[1] each disk or partition with FSTYPE / UUID / MOUNTPOINTS"
echo "[2] on a normal distro: real mount entries; on WSL: only a comment line"
echo "[3] a Swap row: total / used / free"
echo "[4] swap backed by a partition or a file (TYPE column)"
