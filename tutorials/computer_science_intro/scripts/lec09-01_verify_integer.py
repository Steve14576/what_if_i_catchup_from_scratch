# 规模纪律：八组小实验，目标 < 2 秒。
# 第 09 讲（二进制系统与整数存储）正文引用的全部数值。实验编号与讲义正文一一对应：
#   EXP1 二进制加法竖式与进位
#   EXP2 无符号整数的范围
#   EXP3 符号位方案：0 有两种表示
#   EXP4 补码：按位取反加一
#   EXP5 补码的表示范围
#   EXP6 补码加法与溢出判据（同号相加得异号即溢出）
#   EXP7 减法等于加上负数
#   EXP8 8 位补码代表值对照
import time

T0 = time.perf_counter()


def to_bits(v, n=8):
    """把非负整数写成 n 位二进制串。"""
    return format(v, f"0{n}b")


def twos_bits(v, n=8):
    """把整数 v 按 n 位补码写成二进制串（v 必须在范围内）。"""
    return format(v % (1 << n), f"0{n}b")


print("=== EXP1: 二进制加法竖式与进位 ===")
a, b = 0b1011, 0b0110
print(f"  {to_bits(a, 4)}  ({a})")
print(f"+ {to_bits(b, 4)}  ({b})")
print(f"= {to_bits(a + b, 5)}  ({a + b})")
print("check -> " + str(a + b == 0b10001))
for x, y in [(0b1111, 0b0001), (0b1010, 0b0101), (0b1000, 0b1000)]:
    print(f"{to_bits(x, 4)} + {to_bits(y, 4)} = {to_bits(x + y, 5)}（{x + y}）")

print()
print("=== EXP2: 无符号整数的范围 ===")
for n in (4, 8, 16, 32):
    print(f"{n} 位无符号：0 到 {2 ** n - 1}（共 {2 ** n} 个）")

print()
print("=== EXP3: 符号位方案：0 有两种表示 ===")
for label, bits in [("+0", "00000000"), ("-0", "10000000")]:
    print(f"{label} = {bits}")
print("check -> " + str(int("10000000", 2) == 128 and int("00000000", 2) == 0))

print()
print("=== EXP4: 补码：按位取反加一 ===")
for v in (-1, -5, -128, 5):
    bits = twos_bits(v, 8)
    inv = "".join("1" if c == "0" else "0" for c in bits)
    back = (int(inv, 2) + 1) % 256
    print(f"{v:>4} 的 8 位补码 = {bits}；按位取反 {inv} 加一得 {to_bits(back, 8)}")
print("check -> " + str(twos_bits(-5, 8) == "11111011" and twos_bits(-128, 8) == "10000000"))

print()
print("=== EXP5: 补码的表示范围 ===")
for n in (4, 8, 16, 32):
    print(f"{n} 位补码：{-2 ** (n - 1)} 到 {2 ** (n - 1) - 1}")

print()
print("=== EXP6: 补码加法与溢出判据 ===")
cases = [(100, 50), (100, -50), (-100, -50), (127, 1), (-128, -1)]
for x, y in cases:
    raw = (x + y) % 256
    signed = raw - 256 if raw >= 128 else raw
    overflow = (x >= 0 and y >= 0 and signed < 0) or (x < 0 and y < 0 and signed >= 0)
    print(f"{x:>4} + {y:>4} = 8 位补码 {to_bits(raw, 8)} -> 解释为 {signed:>4}；溢出 -> {overflow}")
print("check -> " + str((127 + 1) % 256 == 128 and ((127 + 1) % 256) - 256 == -128))

print()
print("=== EXP7: 减法等于加上负数 ===")
for x, y in [(20, 8), (5, 9), (-3, -10)]:
    direct = x - y
    via_add = x + (-y)
    print(f"{x} - ({y}) = {direct}；{x} + ({-y}) = {via_add}；一致 -> {direct == via_add}")

print()
print("=== EXP8: 8 位补码代表值对照 ===")
for bits in ["00000000", "00000001", "01111111", "10000000", "11111111", "11111011"]:
    v = int(bits, 2)
    signed = v - 256 if v >= 128 else v
    print(f"{bits} = 无符号 {v:>3}；补码 {signed:>4}")

print()
print(f"runtime={time.perf_counter() - T0:.3f}s")
