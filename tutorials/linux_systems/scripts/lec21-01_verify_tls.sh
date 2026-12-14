#!/usr/bin/env bash
# lec21-01_verify_tls.sh
# 21 讲「反向代理与证书」真机验证（L1 部分）：
# 工具、CA bundle、真实证书链、叶证书字段、自签证书、代理环境变量、nginx 状态。
# 规模纪律：只读查询 + 一次 openssl 自签演练（临时目录，用完即删），< 20 秒。
# 运行：bash scripts/lec21-01_verify_tls.sh

set -u

echo "=== 1. TOOLS ==="
for t in nginx certbot caddy apache2 openssl curl; do
  if command -v "$t" >/dev/null 2>&1; then echo "$t: $(command -v "$t")"; else echo "$t: no"; fi
done
openssl version 2>&1

echo
echo "=== 2. CA BUNDLE ==="
ls -l /etc/ssl/certs/ca-certificates.crt 2>&1
echo -n "entries in /etc/ssl/certs: "; ls /etc/ssl/certs 2>/dev/null | wc -l

echo
echo "=== 3. REAL CERT CHAIN (openssl s_client) ==="
echo | openssl s_client -connect example.com:443 -servername example.com 2>/dev/null \
  | grep -E '^ *[0-9] s:|   i:' | head -10

echo
echo "=== 4. LEAF CERTIFICATE FIELDS ==="
echo | openssl s_client -connect example.com:443 -servername example.com 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName 2>&1 | head -10

echo
echo "=== 5. SELF-SIGNED CERT GENERATED WITH OPENSSL ==="
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout "$TMP/key.pem" -out "$TMP/cert.pem" -days 365 -subj "/CN=localhost" 2>/dev/null
ls -l "$TMP/cert.pem" "$TMP/key.pem"
openssl x509 -in "$TMP/cert.pem" -noout -subject -issuer -dates 2>&1

echo
echo "=== 6. PROXY ENV (why curl https may show CONNECT) ==="
env | grep -i '^https_proxy=' 2>&1 || echo "(no https_proxy)"

echo
echo "=== 7. NGINX STATE ==="
systemctl is-active nginx 2>&1
ls -d /etc/nginx 2>&1
