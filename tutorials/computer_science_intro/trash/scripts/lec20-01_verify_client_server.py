# lec18-01_verify_client_server.py
# 规模纪律：目标 < 2 秒。验证第 18 讲：本机 TCP 客户机/服务器请求-响应（127.0.0.1 + 端口）。
import socket
import threading

HOST = "127.0.0.1"

def run_server(ready_event, result):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, 0))          # port 0 -> OS chooses an ephemeral port
    port = server.getsockname()[1]
    server.listen(1)
    result["port"] = port
    ready_event.set()
    conn, addr = server.accept()
    data = conn.recv(1024)
    result["request"] = data.decode("utf-8")
    result["client_addr"] = addr
    response = "HTTP-like 200 OK: HELLO FROM SERVER"
    conn.sendall(response.encode("utf-8"))
    conn.close()
    server.close()

def main():
    print("=== EXP1 local TCP client/server ===")
    ready = threading.Event()
    result = {}
    t = threading.Thread(target=run_server, args=(ready, result))
    t.start()
    ready.wait(2)
    port = result["port"]
    print("server listening on", HOST, "port", port)
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, port))
    client.sendall(b"GET /hello HTTP/1.1\r\nHost: localhost\r\n\r\n")
    reply = client.recv(1024)
    print("client received:", reply.decode("utf-8"))
    client.close()
    t.join(2)
    print("server saw request first line:", result["request"].splitlines()[0])
    print("server saw client addr:", result["client_addr"])
    print("expect reply contains HELLO FROM SERVER ->", "HELLO FROM SERVER" in reply.decode("utf-8"))

    print("=== EXP2 port number range and header accounting ===")
    print("port range 0-65535 -> 16 bits; well-known ports: 80 HTTP, 443 HTTPS, 53 DNS, 25 SMTP, 22 SSH")
    payload = b"hello"
    ip_header = 20
    tcp_header = 20
    print(f"payload {len(payload)} bytes + TCP header {tcp_header} + IP header {ip_header} = {len(payload)+tcp_header+ip_header} bytes on wire (min headers, no link header)")

if __name__ == "__main__":
    main()
