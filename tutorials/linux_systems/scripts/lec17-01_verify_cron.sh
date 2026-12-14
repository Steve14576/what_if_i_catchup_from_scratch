#!/usr/bin/env bash
# lec17-01_verify_cron.sh
# 17 讲「定时与自动化」真机验证：crontab、/etc/cron.d、/etc/crontab、timer、
# PATH 对比、退出码、set -e、幂等、flock。
# 规模纪律：只读查询 + 一个临时目录 + 一个 1.2 秒的锁实验，< 10 秒。
# 运行：bash scripts/lec17-01_verify_cron.sh

set -u

echo "=== 1. USER CRONTAB ==="
crontab -l 2>&1
ls -ld /var/spool/cron/crontabs 2>&1

echo
echo "=== 2. SYSTEM CRON DIRS ==="
ls /etc/cron.d 2>&1
echo "---"
ls /etc/cron.daily 2>&1

echo
echo "=== 3. /etc/crontab (excerpt) ==="
head -22 /etc/crontab 2>&1

echo
echo "=== 4. TIMERS ==="
systemctl list-timers --all --no-pager 2>&1 | head -10

echo
echo "=== 5. logrotate.timer ==="
systemctl cat logrotate.timer 2>&1 | head -14

echo
echo "=== 6. TOOLS / CRON SERVICE ==="
for t in at flock cron crontab; do
  if command -v "$t" >/dev/null 2>&1; then echo "$t: yes"; else echo "$t: no"; fi
done
echo -n "cron service: "
systemctl is-active cron 2>&1

echo
echo "=== 7. PATH COMPARISON ==="
echo "shell PATH entries: $(echo "$PATH" | tr ':' '\n' | wc -l)"
env -i PATH=/usr/bin:/bin bash -c 'echo "minimal PATH: $PATH"'

echo
echo "=== 8. EXIT CODES ==="
bash -c 'exit 3'; echo "exit 3 -> $?"
bash -c 'true';   echo "true   -> $?"

echo
echo "=== 9. set -e ==="
bash -c 'set -e; echo start; false; echo NOT-REACHED'
echo "  (with set -e) exit=$?"
bash -c 'echo start; false; echo still-running'
echo "  (without set -e) exit=$?"

echo
echo "=== 10. IDEMPOTENT vs NAIVE APPEND ==="
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cd "$TMP" || exit 1
cat > add.sh <<'EOF'
#!/usr/bin/env bash
f="$1"
grep -qxF "line1" "$f" 2>/dev/null || echo "line1" >> "$f"
EOF
bash add.sh out.txt
bash add.sh out.txt
bash add.sh out.txt
echo "idempotent out.txt lines after 3 runs: $(wc -l < out.txt)"
for i in 1 2 3; do echo "line1" >> naive.txt; done
echo "naive naive.txt lines after 3 runs: $(wc -l < naive.txt)"

echo
echo "=== 11. FLOCK NON-BLOCKING ==="
flock -n /tmp/lec17.lock -c 'sleep 1.2' &
sleep 0.2
flock -n /tmp/lec17.lock -c 'echo second-got-lock'; echo "second exit=$?"
wait
flock -n /tmp/lec17.lock -c 'echo third-got-lock'; echo "third exit=$?"
rm -f /tmp/lec17.lock
