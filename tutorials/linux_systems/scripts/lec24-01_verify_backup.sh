#!/usr/bin/env bash
# lec24-01_verify_backup.sh
# 24 讲「备份与恢复演练」真机验证（L1，全部在临时目录里做，结束即删）：
# 工具、tar+sha256、恢复演练 diff -r、损坏检测、rsync 镜像与 --delete。
# 规模纪律：临时目录 + 小文件，< 10 秒。
# 运行：bash scripts/lec24-01_verify_backup.sh

set -u

echo "=== 1. TOOLS ==="
for t in rsync tar gzip sha256sum diff dd gpg borg restic; do
  if command -v "$t" >/dev/null 2>&1; then echo "$t: yes"; else echo "$t: no"; fi
done
rsync --version 2>&1 | head -1
tar --version 2>&1 | head -1

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cd "$TMP" || exit 1

echo
echo "=== 2. BUILD SOURCE TREE ==="
mkdir -p src/sub
echo alpha > src/a.txt
echo beta  > src/sub/b.txt
echo hidden > src/.hidden
find src -type f | sort

echo
echo "=== 3. TAR + SHA256 ==="
tar -czf backup.tar.gz src
ls -l backup.tar.gz
tar -tzf backup.tar.gz
sha256sum backup.tar.gz | tee backup.sha256

echo
echo "=== 4. RESTORE DRILL: EXTRACT + DIFF ==="
mkdir restore
tar -xzf backup.tar.gz -C restore
diff -r src restore/src && echo "restore diff: IDENTICAL"

echo
echo "=== 5. CORRUPTION DETECTED ==="
cp backup.tar.gz bad.tar.gz
printf 'X' | dd of=bad.tar.gz bs=1 seek=50 conv=notrunc 2>/dev/null
gzip -t backup.tar.gz 2>&1; echo "gzip -t good exit=$?"
gzip -t bad.tar.gz 2>&1; echo "gzip -t bad  exit=$?"
sha256sum -c backup.sha256 2>&1; echo "sha256 -c exit=$?"
sha256sum bad.tar.gz | head -1

echo
echo "=== 6. RSYNC MIRROR + --DELETE ==="
rsync -a src/ mirror/
diff -r src mirror && echo "first sync: IDENTICAL"
echo changed >> src/a.txt
rm src/sub/b.txt
echo gamma > src/c.txt
echo "--- dry-run after changes (-v needed to see output) ---"
rsync -a -v --dry-run --delete src/ mirror/
echo "--- real sync ---"
rsync -a --delete src/ mirror/
diff -r src mirror && echo "after sync: IDENTICAL"
echo -n "mirror/sub contents: "; ls mirror/sub 2>&1
