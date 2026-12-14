#!/usr/bin/env bash
# lec14-01_verify_procs.sh
# 14 讲「进程与信号」的真机验证：进程表、状态、信号、ulimit、内存。
# 规模纪律：目标 < 5 秒。
# 运行：bash scripts/lec14-01_verify_procs.sh

set -u

echo "=== 1. PROCESS TABLE (first 12) ==="
ps -eo pid,ppid,stat,comm | head -12

echo
echo "=== 2. PROCESS TREE FROM THIS SHELL ==="
pstree -p $$ 2>/dev/null | head -6 || echo "pstree not installed"

echo
echo "=== 3. THIS SHELL'S OWN PID/STAT ==="
ps -o pid,ppid,stat,comm $$

echo
echo "=== 4. TERM: START A SLEEPER, THEN KILL IT ==="
sleep 60 &
P=$!
echo "started pid=$P stat=$(ps -o stat= -p $P)"
sleep 0.2
kill -TERM "$P"
wait "$P" 2>/dev/null
echo "exit code after TERM = $?  (128 + 15 = 143)"

echo
echo "=== 5. SIGNAL NAMES ==="
kill -l 15
kill -l 9

echo
echo "=== 6. ULIMIT ==="
ulimit -a

echo
echo "=== 7. MEMORY ==="
head -3 /proc/meminfo

echo
echo "=== 8. OOM KILLER LOG (if any) ==="
dmesg 2>/dev/null | grep -i -E 'oom|killed process' | tail -3 || echo "no OOM lines (or dmesg not permitted)"
