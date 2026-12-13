#!/usr/bin/env bash
# lec02-01_verify_map.sh
# 02 讲「这台机器由哪些部分组成」的真机验证：六类东西各点一遍。
# 规模纪律：全部只读，目标 < 5 秒。
# 运行：bash scripts/lec02-01_verify_map.sh
# 输出一律 ASCII，避免 GBK 控制台把非 ASCII 字符解成乱码。

set -u

echo "=== 1. FILE TREE: top level of / ==="
ls -1 /

echo
echo "=== 2. FILE PERMISSIONS: who can read what ==="
ls -l /etc/hostname /etc/passwd /etc/shadow

echo
echo "=== 3. A DIRECTORY HOLDS MORE THAN PLAIN FILES ==="
ls -l /var/log | head -5

echo
echo "=== 4. PROCESS: pid / ppid / user / command ==="
ps -eo pid,ppid,user,comm --sort=pid

echo
echo "=== 5. SERVICE: what systemd is running ==="
systemctl list-units --type=service --state=running --no-pager --no-legend

echo
echo "=== 6. USER AND PERMISSION: uid, gid, groups ==="
id

echo
echo "=== 7. WHO IS LISTENING ==="
ss -tlnp

echo
echo "=== 8. STORAGE: filesystem usage ==="
df -h

echo
echo "=== 9. MOUNT: target / source / fstype ==="
findmnt -o TARGET,SOURCE,FSTYPE --list --noheadings

echo
echo "=== 10. NETWORK: interfaces and addresses ==="
ip -br a

echo
echo "=== 11. BLOCK DEVICES: disk / partition / swap / mountpoint ==="
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT

echo
echo "=== EXPECTED ==="
echo "[1]  around twenty top-level directories, including etc, home, var, proc, sys"
echo "[2]  hostname 644, passwd 644, shadow 640 owned by root:shadow"
echo "[3]  the first line often starts with 'l' (a symlink)"
echo "[4]  at least one process runs as a non-root system user"
echo "[5]  every running service has a matching process in step 4"
echo "[6]  a group named sudo (Debian/Ubuntu) or wheel (RHEL)"
echo "[7]  several LISTEN lines on port 53, different local addresses"
echo "[8]  the root filesystem sits on one device, mounted at /"
echo "[9]  /run and /tmp are tmpfs -> in memory, gone after reboot"
echo "[10] only one ethernet interface is UP and carries an address"
echo "[11] the root filesystem sits on one device, mounted at /"
