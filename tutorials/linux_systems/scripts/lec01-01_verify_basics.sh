#!/usr/bin/env bash
# lec01-01_verify_basics.sh
# 01 讲「认识这台机器」的真机验证：先确认你在哪、命令从哪来，再把六类东西各点一遍。
# 规模纪律：全部只读，目标 < 5 秒。
# 运行：bash scripts/lec01-01_verify_basics.sh
# 输出一律 ASCII，避免 GBK 控制台把非 ASCII 字符解成乱码。

set -u

echo "=== 1. WHERE AM I ==="
cd ~ || exit 1
pwd

echo
echo "=== 2. PATH (first 6 entries) ==="
printenv PATH | tr ':' '\n' | head -6

echo
echo "=== 3. WHERE DOES A COMMAND COME FROM ==="
type ls
type cd

echo
echo "=== 4. FILE TREE: second level of / ==="
ls -1 /

echo
echo "=== 5. USER AND PERMISSION ==="
id

echo
echo "=== 6. PROCESS: pid / ppid / user / command ==="
ps -eo pid,ppid,user,comm

echo
echo "=== 7. SERVICE: what systemd is running ==="
systemctl list-units --type=service --state=running --no-pager --no-legend

echo
echo "=== 8a. STORAGE: filesystem usage ==="
df -h

echo
echo "=== 8b. MOUNT: target / source / fstype ==="
findmnt -o TARGET,SOURCE,FSTYPE --list --noheadings

echo
echo "=== 9. NETWORK ==="
ip -br a

echo
echo "=== 10. BLOCK DEVICES ==="
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT

echo
echo "=== 11. HOME ==="
cd ~ || exit 1
pwd

echo
echo "=== 12. MANUAL ==="
command -v man || echo "man not installed; use --help instead"

echo
echo "=== 13. FILE PERMISSIONS: who can read what ==="
ls -l /etc/hostname /etc/passwd /etc/shadow

echo
echo "=== 14. A DIRECTORY HOLDS MORE THAN PLAIN FILES ==="
ls -l /var/log | head -5

echo
echo "=== 15. WHO IS LISTENING ==="
ss -tlnp

echo
echo "=== EXPECTED ==="
echo "[1]  your home directory, e.g. /home/you"
echo "[2]  /usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:..."
echo "[3]  ls -> a path like /usr/bin/ls ; cd -> 'a shell builtin'"
echo "[4]  proc and sys present; step 8b shows fstype proc / sysfs"
echo "[5]  a group named sudo (Debian/Ubuntu) or wheel (RHEL)"
echo "[6]  at least one process runs as a non-root system user"
echo "[7]  every running service has a matching process in step 6"
echo "[8b] /run and /tmp are tmpfs -> in memory, gone after reboot"
echo "[9]  only one ethernet interface is UP and carries an address"
echo "[10] the root filesystem sits on one device, mounted at /"
echo "[11] same directory as step 1"
echo "[12] a path like /usr/bin/man"
echo "[13] hostname 644, passwd 644, shadow 640 owned by root:shadow"
echo "[14] the first line often starts with 'l' (a symlink)"
echo "[15] several LISTEN lines on port 53, different local addresses"
