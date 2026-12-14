#!/usr/bin/env bash
# lec11-01_build_experiment.sh
# 11 讲「源码构建与链接」的真机验证：四个阶段、动态与静态、库搜索路径。
# 规模纪律：全部在 mktemp 建的临时目录里做，结束时删掉；目标 < 15 秒。
# 运行：bash scripts/lec11-01_build_experiment.sh
# 不碰系统目录：不装任何包，不写 /usr/local。

set -u

WORK=$(mktemp -d /tmp/lec11.XXXXXX)
cd "$WORK" || exit 1

echo "=== 1. BUILD A HELLO ==="
cat > hello.c <<'EOF'
#include <stdio.h>
int main(void) { printf("hello from a hand-built binary\n"); return 0; }
EOF
gcc hello.c -o hello && ./hello

echo
echo "=== 2. THE FOUR STAGES, ONE BY ONE ==="
gcc -E hello.c -o hello.i && echo "[-E]  hello.i  $(wc -l < hello.i) lines  (preprocessed)"
gcc -S hello.i -o hello.s && echo "[-S]  hello.s  $(wc -l < hello.s) lines  (assembly)"
gcc -c hello.s -o hello.o && echo "[-c]  hello.o  $(stat -c %s hello.o) bytes  (object)"
gcc hello.o -o hello2 && echo "[link] hello2"
./hello2

echo
echo "=== 3. WHAT IT NEEDS AT RUNTIME ==="
ldd hello
echo "--- DT_NEEDED entries ---"
readelf -d hello | grep NEEDED

echo
echo "=== 4. DYNAMIC vs STATIC ==="
gcc -static hello.c -o hello_static && echo "built hello_static"
echo "dynamic: $(stat -c %s hello) bytes"
echo "static:  $(stat -c %s hello_static) bytes"
./hello_static
echo "--- ldd on the static one ---"
ldd hello_static 2>&1 | head -2

echo
echo "=== 5. A SHARED LIBRARY AND THE SEARCH PATH ==="
cat > libgreet.c <<'EOF'
#include <stdio.h>
void greet(void) { printf("greet() from libgreet.so\n"); }
EOF
cat > main.c <<'EOF'
void greet(void);
int main(void) { greet(); return 0; }
EOF
gcc -fPIC -shared libgreet.c -o libgreet.so
gcc main.c -L. -lgreet -o main
echo "--- ldd main, default path ---"
ldd main 2>&1 | grep greet
echo "--- run without the path ---"
./main 2>&1 | head -1
echo "--- run with LD_LIBRARY_PATH=. ---"
LD_LIBRARY_PATH=. ./main
echo "--- ldd with the path ---"
LD_LIBRARY_PATH=. ldd main | grep greet

echo
echo "=== 6. WHERE ld.so LOOKS BY DEFAULT ==="
cat /etc/ld.so.conf
ls /etc/ld.so.conf.d/
echo "--- cache entries ---"
echo "total in cache: $(ldconfig -p | wc -l)"
echo "libc.so.6 entries: $(ldconfig -p | grep -c 'libc.so.6')"

echo
echo "=== 7. CLEAN UP ==="
cd /
rm -rf "$WORK"
echo "removed $WORK"
