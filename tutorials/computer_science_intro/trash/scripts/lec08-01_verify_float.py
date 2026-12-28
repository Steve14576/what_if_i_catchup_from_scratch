# lec06-01_verify_float.py
# 规模纪律：目标 < 1 秒。验证第 06 讲：8 位浮点模型（1 符号 + 3 偏差指数 + 4 尾数）与浮点误差。
def encode8(value):
    sign = 0 if value >= 0 else 1
    x = abs(value)
    exp = 0
    while x >= 1:
        x /= 2
        exp += 1
    while 0 < x < 0.5:
        x *= 2
        exp -= 1
    stored_exp = exp + 4
    if not 0 <= stored_exp <= 7:
        raise ValueError("exponent out of range")
    mant_int = int(x * 16)  # truncate toward zero
    mant_bits = format(mant_int, "04b")
    bits = f"{sign}{stored_exp:03b}{mant_bits}"
    return bits, sign, stored_exp, mant_bits

def decode8(bits):
    sign = -1 if bits[0] == "1" else 1
    exp = int(bits[1:4], 2) - 4
    mant = int(bits[4:], 2) / 16
    return sign * mant * (2 ** exp)

def main():
    print("=== EXP1 encode with 8-bit floating point model ===")
    for v in (2.5, 0.625, -0.625, 0.1):
        bits, s, e, m = encode8(v)
        back = decode8(bits)
        print(f"{v}: sign={s} stored_exp={e:03b} mantissa={m} -> {bits} -> {back:.6f}")

    print("=== EXP2 truncation error for 0.1 ===")
    for m in (12, 13):
        bits = f"0{format(1, '03b')}{format(m, '04b')}"
        print(f"stored_exp=001 mant={format(m, '04b')} ({m}/16): value={decode8(bits):.6f}")

    print("=== EXP3 Python float 0.1 + 0.2 ===")
    print("0.1 + 0.2 =", 0.1 + 0.2)
    print("0.1 + 0.2 == 0.3 ->", 0.1 + 0.2 == 0.3)
    print("difference =", (0.1 + 0.2) - 0.3)

if __name__ == "__main__":
    main()
