#!/usr/bin/env bash
# lec23-01_verify_storage.sh
# 23 讲「存储与挂载」真机验证（L1 部分）：
# lsblk -f、df -hT、df -i、/etc/fstab、findmnt /、findmnt -l、du、lsof +L1、工具可用性。
# 挂载/卸载/fsck/扩容为 L2 步骤（本机 WSL 无 sudo，不改挂载）。
# 规模纪律：只读查询 + 一次 du 顶层扫描，< 15 秒。
# 运行：bash scripts/lec23-01_verify_storage.sh

set -u

echo "=== 1. lsblk -f ==="
lsblk -f 2>&1 | head -10

echo
echo "=== 2. df -hT (excerpt) ==="
df -hT 2>&1 | head -10

echo
echo "=== 3. df -i (root) ==="
df -i 2>&1 | grep -E 'Filesystem|/dev/sd' | head -4

echo
echo "=== 4. /etc/fstab ==="
cat /etc/fstab 2>&1

echo
echo "=== 5. findmnt / ==="
findmnt -o TARGET,SOURCE,FSTYPE,OPTIONS / 2>&1

echo
echo "=== 6. findmnt -l (excerpt) ==="
findmnt -l -o TARGET,SOURCE,FSTYPE,OPTIONS 2>&1 | head -8

echo
echo "=== 7. du top-level ==="
du -xhd 1 / 2>/dev/null | sort -h | tail -8

echo
echo "=== 8. deleted-but-open files (lsof +L1) ==="
lsof +L1 2>/dev/null | head -5

echo
echo "=== 9. TOOLS ==="
for t in lsblk findmnt blkid fsck e2fsck resize2fs growpart lsof fuser dumpe2fs xfs_growfs; do
  if command -v "$t" >/dev/null 2>&1; then echo "$t: yes"; else echo "$t: no"; fi
done
