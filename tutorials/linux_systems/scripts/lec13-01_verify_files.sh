#!/usr/bin/env bash
# lec13-01_verify_files.sh
# 13 讲「文件与目录」的真机验证：inode、链接、权限、umask、粘滞位。
# 规模纪律：全部在 mktemp 建的临时目录里做，结束时删掉；目标 < 5 秒。
# 运行：bash scripts/lec13-01_verify_files.sh

set -u

WORK=$(mktemp -d /tmp/lec13.XXXXXX)

echo "=== 1. INODE OF A FILE ==="
ls -li /etc/hostname
stat -c '%n  inode=%i  links=%h  mode=%a  size=%s' /etc/hostname

echo
echo "=== 2. INODE USAGE OF THE ROOT FS ==="
df -i / | head -2

echo
echo "=== 3. UMASK AND DEFAULT PERMISSIONS ==="
umask
touch "$WORK/newfile"
mkdir "$WORK/newdir"
stat -c '%n  %a' "$WORK/newfile" "$WORK/newdir"

echo
echo "=== 4. HARDLINK vs SYMLINK ==="
echo "content" > "$WORK/orig"
ln "$WORK/orig" "$WORK/hard"
ln -s "$WORK/orig" "$WORK/soft"
echo "--- three names, two inodes ---"
ls -li "$WORK/orig" "$WORK/hard" "$WORK/soft"
echo "--- delete orig: what survives ---"
rm "$WORK/orig"
echo "hard link still reads: $(cat "$WORK/hard" 2>&1)"
echo "soft link now: $(ls -l "$WORK/soft" | awk '{print $NF}')"
cat "$WORK/soft" 2>&1 | head -1

echo
echo "=== 5. STICKY BIT ON /tmp ==="
ls -ld /tmp

echo
echo "=== 6. SETUID ON A BINARY ==="
ls -l /usr/bin/sudo

echo
echo "=== 7. ACL TOOLS ==="
command -v getfacl setfacl || echo "acl tools not installed"

echo
echo "=== 8. WILDCARDS ARE EXPANDED BY THE SHELL ==="
cd "$WORK" || exit 1
touch a1.txt a2.txt b1.txt
echo "--- ls a* ---"
ls a*
echo "--- printf sees the already-expanded list ---"
printf '%s\n' a*

cd /
rm -rf "$WORK"
echo "removed $WORK"
