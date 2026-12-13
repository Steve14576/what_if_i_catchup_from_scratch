#!/usr/bin/env bash
# lec05-01_verify_three_questions.sh
# 05 讲「三问定位」的真机验证：同一个"没起来"，两种不同的答案。
# 规模纪律：四条只读命令，目标 < 3 秒。
# 运行：bash scripts/lec05-01_verify_three_questions.sh
# 输出一律 ASCII，避免 GBK 控制台把非 ASCII 字符解成乱码。

set -u

echo "=== 1. A SERVICE THAT IS RUNNING ==="
systemctl is-active cron

echo
echo "=== 2. A SERVICE THAT IS NOT ==="
systemctl is-active nginx || true

echo
echo "=== 3. WHY IT IS NOT: status ==="
systemctl status nginx --no-pager 2>&1 | head -5 || true

echo
echo "=== 4. A PATH THAT DOES NOT EXIST ==="
ls /nonexistent 2>&1 || true

echo
echo "=== EXPECTED ==="
echo "[1] active"
echo "[2] inactive (or failed, depending on the machine)"
echo "[3] 'Unit nginx.service could not be found.' -> not installed, not merely stopped"
echo "[4] 'No such file or directory' -> the path is wrong, not a permission issue"
