# 规模纪律：八组小实验，目标 < 2 秒。
# 验证第 04 讲（门电路、组合逻辑与时序逻辑）正文引用的行为：
#   EXP-A 六种门的真值表
#   EXP-B 只用 NAND / 只用 NOR 构造 NOT/AND/OR/XOR
#   EXP-C 半加器与全加器
#   EXP-D 4 位行波进位加法器
#   EXP-E 多数表决器
#   EXP-F SR 锁存器（NOR 型）的置位/复位/保持/禁止态
#   EXP-G 门控 D 锁存器与上升沿 D 触发器在同一输入序列上的差异
#   EXP-H 2 位寄存器在同一个时钟上升沿同时采样
from itertools import product


# ---------- 基本门 ----------
def AND(a, b):
    return a & b


def OR(a, b):
    return a | b


def NOT(a):
    return 1 - a


def XOR(a, b):
    return a ^ b


def NAND(a, b):
    return 1 - (a & b)


def NOR(a, b):
    return 1 - (a | b)


# ---------- 只用 NAND 构造 ----------
def NOT_from_NAND(a):
    return NAND(a, a)


def AND_from_NAND(a, b):
    return NAND(NAND(a, b), NAND(a, b))


def OR_from_NAND(a, b):
    return NAND(NAND(a, a), NAND(b, b))


def XOR_from_NAND(a, b):
    n1 = NAND(a, b)
    n2 = NAND(a, n1)
    n3 = NAND(b, n1)
    return NAND(n2, n3)


# ---------- 只用 NOR 构造 ----------
def NOT_from_NOR(a):
    return NOR(a, a)


def AND_from_NOR(a, b):
    return NOR(NOR(a, a), NOR(b, b))


def OR_from_NOR(a, b):
    return NOR(NOR(a, b), NOR(a, b))


def XOR_from_NOR(a, b):
    n1 = NOR(a, b)
    n2 = NOR(a, n1)
    n3 = NOR(b, n1)
    n4 = NOR(n2, n3)
    return NOR(n4, n4)


# ---------- 组合逻辑 ----------
def half_adder(a, b):
    return XOR(a, b), AND(a, b)


def full_adder(a, b, cin):
    s = XOR(XOR(a, b), cin)
    cout = OR(AND(a, b), AND(cin, XOR(a, b)))
    return s, cout


def ripple_add(a, b, cin=0, bits=4):
    carries = [cin]
    sums = []
    for i in range(bits):
        ai = (a >> i) & 1
        bi = (b >> i) & 1
        s, c = full_adder(ai, bi, carries[-1])
        sums.append(s)
        carries.append(c)
    result = sum(s << i for i, s in enumerate(sums))
    return result, carries


def majority(a, b, c):
    return OR(OR(AND(a, b), AND(a, c)), AND(b, c))


# ---------- 时序逻辑 ----------
def sr_latch_nor(s, r, q):
    """返回 (q, 状态说明)。s=r=1 为禁止态。"""
    if s == 1 and r == 1:
        return None, "禁止态"
    if s == 1:
        return 1, "置位"
    if r == 1:
        return 0, "复位"
    return q, "保持"


def gated_d_latch(en, d, q):
    return d if en else q


def d_ff_rising(clk_prev, clk_now, d, q):
    return d if (clk_prev == 0 and clk_now == 1) else q


# ================= 实验 =================
print("=== EXP-A: 六种门真值表 ===")
print("A B | AND OR XOR NAND NOR")
for a, b in product((0, 1), repeat=2):
    print(f"{a} {b} |  {AND(a, b)}   {OR(a, b)}   {XOR(a, b)}   {NAND(a, b)}    {NOR(a, b)}")
print("NOT: 0->1, 1->0")

print()
print("=== EXP-B: 只用 NAND / 只用 NOR 构造 NOT/AND/OR/XOR ===")
ok = True
for a, b in product((0, 1), repeat=2):
    checks = {
        "NAND->NOT": NOT_from_NAND(a) == NOT(a),
        "NAND->AND": AND_from_NAND(a, b) == AND(a, b),
        "NAND->OR": OR_from_NAND(a, b) == OR(a, b),
        "NAND->XOR": XOR_from_NAND(a, b) == XOR(a, b),
        "NOR->NOT": NOT_from_NOR(a) == NOT(a),
        "NOR->AND": AND_from_NOR(a, b) == AND(a, b),
        "NOR->OR": OR_from_NOR(a, b) == OR(a, b),
        "NOR->XOR": XOR_from_NOR(a, b) == XOR(a, b),
    }
    ok = ok and all(checks.values())
    print(f"A={a},B={b}: " + " ".join(f"{k}={v}" for k, v in checks.items()))
print(f"all constructs correct -> {ok}")
print("gate counts: NAND 造 XOR 用 4 个门；NOR 造 XOR 用 5 个门")

print()
print("=== EXP-C: 半加器与全加器 ===")
print("半加器 A B | S C")
for a, b in product((0, 1), repeat=2):
    s, c = half_adder(a, b)
    print(f"      {a} {b} | {s} {c}")
print("全加器 A B Cin | S Cout")
for a, b, cin in product((0, 1), repeat=3):
    s, cout = full_adder(a, b, cin)
    print(f"      {a} {b}  {cin}  | {s}  {cout}")

print()
print("=== EXP-D: 4 位行波进位加法器 ===")
for a, b in [(3, 5), (15, 1), (7, 9), (10, 6)]:
    result, carries = ripple_add(a, b, 0, 4)
    print(f"{a}+{b}: 低 4 位结果={result}, 各级进位(从 cin 到 cout)={carries}, "
          f"溢出={carries[-1]}, 正确值={a + b}")
print("expect: 3+5=8 无溢出; 15+1 低 4 位 0 且溢出 1; 7+9=16 低 4 位 0 溢出 1; 10+6=16 低 4 位 0 溢出 1")

print()
print("=== EXP-E: 多数表决器 AB+AC+BC ===")
ok = all(majority(a, b, c) == int(a + b + c >= 2) for a, b, c in product((0, 1), repeat=3))
print(f"与“至少两个为 1”逐行一致 -> {ok}")

print()
print("=== EXP-F: SR 锁存器（NOR 型） ===")
q = 0
seq = [(1, 0), (0, 0), (0, 1), (0, 0), (0, 1), (1, 1)]
for s, r in seq:
    q_new, note = sr_latch_nor(s, r, q)
    shown = "禁止" if q_new is None else q_new
    print(f"S={s} R={r}: Q 由 {q} -> {shown}（{note}）")
    if q_new is not None:
        q = q_new

print()
print("=== EXP-G: 门控 D 锁存器 vs 上升沿 D 触发器 ===")
steps = [(0, 1), (1, 1), (1, 0), (0, 1), (1, 1), (1, 0)]
q_latch, q_ff, clk_prev = 0, 0, 0
print("步骤 | 时钟 D | 锁存器Q | 触发器Q | 说明")
for i, (clk, d) in enumerate(steps, 1):
    q_latch = gated_d_latch(clk, d, q_latch)
    q_ff = d_ff_rising(clk_prev, clk, d, q_ff)
    note = ""
    if clk_prev == 0 and clk == 1:
        note = "上升沿：触发器采样 D"
    elif clk == 1:
        note = "时钟仍高：锁存器透明，触发器不再采样"
    else:
        note = "时钟低：两者都保持"
    print(f"  {i}  |  {clk}   {d} |    {q_latch}    |    {q_ff}    | {note}")
    clk_prev = clk
print("差异出现在步骤 3、4、6：锁存器跟随 D，触发器只在上升沿采样")

print()
print("=== EXP-H: 2 位寄存器在同一个上升沿同时采样 ===")
q0, q1 = 0, 0
clk_prev = 0
for clk, d0, d1 in [(0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 1, 0), (1, 1, 0)]:
    new0 = d_ff_rising(clk_prev, clk, d0, q0)
    new1 = d_ff_rising(clk_prev, clk, d1, q1)
    print(f"时钟={clk} D1D0={d1}{d0}: Q1Q0 由 {q1}{q0} -> {new1}{new0}")
    q0, q1 = new0, new1
    clk_prev = clk
print("两次 D 同时变化只发生在上升沿：步骤 3 时钟仍高、D0 变化，Q0 不变")
