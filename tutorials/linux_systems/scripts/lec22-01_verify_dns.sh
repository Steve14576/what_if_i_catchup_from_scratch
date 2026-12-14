#!/usr/bin/env bash
# lec22-01_verify_dns.sh
# 22 讲「域名与可达性」真机验证：getent hosts/ahosts、www、不存在域名、
# resolvectl query、nsswitch 与 resolv.conf、工具可用性。
# 规模纪律：只读查询，< 15 秒。
# 运行：bash scripts/lec22-01_verify_dns.sh

set -u

echo "=== 1. getent hosts vs getent ahosts ==="
getent hosts example.com 2>&1
echo "--- ahosts ---"
getent ahosts example.com 2>&1 | head -8

echo
echo "=== 2. www.example.com ==="
getent hosts www.example.com 2>&1

echo
echo "=== 3. NONEXISTENT DOMAIN ==="
getent hosts nonexistent-xyz.invalid 2>&1
echo "exit=$?"

echo
echo "=== 4. resolvectl query example.com ==="
resolvectl query example.com 2>&1 | head -14

echo
echo "=== 5. resolvectl query nonexistent ==="
resolvectl query nonexistent-xyz.invalid 2>&1 | head -5

echo
echo "=== 6. RESOLUTION ORDER AND NAMESERVER ==="
grep '^hosts' /etc/nsswitch.conf 2>&1
grep -v '^#' /etc/resolv.conf 2>&1 | grep -v '^$'

echo
echo "=== 7. TOOLS ==="
for t in dig nslookup host getent resolvectl; do
  if command -v "$t" >/dev/null 2>&1; then echo "$t: yes"; else echo "$t: no"; fi
done
