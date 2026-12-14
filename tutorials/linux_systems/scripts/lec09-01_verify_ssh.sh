#!/usr/bin/env bash
# lec09-01_verify_ssh.sh
# 09 讲「远程进入」的真机验证：这台机器上的 ssh 客户端与服务端各是什么状态。
# 规模纪律：六条只读命令，目标 < 5 秒。
# 运行：bash scripts/lec09-01_verify_ssh.sh
# 注意：第 7 条会尝试连接本机 22 端口，没有 sshd 时会等 3 秒超时。

set -u

echo "=== 1. SSH CLIENT VERSION ==="
ssh -V 2>&1

echo
echo "=== 2. IS sshd RUNNING ==="
systemctl is-active ssh 2>&1 || true

echo
echo "=== 3. WHAT IS IN /etc/ssh ==="
ls /etc/ssh/ 2>&1

echo
echo "=== 4. WHO IS LISTENING ON PORT 22 ==="
ss -tlnp 2>&1 | grep -w 22 || echo "nothing listening on port 22"

echo
echo "=== 5. DO I HAVE A KEY PAIR ==="
ls -la ~/.ssh 2>&1 || true

echo
echo "=== 6. CLIENT DEFAULTS (uncommented lines only) ==="
grep -v '^#' /etc/ssh/ssh_config 2>&1 | grep -v '^$' || echo "(all lines are comments -> defaults apply)"

echo
echo "=== 7. TRY TO CONNECT TO MYSELF ==="
ssh -o BatchMode=yes -o ConnectTimeout=3 localhost 2>&1 | head -2 || true

echo
echo "=== EXPECTED ==="
echo "[1] openssh-client is installed -> you can connect OUT"
echo "[2] inactive -> sshd is not installed/running -> nobody can connect IN"
echo "[3] only ssh_config and ssh_config.d -> client config only, no sshd_config"
echo "[4] nothing on 22 -> consistent with [2]"
echo "[5] no ~/.ssh -> no key pair generated yet"
echo "[6] empty -> every client setting is at its default"
echo "[7] timeout or refused -> no server to talk to"
