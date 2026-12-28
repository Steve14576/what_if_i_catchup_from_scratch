# lec03-01_verify_boolean.py
# 规模纪律：目标 < 1 秒。验证第 03 讲：布尔运算真值表、常用定律、最小项/最大项与标准式。
from itertools import product

def main():
    print("=== EXP1 basic Boolean truth tables ===")
    print("A B | AND OR XOR")
    for a, b in product((0, 1), repeat=2):
        print(f"{a} {b} |  {a & b}   {a | b}   {a ^ b}")
    print("NOT: 0->1, 1->0")

    print("=== EXP2 verify common laws for all assignments ===")
    laws = {
        "DeMorgan1: not(A and B) == (not A) or (not B)": lambda a, b, c: ((not (a and b)) == ((not a) or (not b))),
        "DeMorgan2: not(A or B) == (not A) and (not B)": lambda a, b, c: ((not (a or b)) == ((not a) and (not b))),
        "distrib1: A and (B or C) == (A and B) or (A and C)": lambda a, b, c: ((a and (b or c)) == ((a and b) or (a and c))),
        "distrib2: A or (B and C) == (A or B) and (A or C)": lambda a, b, c: ((a or (b and c)) == ((a or b) and (a or c))),
        "absorption1: A or (A and B) == A": lambda a, b, c: ((a or (a and b)) == a),
        "absorption2: A and (A or B) == A": lambda a, b, c: ((a and (a or b)) == a),
        "absorb-extra: A or ((not A) and B) == A or B": lambda a, b, c: ((a or ((not a) and b)) == (a or b)),
        "A and ((not A) or B) == A and B": lambda a, b, c: ((a and ((not a) or b)) == (a and b)),
        "XOR definition: A xor B == (A and not B) or (not A and B)": lambda a, b, c: ((a ^ b) == int(bool((a and (not b)) or (not a and b)))),
        "XOR with 1: A xor 1 == not A": lambda a, b, c: ((a ^ 1) == int(not a)),
    }
    for name, fn in laws.items():
        ok = all(fn(a, b, c) for a, b, c in product((0, 1), repeat=3))
        print(f"{name} -> all assignments ok = {ok}")

    print("=== EXP3 3-variable minterms/maxterms property ===")
    names = "ABC"
    for i in range(8):
        bits = format(i, "03b")
        m = [int(bits[j]) if bits[j] == "1" else 1 - int(bits[j]) for j in range(3)]
        # m_i is 1 only at row i
        truth_m = [1 if (a, b, c) == tuple(int(x) for x in bits) else 0
                   for a, b, c in product((0, 1), repeat=3)]
        M_truth = [1 - v for v in truth_m]  # M_i = not m_i
        print(f"i={i} {bits}: m_{i} true only at {bits} -> sum={sum(truth_m)}; M_{i}=not m_{i} -> sum={sum(M_truth)}")

    print("=== EXP4 majority function canonical minterms ===")
    ones = []
    for i in range(8):
        bits = format(i, "03b")
        a, b, c = (int(x) for x in bits)
        f = int(a + b + c >= 2)
        if f:
            ones.append(i)
    print("majority true rows (i):", ones, "-> Sigma m(3,5,6,7)")
    print("maxterm indices where F=0:", [i for i in range(8) if i not in ones], "-> Pi M(0,1,2,4)")

    print("=== EXP5 F = AB + (not A)C minterm set ===")
    ones = []
    for i in range(8):
        bits = format(i, "03b")
        A, B, C = (int(x) for x in bits)
        F = int((A and B) or ((not A) and C))
        if F:
            ones.append(i)
    print("F=AB+A'C true rows:", ones, "expect [1,3,6,7]")

    print("=== EXP6 simplification examples ===")
    print("A + A'B == A + B verified above")
    print("AB + AB' == A(B+B') == A: truth check",
          all((int(a and b) or int(a and (not b))) == a for a, b in product((0, 1), repeat=2)))
    print("(A+B)(A+C) == A + BC: truth check",
          all(((a or b) and (a or c)) == (a or (b and c)) for a, b, c in product((0, 1), repeat=3)))

if __name__ == "__main__":
    main()
