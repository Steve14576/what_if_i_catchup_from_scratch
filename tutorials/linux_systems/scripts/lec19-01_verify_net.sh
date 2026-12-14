#!/usr/bin/env bash
# lec19-01_verify_net.sh
# 19 讲「网络基础」真机验证：地址、路由、DNS、端口、连通性、netns、工具可用性。
# 规模纪律：只读查询 + 1 次 ping + 1 次 curl，< 15 秒。
# 运行：bash scripts/lec19-01_verify_net.sh

set -u

echo "=== 1. ip -br addr ==="
ip -br addr 2>&1

echo
echo "=== 2. eth3 detail + hostname -I ==="
ip -4 addr show eth3 2>&1 | sed -n 1p
ip -4 addr show eth3 2>&1 | sed -n 3p
echo -n "hostname -I: "; hostname -I 2>&1

echo
echo "=== 3. ip route ==="
ip route 2>&1

echo
echo "=== 4. ip route get 8.8.8.8 ==="
ip route get 8.8.8.8 2>&1

echo
echo "=== 5. DNS CONFIG ==="
ls -l /etc/resolv.conf 2>&1
head -10 /etc/resolv.conf 2>&1
resolvectl status 2>&1 | head -5

echo
echo "=== 6. /etc/hosts AND getent ==="
head -8 /etc/hosts 2>&1
getent hosts example.com 2>&1

echo
echo "=== 7. PING ==="
ping -c 1 127.0.0.1 2>&1 | tail -2
ping -c 1 -W 2 8.8.8.8 2>&1 | tail -2

echo
echo "=== 8. CURL ==="
curl -sS -m 5 -o /dev/null -w "http_code=%{http_code}\n" http://example.com 2>&1
curl -v -m 5 -o /dev/null http://example.com 2>&1 | head -8

echo
echo "=== 9. ss -tln AND nc ==="
ss -tln 2>&1 | head -6
nc -z -v -w 2 127.0.0.1 53 2>&1
echo "nc 127.0.0.1:53 exit=$?"

echo
echo "=== 10. TOOLS ==="
for t in ip ss curl ping dig nslookup host traceroute tracepath nc; do
  if command -v "$t" >/dev/null 2>&1; then echo "$t: yes"; else echo "$t: no"; fi
done

echo
echo "=== 11. NETNS ==="
ip netns list 2>&1
ls /var/run/netns 2>&1
