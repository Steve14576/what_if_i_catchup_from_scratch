#!/usr/bin/env bash
# lec16-01_verify_logs.sh
# 16 讲「日志与观测」的真机验证：输出流、重定向顺序、管道、grep、
# journalctl、dmesg、logrotate、观测工具可用性。
# 规模纪律：只读查询 + 一个临时目录实验，< 10 秒。
# 运行：bash scripts/lec16-01_verify_logs.sh

set -u

TMP="$(mktemp -d)"
cleanup() { rm -rf "$TMP"; }
trap cleanup EXIT
cd "$TMP" || exit 1

echo "=== 1. STDOUT vs STDERR ==="
ls /nonexistent > out.txt 2> err.txt
echo "out.txt bytes: $(wc -c < out.txt)  err.txt lines: $(wc -l < err.txt)"
cat err.txt

echo
echo "=== 2. > f 2>&1  vs  2>&1 > f ==="
ls /nonexistent > f1.txt 2>&1
echo "f1.txt ( > f 2>&1 ) lines: $(wc -l < f1.txt)"
ls /nonexistent 2>&1 > f2.txt
echo "f2.txt ( 2>&1 > f ) bytes: $(wc -c < f2.txt)   (the error above went to the screen)"

echo
echo "=== 3. PIPE TAKES STDOUT ONLY ==="
echo -n "ls /nonexistent 2>/dev/null | wc -l = "
ls /nonexistent 2>/dev/null | wc -l
echo -n "ls /nonexistent 2>&1 | wc -l = "
ls /nonexistent 2>&1 | wc -l

echo
echo "=== 4. GREP COUNT ON JOURNAL ==="
echo -n "grep -c CRON = "
journalctl -u cron --no-pager 2>/dev/null | grep -c "CRON"

echo
echo "=== 5. journalctl -u cron -n 5 ==="
journalctl -u cron -n 5 --no-pager 2>&1 | tail -8

echo
echo "=== 6. JOURNAL PERSISTENCE AND SIZE ==="
ls -ld /var/log/journal 2>&1
journalctl --disk-usage 2>&1
echo -n "journalctl -b lines = "
journalctl -b --no-pager 2>/dev/null | wc -l
journalctl --list-boots --no-pager 2>&1 | tail -3

echo
echo "=== 7. journalctl -p err -n 3 ==="
journalctl -p err -n 3 --no-pager 2>&1 | tail -5

echo
echo "=== 8. DMESG / LOGROTATE / ROTATED FILES ==="
dmesg 2>&1 | tail -3
echo "--- /etc/logrotate.d/apt ---"
cat /etc/logrotate.d/apt
echo "--- /var/log/auth.log* ---"
ls -l /var/log/auth.log* 2>/dev/null
echo -n "files in /etc/logrotate.d: "
ls /etc/logrotate.d 2>/dev/null | wc -l

echo
echo "=== 9. TOOLS AVAILABLE ==="
for t in ss lsof iostat htop free df du; do
  if command -v "$t" >/dev/null 2>&1; then echo "$t: yes"; else echo "$t: no"; fi
done
