#!/usr/bin/env bash
# lec10-02_verify_packages.sh
# 10 讲「包管理器」的真机验证：源、索引、依赖、版本表。
# 规模纪律：十条只读命令，目标 < 5 秒。
# 运行：bash scripts/lec10-02_verify_packages.sh
# 注意：全部是只读查询，不执行 apt update / install，不改系统。

set -u

echo "=== 1. WHAT LIVES IN /etc/apt ==="
ls /etc/apt/

echo
echo "=== 2. WHICH SOURCE FILES ARE CONFIGURED ==="
ls /etc/apt/sources.list.d/

echo
echo "=== 3. PIN / PREFERENCE FILES ==="
ls /etc/apt/preferences.d/

echo
echo "=== 4. HOW MANY PACKAGES ARE INSTALLED ==="
apt list --installed 2>/dev/null | wc -l

echo
echo "=== 5. HOW MANY OF THEM ARE MARKED MANUAL ==="
apt-mark showmanual 2>/dev/null | wc -l

echo
echo "=== 6. SOME OF THE MANUAL ONES ==="
apt-mark showmanual 2>/dev/null | head -5

echo
echo "=== 7. VERSION TABLE OF ONE PACKAGE ==="
apt-cache policy curl

echo
echo "=== 8. DIRECT DEPENDENCIES OF THAT PACKAGE ==="
apt-cache depends curl

echo
echo "=== 9. dpkg LIST HEADER ==="
dpkg -l 2>/dev/null | head -4

echo
echo "=== 10. WHAT apt policy SAYS (note the warning) ==="
apt policy 2>&1 | head -6

echo
echo "=== EXPECTED ==="
echo "[1] sources.list + sources.list.d + preferences.d + keyrings + trusted.gpg.d"
echo "[2] ubuntu.sources (deb822 format on 26.04)"
echo "[3] ubuntu-pro-esm-* pin files, if Ubuntu Pro is enabled"
echo "[4] several hundred packages installed"
echo "[5] far fewer than [4]: the rest came in as dependencies"
echo "[6] the packages you explicitly asked for"
echo "[7] Installed / Candidate / a version table with priorities"
echo "[8] a handful of Depends: lines, plus Recommends:"
echo "[9] the Desired / Status / Err legend of dpkg -l"
echo "[10] a warning that apt has no stable CLI -> use apt-get in scripts"
