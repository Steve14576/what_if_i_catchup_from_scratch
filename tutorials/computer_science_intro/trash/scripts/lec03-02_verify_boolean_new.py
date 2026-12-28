# 规模纪律：九组小实验，目标 < 2 秒。
# 本脚本只验证第 03 讲重写后新增/改动的断言；EXP1-EXP6 的原有断言仍由
# scripts/lec03-01_verify_boolean.py 负责，本脚本不改动也不替代它。
#   EXP-A F = A + (not B)C 的最小项行集与最大项行集
#   EXP-B F = (A or B) and (not A or C) 的最小项行集
#   EXP-C A xor B xor C 的最小项行集
#   EXP-D A + (not A)B + AB == A + B；AB + A(not B) + (not A)B == A + B
#   EXP-E (A or B) and (not A or not B) == A xor B
#   EXP-F 反演规则：not(A and (not B or C)) == (not A) or (B and not C)
#   EXP-G 对偶式与反函数不同：A + B*C 的真值 与 (not A) or (B and not C) 的真值
#   EXP-H 最小项之和形式与原表达式逐行相等（F = AB + (not A)C）
#   EXP-I 全体最小项之和为 1、全体最大项之积为 0
from itertools import product

ROWS = list(product((0, 1), repeat=3))


def rows_of(f):
    """返回使 f(A,B,C)=1 的行号 i（i = 4A+2B+C）。"""
    return [4 * a + 2 * b + c for a, b, c in ROWS if f(a, b, c)]


def minterm(i):
    """3 变量第 i 个最小项，变量顺序 A 最高位、C 最低位。"""
    bits = format(i, "03b")

    def m(a, b, c):
        vals = (a, b, c)
        out = 1
        for pos in range(3):
            want_one = bits[pos] == "1"
            if (vals[pos] == 1) != want_one:
                return 0
        return out

    return m


def maxterm(i):
    """3 变量第 i 个最大项，M_i = not m_i。"""
    m = minterm(i)
    return lambda a, b, c: 1 - m(a, b, c)


print("=== EXP-A: F = A + (not B)C ===")
f_a = lambda a, b, c: int(a or ((not b) and c))
ones = rows_of(f_a)
zeros = [i for i in range(8) if i not in ones]
print(f"F=1 rows: {ones}; expect [1, 4, 5, 6, 7]; match -> {ones == [1, 4, 5, 6, 7]}")
print(f"F=0 rows: {zeros}; expect [0, 2, 3]; match -> {zeros == [0, 2, 3]}")

print()
print("=== EXP-B: F = (A or B) and (not A or C) ===")
f_b = lambda a, b, c: int((a or b) and ((not a) or c))
ones = rows_of(f_b)
print(f"F=1 rows: {ones}; expect [2, 3, 5, 7]; match -> {ones == [2, 3, 5, 7]}")

print()
print("=== EXP-C: F = A xor B xor C ===")
f_c = lambda a, b, c: a ^ b ^ c
ones = rows_of(f_c)
print(f"F=1 rows: {ones}; expect [1, 2, 4, 7]; match -> {ones == [1, 2, 4, 7]}")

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
print(f"F=A(not B + C) 的对偶式 A + BC 与反函数 (not A) + B(not C) 是否逐行相同 -> {same}")
print(f"expect False; match -> {same is False}")

print()
print("=== EXP-H: 最小项之和形式与原式逐行相等（F = AB + (not A)C）===")
f_h = lambda a, b, c: int((a and b) or ((not a) and c))
sigma = lambda a, b, c: max(minterm(i)(a, b, c) for i in (1, 3, 6, 7))
ok = all(f_h(a, b, c) == sigma(a, b, c) for a, b, c in ROWS)
print(f"F vs m1+m3+m6+m7 (OR) -> {ok}")

print()
print("=== EXP-I: 全体最小项之和为 1、全体最大项之积为 0 ===")
all_min = all(max(minterm(i)(a, b, c) for i in range(8)) == 1 for a, b, c in ROWS)
all_max = all(min(maxterm(i)(a, b, c) for i in range(8)) == 0 for a, b, c in ROWS)
print(f"sum of all minterms == 1 on every row -> {all_min}")
print(f"product of all maxterms == 0 on every row -> {all_max}")
