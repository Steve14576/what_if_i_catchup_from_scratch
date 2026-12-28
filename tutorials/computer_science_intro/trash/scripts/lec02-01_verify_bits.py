# lec02-01_verify_bits.py
# 规模纪律：目标 < 1 秒。验证第 02 讲（位、二进制记数与十六进制）：
# n 位状态数与表示范围、二进制<->十进制、十六进制<->二进制/十进制。
def main():
    print("=== EXP1 n-bit combinations and unsigned range ===")
    for n in (1, 4, 8, 16):
        print(f"n={n}: combinations={2**n}, unsigned max={2**n - 1}")

    print("=== EXP2 binary weights -> decimal ===")
    for bits, expect in [("00101101", 45), ("1101", 13), ("11111111", 255), ("10101", 21)]:
        val = int(bits, 2)
        print(f"{bits} -> {val}, expect {expect}, match={val == expect}")

    print("=== EXP3 decimal -> binary (repeated division) ===")
    def dec_to_bin(n):
        if n == 0:
            return "0"
        out = ""
        while n > 0:
            out = str(n % 2) + out
            n //= 2
        return out
    for n in (13, 87, 200, 2026):
        bits = dec_to_bin(n)
        print(f"{n} -> {bits} -> back {int(bits, 2)}, match={int(bits, 2) == n}")

    print("=== EXP4 hex digits <-> 4 bits ===")
    print("0-F ->", " ".join(f"{i:X}:{i:04b}" for i in range(16)))

    print("=== EXP5 binary <-> hex and hex -> decimal ===")
    cases = [("00111010", "3A"), ("11000101", "C5"), ("10110110", "B6"), ("00001111", "0F")]
    for bits, hexs in cases:
        got = f"{int(bits, 2):02X}"
        print(f"{bits} -> 0x{got}, expect 0x{hexs}, match={got == hexs}")
    for hexs, expect in [("2AF", 687), ("7EA", 2026), ("FF", 255), ("10", 16)]:
        got = int(hexs, 16)
        print(f"0x{hexs} -> {got}, expect {expect}, match={got == expect}")

    print("=== EXP6 decimal -> hex ===")
    for n in (687, 2026, 47):
        h = format(n, "X")
        print(f"{n} -> 0x{h} -> back {int(h, 16)}, match={int(h, 16) == n}")

if __name__ == "__main__":
    main()
