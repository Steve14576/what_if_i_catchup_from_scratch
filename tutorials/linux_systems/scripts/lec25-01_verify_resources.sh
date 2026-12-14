#!/usr/bin/env bash
# lec25-01_verify_resources.sh
# 25 讲「资源与稳定性」真机验证（L1 部分）：
# free、swap、nproc/uptime、cgroup v2、systemctl show 限额、cgtop、cgls、vmstat、工具。
# 给 unit 写限额并重启、制造 OOM 为 L2（本机无 sudo，不动本机服务）。
# 规模纪律：只读查询 + vmstat 1 2（约 2 秒），< 15 秒。
# 运行：bash scripts/lec25-01_verify_resources.sh

set -u

echo "=== 1. free -h AND /proc/meminfo ==="
free -h
head -4 /proc/meminfo

echo
echo "=== 2. SWAP AND SWAPPINESS ==="
swapon --show 2>&1
cat /proc/sys/vm/swappiness 2>&1

echo
echo "=== 3. NPROC / UPTIME / LOADAVG ==="
echo "nproc=$(nproc)"
uptime
cat /proc/loadavg

echo
echo "=== 4. CGROUP v2 CONTROLLERS ==="
cat /sys/fs/cgroup/cgroup.controllers 2>&1

echo
echo "=== 5. UNIT LIMITS (cron) ==="
systemctl show cron -p MemoryCurrent,MemoryMax,TasksMax,CPUQuotaPerSecUSec 2>&1

echo
echo "=== 6. systemd-cgtop (1 iteration) ==="
systemd-cgtop --iterations=1 -n 4 2>&1 | head -10

echo
echo "=== 7. systemd-cgls (excerpt) ==="
systemd-cgls 2>&1 | head -12

echo
echo "=== 8. vmstat 1 2 ==="
vmstat 1 2 2>&1 | tail -3

echo
echo "=== 9. TOOLS ==="
for t in systemd-cgls systemd-cgtop vmstat top ps free; do
  if command -v "$t" >/dev/null 2>&1; then echo "$t: yes"; else echo "$t: no"; fi
done
