# 规模纪律：七组小实验，目标 < 2 秒。
# 本脚本只验证第 02 讲重写后新增/改动的断言；EXP1-EXP6 的原有断言仍由
# scripts/lec02-01_verify_bits.py 负责，本脚本不改动也不替代它。
#   EXP-A n 位状态数枚举核对 2^n
#   EXP-B 表示 0..M 所需最少位数
#   EXP-C 位宽与十六进制位数（8/16/24/32 位）
#   EXP-D 二进制 -> 十六进制的补零分组（含 110110 这类易错例）
#   EXP-E 取低 8 位（2026 的低 8 位）
#   EXP-F 十进制 -> 十六进制（含 255）
#   EXP-G 2 的幂表 2^0..2^16
import time

T0 = time.perf_counter()


def min_bits_for_range(max_value):
    """表示 0..max_value（含两端）所需的最少二进制位数。"""
    n = 0
    while (1 << n) - 1 < max_value:
        n += 1
    return n


def bin_to_hex(bits):
    """从右往左每 4 位一组，左侧不足补 0，返回十六进制字符串（无 0x）。"""
    pad = (-len(bits)) % 4
    padded = "0" * pad + bits
    groups = [padded[i:i + 4] for i in range(0, len(padded), 4)]
    return "".join(f"{int(g, 2):X}" for g in groups)


print("=== EXP-A: n 位状态数枚举核对 2^n ===")
for n in (1, 2, 3, 4):
    strings = [format(i, f"0{n}b") for i in range(2 ** n)]
    print(f"n={n}: enumerated={len(strings)}, 2^n={2 ** n}, "
          f"first={strings[0]}, last={strings[-1]}, match -> {len(strings) == 2 ** n}")

print()
print("=== EXP-B: 表示 0..M 所需最少位数 ===")
for m in (1, 15, 59, 100, 255, 300, 1000):
    n = min_bits_for_range(m)
    ok = (1 << (n - 1)) <= m < (1 << n) if n > 0 else False
    print(f"0..{m}: min bits={n}; 2^(n-1)={1 << (n - 1) if n else 0} <= {m} < 2^n={1 << n}; "
          f"check -> {ok}")

print()
print("=== EXP-C: 位宽与十六进制位数 ===")
for bits in (8, 16, 24, 32):
    hex_digits = bits // 4
    sample = format((1 << bits) - 1, "X")
    print(f"{bits} bits -> {hex_digits} hex digits; all-ones value = 0x{sample} "
          f"(len={len(sample)}); match -> {len(sample) == hex_digits}")

print()
print("=== EXP-D: binary -> hex with left padding ===")
for bits, expect in [("00111010", "3A"), ("11000101", "C5"), ("10110110", "B6"),
                     ("110110", "36"), ("101", "5"), ("1111", "F")]:
    got = bin_to_hex(bits)
    print(f"{bits} -> 0x{got}; expect 0x{expect}; match -> {got == expect}")
print("note: 110110 从右分组为 11 | 0110，左侧补 0 成 0011 | 0110 -> 0x36；"
      "从左分组 1101 | 10 会把低 4 位切错")

print()
print("=== EXP-E: low 8 bits of 2026 ===")
low8 = 2026 & 0xFF
print(f"2026 & 0xFF = {low8}; 2026 = {(2026 // 256)} * 256 + {low8}; "
      f"binary={format(low8, '08b')}; hex=0x{low8:02X}")
print(f"check -> {2026 // 256 * 256 + low8 == 2026 and format(low8, '08b') == '11101010'}")

print()
print("=== EXP-F: decimal -> hex ===")
for n in (47, 255, 687, 2026):
    h = format(n, "X")
    print(f"{n} -> 0x{h} -> back {int(h, 16)}; match -> {int(h, 16) == n}")

print()
print("=== EXP-G: powers of two 2^0..2^16 ===")
pows = [2 ** k for k in range(17)]
print(" ".join(str(p) for p in pows))
print(f"2^10={pows[10]}, 2^16={pows[16]}; check -> {pows[10] == 1024 and pows[16] == 65536}")

print()
print(f"runtime={time.perf_counter() - T0:.3f}s")
