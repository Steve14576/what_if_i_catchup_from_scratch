# lec04-01_verify_encoding.py
# 规模纪律：目标 < 1 秒。验证第 04 讲：ASCII/UTF-8/GBK、像素与声音的位模式大小。
def main():
    print("=== EXP1 ASCII codes ===")
    for ch in ("A", "a", "0", "\n"):
        print(repr(ch), "ord =", ord(ch), "bits =", format(ord(ch), "08b"))

    print("=== EXP2 UTF-8 / GBK bytes ===")
    for ch in ("A", "中", "\U0001F600"):
        u = ch.encode("utf-8")
        label = f"U+{ord(ch):04X}"
        print(f"{label}: UTF-8 = {u.hex()} len={len(u)}")
    print("中 in GBK =", "中".encode("gbk").hex(), "len =", len("中".encode("gbk")))
    try:
        "中".encode("utf-8").decode("gbk")
    except UnicodeDecodeError as e:
        print("decode UTF-8 bytes as GBK failed:", type(e).__name__)

    print("=== EXP3 image bit pattern size ===")
    w, h, bpp = 800, 600, 3
    total = w * h * bpp
    print(f"{w}x{h} RGB image = {total} bytes = {total / 1024:.2f} KiB")

    print("=== EXP4 CD-quality audio size ===")
    rate, bits, channels = 44100, 16, 2
    per_sec = rate * bits * channels // 8
    print(f"per second = {per_sec} bytes; 60 s = {per_sec * 60} bytes = {per_sec * 60 / 1024 / 1024:.2f} MiB")

if __name__ == "__main__":
    main()
