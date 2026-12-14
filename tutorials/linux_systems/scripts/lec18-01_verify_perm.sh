#!/usr/bin/env bash
# lec18-01_verify_perm.sh
# 18 讲「权限模型与最小权限」真机验证：id、passwd/group/shadow 权限、
# sudoers/visudo、sudo -n、uid/euid、setuid 位、ping capability、AppArmor、服务 User=。
# 规模纪律：全部只读查询，< 10 秒。
# 运行：bash scripts/lec18-01_verify_perm.sh

set -u

echo "=== 1. WHO AM I: id ==="
id

echo
echo "=== 2. SYSTEM USERS IN /etc/passwd ==="
grep -E '^(root|nobody|www-data|syslog):' /etc/passwd

echo
echo "=== 3. FILE PERMS + READ /etc/shadow ==="
ls -l /etc/passwd /etc/shadow /etc/group
head -1 /etc/shadow 2>&1

echo
echo "=== 4. SUDO GROUP ==="
getent group sudo 2>&1

echo
echo "=== 5. SUDOERS / VISUDO ==="
ls -l /etc/sudoers 2>&1
echo "--- /etc/sudoers.d ---"
ls /etc/sudoers.d 2>&1
command -v visudo 2>&1

echo
echo "=== 6. sudo -n (non-interactive) ==="
sudo -n true 2>&1
echo "sudo -n exit=$?"

echo
echo "=== 7. PROCESS IDENTITY: uid vs euid ==="
ps -eo user,uid,euid,pid,comm 2>&1 | head -6

echo
echo "=== 8. MY OWN PROCESS ==="
ps -o pid,uid,euid,comm -p $$ 2>&1

echo
echo "=== 9. SETUID BINARIES ==="
ls -l /usr/bin/sudo /usr/bin/passwd /usr/bin/su 2>&1

echo
echo "=== 10. PING CAPABILITY ==="
ls -l /usr/bin/ping 2>&1
getcap /usr/bin/ping 2>&1

echo
echo "=== 11. APPARMOR ==="
command -v aa-status 2>&1
aa-status 2>&1 | head -4

echo
echo "=== 12. SERVICE USER (cron) ==="
systemctl show cron -p User,Group,DynamicUser 2>&1
