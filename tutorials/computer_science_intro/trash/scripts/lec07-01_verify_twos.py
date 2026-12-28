# lec05-01_verify_twos.py
# 规模纪律：目标 < 1 秒。验证第 05 讲：二进制记数与加法、补码表、补码加法与溢出、余码。
def to_twos4(n):
    if not -8 <= n <= 7:
        raise ValueError("out of 4-bit two's complement range")
    return format(n & 0b1111, "04b")

def from_twos4(bits):
    v = int(bits, 2)
    return v - 16 if bits[0] == "1" else v

def main():
    print("=== EXP1 binary addition ===")
    for a, b, eb in [(0b1011, 0b0110, 17), (0b101, 0b11, 8), (0b111, 0b1, 8)]:
        got = a + b
        print(f"{a:04b} + {b:04b} = {got:05b} ({got}), expect {eb}, match={got == eb}")

    print("=== EXP2 binary fractions ===")
    frac = 0.101
    val = sum(int(d) * 2 ** (-(i + 1)) for i, d in enumerate("101"))
    print("0.101_2 =", val, "expect 0.625")

    print("=== EXP3 4-bit two's complement table ===")
    for n in range(-8, 8):
        bits = to_twos4(n)
        print(f"{n:2d} -> {bits} -> back {from_twos4(bits)} match={from_twos4(bits) == n}")

    print("=== EXP4 two's complement addition and overflow ===")
    for x, y in [(5, -3), (-4, -3), (5, 4), (-8, -1)]:
        bx, by = to_twos4(x), to_twos4(y)
        s = format((int(bx, 2) + int(by, 2)) & 0b1111, "04b")
        signed = from_twos4(s)
        true = x + y
        print(f"{x}+{y}: {bx}+{by}={s} -> decoded {signed}, true {true}, overflow={signed != true}")

    print("=== EXP5 3-bit excess-4 notation ===")
    for n in range(-4, 4):
        stored = n + 4
        print(f"{n:2d} -> stored {stored:03b} -> back {int(format(stored, '03b'), 2) - 4}")

if __name__ == "__main__":
    main()
