# lec04-01_verify_gates_sequential.py
# 规模纪律：目标 < 1 秒。验证第 04 讲：通用门构造、门真值表、半/全加器、锁存器与触发器的区别。

def NAND(a, b):
    return int(not (a and b))

def NOR(a, b):
    return int(not (a or b))

def NOT_from_NAND(a):
    return NAND(a, a)

def AND_from_NAND(a, b):
    return NOT_from_NAND(NAND(a, b))

def OR_from_NAND(a, b):
    return NAND(NOT_from_NAND(a), NOT_from_NAND(b))

def XOR_from_NAND(a, b):
    n1 = NAND(a, b)
    n2 = NAND(a, n1)
    n3 = NAND(b, n1)
    return NAND(n2, n3)

def NOT_from_NOR(a):
    return NOR(a, a)

def OR_from_NOR(a, b):
    return NOT_from_NOR(NOR(a, b))

def AND_from_NOR(a, b):
    return NOR(NOT_from_NOR(a), NOT_from_NOR(b))

def XOR_from_NOR(a, b):
    # use NOT/OR/AND primitives built only from NOR: (A+B)(A'+B')
    return AND_from_NOR(OR_from_NOR(a, b), OR_from_NOR(NOT_from_NOR(a), NOT_from_NOR(b)))

def main():
    print("=== EXP1 universal gates truth tables ===")
    for a, b in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        print(f"A={a} B={b}: NAND={NAND(a,b)} NOR={NOR(a,b)}")

    print("=== EXP2 build NOT/AND/OR/XOR using only NAND ===")
    for a, b in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        print(f"A={a} B={b}: NOT_NAND(A)={NOT_from_NAND(a)} AND={AND_from_NAND(a,b)} OR={OR_from_NAND(a,b)} XOR={XOR_from_NAND(a,b)}")
    print("=== EXP3 build NOT/AND/OR/XOR using only NOR ===")
    for a, b in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        print(f"A={a} B={b}: NOT_NOR(A)={NOT_from_NOR(a)} AND={AND_from_NOR(a,b)} OR={OR_from_NOR(a,b)} XOR={XOR_from_NOR(a,b)}")

    print("=== EXP4 half adder and full adder truth tables ===")
    for a, b in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        print(f"half: A={a} B={b} sum={a ^ b} carry={a & b}")
    for a, b, cin in [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]:
        s = a ^ b ^ cin
        cout = (a & b) | (cin & (a ^ b))
        print(f"full: A={a} B={b} Cin={cin} sum={s} Cout={cout}")

    print("=== EXP5 majority function AB+AC+BC ===")
    for a, b, c in [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]:
        got = int(bool((a and b) or (a and c) or (b and c)))
        expect = int(a + b + c >= 2)
        print(f"{a}{b}{c} -> {got} (expect {expect}, match={got == expect})")

    print("=== EXP6 D latch (level-sensitive) vs D flip-flop (edge-triggered) ===")
    steps = [
        (0, 0),  # clk, D
        (1, 1),  # rising edge, D=1
        (1, 0),  # clk stays high, D changes -> latch transparent, flip-flop holds
        (0, 1),  # falling edge, D changes
        (1, 0),  # rising edge, D=0
    ]
    latch_q = 0
    ff_q = 0
    prev_clk = 0
    for step, (clk, d) in enumerate(steps):
        if clk == 1:          # gated D latch transparent while clk=1
            latch_q = d
        if prev_clk == 0 and clk == 1:  # rising edge samples D
            ff_q = d
        print(f"step {step}: clk={clk} D={d} -> latch_Q={latch_q}, flipflop_Q={ff_q}")
        prev_clk = clk

if __name__ == "__main__":
    main()
