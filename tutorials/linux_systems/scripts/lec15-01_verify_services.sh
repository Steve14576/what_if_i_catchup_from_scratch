#!/usr/bin/env bash
# lec15-01_verify_services.sh
# 15 讲「服务与开机」的真机验证：unit 文件、enable/start、运行时值、target 组成。
# 规模纪律：目标是只读查询，< 5 秒。
# 运行：bash scripts/lec15-01_verify_services.sh

set -u

echo "=== 1. READ A UNIT FILE: systemctl cat cron ==="
systemctl cat cron 2>&1 | head -25

echo
echo "=== 2. TWO INDEPENDENT BITS: enabled vs active ==="
echo -n "is-enabled cron: "; systemctl is-enabled cron 2>&1
echo -n "is-active  cron: "; systemctl is-active cron 2>&1

echo
echo "=== 3. RUNTIME VALUES: systemctl show ==="
systemctl show cron -p MainPID,ExecMainStatus,Restart,FragmentPath 2>&1

echo
echo "=== 4. WHAT enable CREATED: links in multi-user.target.wants ==="
ls -l /etc/systemd/system/multi-user.target.wants/ 2>&1 | head -8

echo
echo "=== 5. WHAT multi-user.target CONTAINS ==="
systemctl list-dependencies --plain multi-user.target 2>&1 | head -12

echo
echo "=== 6. HOW MANY UNITS SHIP WITH PACKAGES ==="
ls /usr/lib/systemd/system/ 2>/dev/null | wc -l
