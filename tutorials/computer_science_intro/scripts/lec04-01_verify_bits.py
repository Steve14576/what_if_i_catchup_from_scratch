# 规模纪律：十五组小实验，目标 < 2 秒。
# 第 04 讲（位、二进制记数与十六进制）的全部数值断言。实验编号与讲义正文一一对应：
#   EXP1 n 位状态数与无符号范围
#   EXP2 二进制 -> 十进制（位权展开）
#   EXP3 十进制 -> 二进制（除 2 取余，最短写法）
#   EXP4 0-F 与 4 位二进制对照
#   EXP5 二进制 <-> 十六进制、十六进制 -> 十进制
#   EXP6 十进制 -> 十六进制
#   EXP-A n 位状态数枚举核对 2^n
#   EXP-B 表示 0..M 所需最少位数
#   EXP-C 位宽与十六进制位数
#   EXP-D 二进制 -> 十六进制的补零分组
#   EXP-E 取低 8 位
#   EXP-F 十进制 -> 十六进制（含 255）
#   EXP-G 2 的幂表 2^0..2^16
#   EXP-H 网页颜色 #FF8800 的三个通道值
#   EXP-I 字长、字节序、溢出与截断
import time

T0 = time.perf_counter()


def dec_to_bin(n):
    """除 2 取余，返回不带前导 0 的最短二进制写法。"""
    if n == 0:
        return "0"
    digits = []
    while n > 0:
        digits.append(str(n % 2))
        n //= 2
    return "".join(reversed(digits))


def bin_to_hex(bits):
    """从右往左每 4 位一组，左侧不足补 0，返回十六进制字符串（无 0x）。"""
    pad = (-len(bits)) % 4
    padded = "0" * pad + bits
    return "".join(f"{int(padded[i:i + 4], 2):X}" for i in range(0, len(padded), 4))


def min_bits(max_value):
    """表示 0..max_value（含两端）所需的最少二进制位数。"""
    n = 0
    while (1 << n) - 1 < max_value:
        n += 1
    return n


print("=== EXP1: n 位状态数与无符号范围 ===")
for n in (1, 4, 8, 16):
    print(f"n={n}: 状态数={2 ** n}, 无符号最大值={2 ** n - 1}")

print()
print("=== EXP2: 二进制 -> 十进制 ===")
for bits, expect in [("00101101", 45), ("1101", 13), ("11111111", 255), ("10101", 21)]:
    got = int(bits, 2)
    print(f"{bits} -> {got}; expect {expect}; match -> {got == expect}")

print()
print("=== EXP3: 十进制 -> 二进制（最短写法） ===")
for n in (13, 87, 200, 2026):
    bits = dec_to_bin(n)
    print(f"{n} -> {bits} -> 回读 {int(bits, 2)}; match -> {int(bits, 2) == n}")

print()
print("=== EXP4: 0-F 与 4 位二进制对照 ===")
print(" ".join(f"{i:X}:{i:04b}" for i in range(16)))

print()
print("=== EXP5: 二进制 <-> 十六进制、十六进制 -> 十进制 ===")
for bits, expect in [("00111010", "3A"), ("11000101", "C5"), ("10110110", "B6"), ("00001111", "0F")]:
    got = f"{int(bits, 2):02X}"
    print(f"{bits} -> 0x{got}; expect 0x{expect}; match -> {got == expect}")
for hexs, expect in [("2AF", 687), ("7EA", 2026), ("FF", 255), ("10", 16)]:
    got = int(hexs, 16)
    print(f"0x{hexs} -> {got}; expect {expect}; match -> {got == expect}")

print()
print("=== EXP6: 十进制 -> 十六进制 ===")
for n in (687, 2026, 47):
    h = format(n, "X")
    print(f"{n} -> 0x{h} -> 回读 {int(h, 16)}; match -> {int(h, 16) == n}")

print()
print("=== EXP-A: n 位状态数枚举核对 2^n ===")
for n in (1, 2, 3, 4):
    allbits = [format(i, f"0{n}b") for i in range(2 ** n)]
    print(f"n={n}: 枚举个数={len(allbits)}, 2^n={2 ** n}, 首个={allbits[0]}, 末个={allbits[-1]}; "
          f"match -> {len(allbits) == 2 ** n}")

print()
print("=== EXP-B: 表示 0..M 所需最少位数 ===")
for m in (1, 15, 59, 100, 255, 300, 1000):
    n = min_bits(m)
    ok = (1 << (n - 1)) <= m < (1 << n)
    print(f"0..{m}: {n} 位; 2^(n-1)={1 << (n - 1)} <= {m} < 2^n={1 << n}; check -> {ok}")

print()
print("=== EXP-C: 位宽与十六进制位数 ===")
for bits in (8, 16, 24, 32):
    expect = bits // 4
    all_ones = format((1 << bits) - 1, "X")
    print(f"{bits} 位 -> {expect} 位十六进制; 全 1 写作 0x{all_ones}（长度 {len(all_ones)}）; "
          f"match -> {len(all_ones) == expect}")

print()
print("=== EXP-D: 二进制 -> 十六进制的补零分组 ===")
for bits, expect in [("00111010", "3A"), ("11000101", "C5"), ("10110110", "B6"),
                     ("110110", "36"), ("101", "5"), ("1111", "F")]:
    got = bin_to_hex(bits)
    print(f"{bits} -> 0x{got}; expect 0x{expect}; match -> {got == expect}")
print("说明：110110 从右分组为 11 | 0110，左侧补 0 成 0011 | 0110 -> 0x36；从左分组 1101 | 10 会切错低位")

print()
print("=== EXP-E: 2026 的低 8 位 ===")
low8 = 2026 & 0xFF
print(f"2026 & 0xFF = {low8}; 2026 = {2026 // 256} * 256 + {low8}; "
      f"二进制={format(low8, '08b')}; 十六进制=0x{low8:02X}")
print(f"check -> {2026 // 256 * 256 + low8 == 2026 and format(low8, '08b') == '11101010'}")

print()
print("=== EXP-F: 十进制 -> 十六进制（含 255） ===")
for n in (47, 255, 687, 2026):
    h = format(n, "X")
    print(f"{n} -> 0x{h} -> 回读 {int(h, 16)}; match -> {int(h, 16) == n}")

print()
print("=== EXP-G: 2 的幂表 2^0..2^16 ===")
pows = [2 ** k for k in range(17)]
print(" ".join(str(p) for p in pows))
print(f"2^10={pows[10]}, 2^16={pows[16]}; check -> {pows[10] == 1024 and pows[16] == 65536}")

print()
print("=== EXP-H: 网页颜色 #FF8800 的三个通道 ===")
for name, hexs in [("红", "FF"), ("绿", "88"), ("蓝", "00")]:
    v = int(hexs, 16)
    print(f"{name}通道 0x{hexs} = {v}；8 位二进制 {format(v, '08b')}")
print(f"check -> {int('FF', 16) == 255 and int('88', 16) == 136 and int('00', 16) == 0}")

print()
print("=== EXP-I: 字长、字节序、溢出与截断 ===")
for bits in (16, 32, 64):
    print(f"字长 {bits} 位 -> {bits // 8} 字节；全 1 写作 0x{format((1 << bits) - 1, 'X')}")
value = 0x12345678
big = value.to_bytes(4, "big")
little = value.to_bytes(4, "little")
print(f"0x12345678 大端字节序: {' '.join(format(b, '02X') for b in big)}")
print(f"0x12345678 小端字节序: {' '.join(format(b, '02X') for b in little)}")
print(f"小端回读: 0x{int.from_bytes(little, 'little'):08X}; match -> {int.from_bytes(little, 'little') == value}")
for a, b in [(200, 100), (255, 1), (128, 128)]:
    total = a + b
    got = total % 256
    print(f"8 位无符号 {a}+{b}={total}，超出 255，溢出后得 {got}；check -> {got == total - 256}")
for wide in (0x1234, 0xABCD, 0x00FF):
    low8 = wide & 0xFF
    print(f"16 位 0x{wide:04X} 截断到 8 位 -> 0x{low8:02X}；check -> {low8 == wide % 256}")
print("check -> " + str((200 + 100) % 256 == 44 and (0x1234 & 0xFF) == 0x34))

print()
print(f"runtime={time.perf_counter() - T0:.3f}s")
