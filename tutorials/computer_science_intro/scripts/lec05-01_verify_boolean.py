# 规模纪律：十六组小实验，目标 < 2 秒。
# 第 03 讲（布尔代数与逻辑函数）的全部断言。实验编号与讲义正文一一对应：
#   EXP1 四种运算真值表
#   EXP2 十条常用定律在全部 3 变量赋值上验证
#   EXP3 3 变量最小项 / 最大项性质
#   EXP4 多数表决函数的行集
#   EXP5 F = AB + (not A)C 的行集
#   EXP6 两条化简等式
#   EXP-A F = A + (not B)C 的行集与最大项行集
#   EXP-B F = (A or B) and (not A or C) 的行集
#   EXP-C A xor B xor C 的行集
#   EXP-D 两条化简等式逐行验证
#   EXP-E (A or B) and (not A or not B) == A xor B
#   EXP-F 反演规则 not(A and (not B or C)) == (not A) or (B and not C)
#   EXP-G 对偶式与反函数不是同一个函数
#   EXP-H 最小项之和形式与原式逐行相等
#   EXP-I 全体最小项之和为 1、全体最大项之积为 0
#   EXP-J 四种运算在位串上的现实用途（掩码取位、置位、翻转、取反）
import time
from itertools import product

T0 = time.perf_counter()
ROWS = list(product((0, 1), repeat=3))


def rows_of(f):
    """返回使 f(A,B,C)=1 的行号 i（i = 4A + 2B + C）。"""
    return [4 * a + 2 * b + c for a, b, c in ROWS if f(a, b, c)]


def minterm(i):
    """3 变量第 i 个最小项；变量顺序 A 最高位、C 最低位。"""
    bits = format(i, "03b")

    def m(a, b, c):
        vals = (a, b, c)
        for pos in range(3):
            if (vals[pos] == 1) != (bits[pos] == "1"):
                return 0
        return 1

    return m


def maxterm(i):
    """3 变量第 i 个最大项，M_i = not m_i。"""
    m = minterm(i)
    return lambda a, b, c: 1 - m(a, b, c)


print("=== EXP1: 四种运算真值表 ===")
print("A B | AND OR XOR")
for a, b in product((0, 1), repeat=2):
    print(f"{a} {b} |  {a & b}   {a | b}   {a ^ b}")
print("NOT: 0 -> 1, 1 -> 0")

print()
print("=== EXP2: 十条定律在全部 3 变量赋值上验证 ===")
laws = {
    "DeMorgan1: not(A and B) == (not A) or (not B)":
        lambda a, b, c: (not (a and b)) == ((not a) or (not b)),
    "DeMorgan2: not(A or B) == (not A) and (not B)":
        lambda a, b, c: (not (a or b)) == ((not a) and (not b)),
    "distrib1: A and (B or C) == (A and B) or (A and C)":
        lambda a, b, c: (a and (b or c)) == ((a and b) or (a and c)),
    "distrib2: A or (B and C) == (A or B) and (A or C)":
        lambda a, b, c: (a or (b and c)) == ((a or b) and (a or c)),
    "absorption1: A or (A and B) == A":
        lambda a, b, c: (a or (a and b)) == a,
    "absorption2: A and (A or B) == A":
        lambda a, b, c: (a and (a or b)) == a,
    "absorb-extra: A or ((not A) and B) == A or B":
        lambda a, b, c: (a or ((not a) and b)) == (a or b),
    "A and ((not A) or B) == A and B":
        lambda a, b, c: (a and ((not a) or b)) == (a and b),
    "XOR definition: A xor B == (A and not B) or (not A and B)":
        lambda a, b, c: (a ^ b) == int(bool((a and (not b)) or ((not a) and b))),
    "XOR with 1: A xor 1 == not A":
        lambda a, b, c: (a ^ 1) == int(not a),
}
for name, fn in laws.items():
    ok = all(fn(a, b, c) for a, b, c in ROWS)
    print(f"{name} -> all assignments ok = {ok}")

print()
print("=== EXP3: 3 变量最小项 / 最大项性质 ===")
for i in range(8):
    bits = format(i, "03b")
    m_vals = [minterm(i)(a, b, c) for a, b, c in ROWS]
    M_vals = [maxterm(i)(a, b, c) for a, b, c in ROWS]
    print(f"i={i} {bits}: m_{i} 的 8 行之和={sum(m_vals)}（只在 {bits} 行为 1）; "
          f"M_{i} 的 8 行之和={sum(M_vals)}")

print()
print("=== EXP4: 多数表决函数 ===")
ones = rows_of(lambda a, b, c: int(a + b + c >= 2))
zeros = [i for i in range(8) if i not in ones]
print(f"F=1 行: {ones} -> Sigma m{tuple(ones)}; F=0 行: {zeros} -> Pi M{tuple(zeros)}")

print()
print("=== EXP5: F = AB + (not A)C ===")
ones = rows_of(lambda a, b, c: int((a and b) or ((not a) and c)))
print(f"F=1 行: {ones}; expect [1, 3, 6, 7]; match -> {ones == [1, 3, 6, 7]}")

print()
print("=== EXP6: 两条化简等式 ===")
ok1 = all(int((a and b) or (a and (not b))) == a for a, b, c in ROWS)
ok2 = all(((a or b) and (a or c)) == (a or (b and c)) for a, b, c in ROWS)
print(f"AB + A(not B) == A -> {ok1}")
print(f"(A+B)(A+C) == A + BC -> {ok2}")

print()
print("=== EXP-A: F = A + (not B)C ===")
ones = rows_of(lambda a, b, c: int(a or ((not b) and c)))
zeros = [i for i in range(8) if i not in ones]
print(f"F=1 行: {ones}; expect [1, 4, 5, 6, 7]; match -> {ones == [1, 4, 5, 6, 7]}")
print(f"F=0 行: {zeros}; expect [0, 2, 3]; match -> {zeros == [0, 2, 3]}")

print()
print("=== EXP-B: F = (A or B) and (not A or C) ===")
ones = rows_of(lambda a, b, c: int((a or b) and ((not a) or c)))
print(f"F=1 行: {ones}; expect [2, 3, 5, 7]; match -> {ones == [2, 3, 5, 7]}")

print()
print("=== EXP-C: F = A xor B xor C ===")
ones = rows_of(lambda a, b, c: a ^ b ^ c)
print(f"F=1 行: {ones}; expect [1, 2, 4, 7]; match -> {ones == [1, 2, 4, 7]}")

print()
print("=== EXP-D: 化简等式逐行验证 ===")
ok1 = all(int(a or ((not a) and b) or (a and b)) == int(a or b) for a, b, c in ROWS)
ok2 = all(int((a and b) or (a and (not b)) or ((not a) and b)) == int(a or b)
          for a, b, c in ROWS)
print(f"A + (not A)B + AB == A + B -> {ok1}")
print(f"AB + A(not B) + (not A)B == A + B -> {ok2}")

print()
print("=== EXP-E: (A or B) and (not A or not B) == A xor B ===")
ok = all(int((a or b) and ((not a) or (not b))) == (a ^ b) for a, b, c in ROWS)
print(f"all assignments -> {ok}")

print()
print("=== EXP-F: 反演规则 not(A and (not B or C)) == (not A) or (B and not C) ===")
ok = all(int(not (a and ((not b) or c))) == int((not a) or (b and (not c)))
         for a, b, c in ROWS)
print(f"all assignments -> {ok}")

print()
print("=== EXP-G: 对偶式与反函数不是同一个函数 ===")
dual = lambda a, b, c: int(a or (b and c))
comp = lambda a, b, c: int((not a) or (b and (not c)))
same = all(dual(a, b, c) == comp(a, b, c) for a, b, c in ROWS)
print(f"对偶式 A + BC 与反函数 (not A) + B(not C) 是否逐行相同 -> {same}; expect False")

print()
print("=== EXP-H: 最小项之和与原式逐行相等（F = AB + (not A)C） ===")
f_h = lambda a, b, c: int((a and b) or ((not a) and c))
sigma = lambda a, b, c: max(minterm(i)(a, b, c) for i in (1, 3, 6, 7))
ok = all(f_h(a, b, c) == sigma(a, b, c) for a, b, c in ROWS)
print(f"F 与 m1+m3+m6+m7 -> {ok}")

print()
print("=== EXP-I: 全体最小项之和为 1、全体最大项之积为 0 ===")
all_min = all(max(minterm(i)(a, b, c) for i in range(8)) == 1 for a, b, c in ROWS)
all_max = all(min(maxterm(i)(a, b, c) for i in range(8)) == 0 for a, b, c in ROWS)
print(f"每一行都至少有一个最小项为 1 -> {all_min}")
print(f"每一行都至少有一个最大项为 0 -> {all_max}")

print()
print("=== EXP-J: 四种运算在位串上的现实用途 ===")
v = 0x7EA
print(f"原值 0x{v:03X} = {v}")
print(f"AND 掩码取低 4 位：0x{v:03X} & 0x00F = 0x{v & 0x00F:03X}（= {v & 0x00F}）")
print(f"OR 置最高位：0x{v:03X} | 0x800 = 0x{v | 0x800:03X}")
print(f"XOR 翻转低 8 位：0x{v:03X} ^ 0x0FF = 0x{v ^ 0x0FF:03X}")
print(f"NOT 取反（按 12 位）：~0x{v:03X} & 0xFFF = 0x{(~v) & 0xFFF:03X}")
print(f"check -> {(v & 0x00F) == 10 and (v | 0x800) == 0xFEA and (v ^ 0x0FF) == 0x715}")

print()
print(f"runtime={time.perf_counter() - T0:.3f}s")
