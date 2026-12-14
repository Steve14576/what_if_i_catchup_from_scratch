#!/usr/bin/env bash
# lec20-01_verify_exposure.sh
# 20 讲「防火墙与暴露面」真机验证（L1 部分：本机暴露面与工具现状）。
# 防火墙规则本身是 L2 步骤：本机 WSL 未装 nft/ufw 且无 sudo，不改本机规则。
# 规模纪律：全部只读查询，< 5 秒。
# 运行：bash scripts/lec20-01_verify_exposure.sh

set -u

echo "=== 1. TOOLS INSTALLED? ==="
for t in nft iptables ip6tables ufw fail2ban-client sshd; do
  if command -v "$t" >/dev/null 2>&1; then echo "$t: yes"; else echo "$t: no"; fi
done

echo
echo "=== 2. CONFIG FILES ==="
ls -l /etc/nftables.conf 2>&1
ls -d /etc/ufw 2>&1

echo
echo "=== 3. SERVICE STATES ==="
echo -n "ufw: "; systemctl is-active ufw 2>&1
echo -n "fail2ban: "; systemctl is-active fail2ban 2>&1

echo
echo "=== 4. sudo -n ==="
sudo -n true 2>&1
echo "sudo -n exit=$?"

echo
echo "=== 5. KERNEL MODULES ==="
lsmod 2>/dev/null | grep -E 'nf_tables|ip_tables|netfilter' | head -5

echo
echo "=== 6. EXPOSURE: ss -tln ==="
ss -tln 2>&1 | head -6
