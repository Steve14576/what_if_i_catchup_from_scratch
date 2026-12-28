#!/usr/bin/env bash
# lec26-01_verify_triage.sh
# 26 讲「分层排障法」的真机验证：一个症状按检查序列走一遍。
# 规模纪律：全部只读，目标 < 5 秒。

set -u

echo "=== SYMPTOM: cannot reach http://127.0.0.1/ ==="
echo
echo "--- step 1: is anything listening on 80/443? (ss) ---"
ss -tlnp 2>/dev/null | grep -E ':(80|443) ' || echo "no listener on 80/443"

echo
echo "--- step 2: is the service known? (systemctl) ---"
systemctl is-active nginx 2>&1 || true
systemctl status nginx --no-pager 2>&1 | head -2

echo
echo "--- step 3: try to connect directly (curl) ---"
out=$(curl -sS --max-time 3 http://127.0.0.1:80 2>&1); rc=$?
echo "output: ${out}"
echo "curl exit code: ${rc}"

echo
echo "=== CONCLUSION ==="
echo "no unit -> not installed; no listener -> nothing to answer; curl refused -> consistent."
echo "This is NOT a firewall problem: a firewall drop would time out, not refuse."
