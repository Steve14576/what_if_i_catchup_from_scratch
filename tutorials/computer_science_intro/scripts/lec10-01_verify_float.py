# 规模纪律：七组小实验，目标 < 2 秒。
# 第 10 讲（分数的存储）正文引用的全部数值。实验编号与讲义正文一一对应：
#   EXP1 二进制小数与位权展开
#   EXP2 0.1 的二进制展开是无限循环
#   EXP3 8 位浮点模型（1 位符号 + 3 位余 4 指数 + 4 位尾数）的编码与解码
#   EXP4 8 位浮点模型的表示范围与最小精度
#   EXP5 截断与舍入的误差对比
#   EXP6 0.1 + 0.2 在 8 位模型下的结果
#   EXP7 定点表示的精度与范围
import time

T0 = time.perf_counter()

BIAS = 4          # 3 位指数的余码偏置
MANT_BITS = 4     # 尾数位数


def encode(sign, exp_field, mant):
    """把符号位、3 位指数域、4 位尾数拼成 8 位串。"""
    return f"{sign:01b}{exp_field:03b}{mant:04b}"


def decode(bits):
    """把 8 位浮点串解码成 (符号, 实际指数, 尾数小数, 数值)。"""
    sign = int(bits[0])
    exp_field = int(bits[1:4], 2)
    mant = int(bits[4:8], 2) / 16.0
    real_exp = exp_field - BIAS
    value = (1 + mant) * (2 ** real_exp)
    if sign == 1:
        value = -value
    return sign, real_exp, mant, value


print("=== EXP1: 二进制小数与位权展开 ===")
for bits, expect in [("0.1", 0.5), ("0.01", 0.25), ("0.11", 0.75), ("101.11", 5.75)]:
    whole, frac = (bits.split(".") + [""])[:2]
    val = int(whole or "0", 2)
    for i, c in enumerate(frac, start=1):
        val += int(c) * 2 ** (-i)
    print(f"{bits} = {val}；expect {expect}；match -> {abs(val - expect) < 1e-12}")

print()
print("=== EXP2: 0.1 的二进制展开是无限循环 ===")
x, digits = 0.1, []
for _ in range(20):
    x *= 2
    d = int(x)
    digits.append(str(d))
    x -= d
print("0.1 的前 20 位二进制小数 = 0." + "".join(digits))
print("check -> " + str("".join(digits[:8]) == "00011001"))
print("说明：0001 循环，0.1 在二进制下是无限循环小数，任何有限位都存不准")

print()
print("=== EXP3: 8 位浮点模型编码与解码 ===")
# 5.75 = 101.11(2) = 1.0111 x 2^2；指数域 = 2 + 4 = 6 = 110；尾数 = 0111
bits = encode(0, 6, 0b0111)
print(f"5.75 -> 符号 0，指数域 110（实际指数 {6 - BIAS}），尾数 0111 -> {bits}")
s, e, m, v = decode(bits)
print(f"解码 {bits}：符号 {s}，实际指数 {e}，尾数小数 {m}，数值 {v}")
print("check -> " + str(abs(v - 5.75) < 1e-12))
for val, sign, exp_field, mant in [(1.0, 0, 4, 0b0000), (-1.0, 1, 4, 0b0000),
                                   (0.5, 0, 3, 0b0000), (2.5, 0, 5, 0b0100)]:
    b = encode(sign, exp_field, mant)
    _, _, _, dv = decode(b)
    print(f"{val} -> {b} -> 解码 {dv}；match -> {abs(dv - val) < 1e-12}")

print()
print("=== EXP4: 8 位浮点模型的表示范围与最小精度 ===")
max_exp = 7 - BIAS
min_exp = 0 - BIAS
max_val = (1 + (2 ** MANT_BITS - 1) / 16.0) * 2 ** max_exp
min_val = 1.0 * 2 ** min_exp
print(f"指数域 000..111 -> 实际指数 {min_exp}..{max_exp}")
print(f"最大可表示值 = {max_val}；最小正数 = {min_val}")
print(f"指数为 0（数值在 1~2 之间）时相邻两个数的间隔 = {2 ** (0 - MANT_BITS)}")
print(f"指数最小处相邻两个数的间隔 = {2 ** (min_exp - MANT_BITS)}")
print("check -> " + str(abs(max_val - 15.5) < 1e-12 and abs(min_val - 0.0625) < 1e-12))

print()
print("=== EXP5: 截断与舍入的误差对比 ===")
# 精确值 1.1011101(2)，用 4 位尾数存：截断得 1.1011，舍入得 1.1100
exact = 1.0 + 0b1011101 / 128.0
trunc = 1.0 + 0b1011 / 16.0
round_up = 1.0 + 0b1100 / 16.0
print(f"精确值 {exact}")
print(f"4 位尾数截断得 {trunc}，误差 {trunc - exact:+.7f}")
print(f"4 位尾数四舍五入得 {round_up}，误差 {round_up - exact:+.7f}")
print("check -> " + str(abs(round_up - exact) < abs(trunc - exact)))

print()
print("=== EXP6: 0.1 + 0.2 在 8 位模型下 ===")
print("0.1 与 0.2 的二进制展开都是无限循环，8 位模型存不下")
approx01 = round(0.1, 4)
approx02 = round(0.2, 4)
print(f"粗略近似：0.1 -> {approx01}，0.2 -> {approx02}，和 = {approx01 + approx02}")
print("说明：实际浮点运算的结果与 0.3 可能差一个最小单位，所以浮点数不要直接用 == 比较")

print()
print("=== EXP7: 定点表示的精度与范围 ===")
for frac_bits in (4, 8):
    step = 2 ** (-frac_bits)
    total_bits = 8
    int_bits = total_bits - frac_bits
    max_v = 2 ** int_bits - step
    print(f"8 位定点、小数点后 {frac_bits} 位：最小间隔 {step}，整数部分 {int_bits} 位，最大值 {max_v}")

print()
print(f"runtime={time.perf_counter() - T0:.3f}s")
