# lec19-01_verify_crypto.py
# 规模纪律：目标 < 1 秒。验证第 19 讲：XOR 对称加密演示、SHA-256 雪崩效应、加盐思路。
import hashlib

def xor_bytes(data, key):
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))

def main():
    print("=== EXP1 XOR symmetric encryption ===")
    msg = b"HELLO WORLD"
    key = b"SECRETKEY"
    ct = xor_bytes(msg, key)
    pt = xor_bytes(ct, key)
    print("plain :", msg)
    print("cipher:", ct.hex())
    print("decrypt back:", pt, "ok =", pt == msg)
    print("same key reused twice leaks pattern: E('A')=... XOR E('B')=... (known-plaintext risk)")

    print("=== EXP2 SHA-256 avalanche ===")
    for s in (b"hello", b"hellp", b"hello!"):
        print(s, hashlib.sha256(s).hexdigest())

    print("=== EXP3 salted hash demo ===")
    import os
    salt = os.urandom(8)
    h1 = hashlib.sha256(salt + b"password123").hexdigest()
    h2 = hashlib.sha256(salt + b"password123").hexdigest()
    print("same salt -> same hash =", h1 == h2)
    salt2 = os.urandom(8)
    h3 = hashlib.sha256(salt2 + b"password123").hexdigest()
    print("different salt -> different hash =", h1 != h3)

if __name__ == "__main__":
    main()
