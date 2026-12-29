# 规模纪律：八组小实验，目标 < 2 秒。不碰网络。
# 第 17 讲（程序执行与算术/逻辑指令）正文引用的全部行为断言。
#   EXP1 三步循环里 PC 与寄存器怎么变
#   EXP2 位宽：CPU 一次处理多少位
#   EXP3 AND / OR / XOR 在位串上的效果（掩码、置位、翻转）
#   EXP4 逻辑移位与循环移位
#   EXP5 补码与"用加法做减法"
#   EXP6 条件跳转靠标志位实现 if
#   EXP7 程序改了自己的指令
#   EXP8 跳转与函数调用的差别

REG = [0] * 16
MEM = [0] * 256
PC = 0
ZFLAG = 0          # 零标志：运算结果为 0 时置 1


def step():
    global PC, ZFLAG
    w = MEM[PC]
    op = (w >> 12) & 0xF
    r = (w >> 8) & 0xF
    x = (w >> 4) & 0xF
    y = w & 0xF
    xy = (x << 4) | y
    if op == 1:                      # 1RXY LOAD 直接
        REG[r] = MEM[xy]
        ZFLAG = 1 if REG[r] == 0 else 0
        PC += 1
        return f"R{r} ← M[{xy:02X}] = {REG[r]:02X}"
    if op == 2:                      # 2RXY LOAD 立即
        REG[r] = xy
        ZFLAG = 1 if REG[r] == 0 else 0
        PC += 1
        return f"R{r} ← {xy:02X}"
    if op == 3:                      # 3RXY STORE
        MEM[xy] = REG[r]
        PC += 1
        return f"M[{xy:02X}] ← R{r}"
    if op == 5:                      # 5RST ADD（寄存器相加）
        s, t = x, y
        res = (REG[s] + REG[t]) & 0xFF
        REG[r] = res
        ZFLAG = 1 if res == 0 else 0
        PC += 1
        return f"R{r} ← R{s}+R{t} = {res:02X}"
    if op == 7:                      # 70RS OR
        s = y
        r = x
        REG[r] = (REG[r] | REG[s]) & 0xFF
        ZFLAG = 1 if REG[r] == 0 else 0
        PC += 1
        return f"R{r} ← R{r} OR R{s} = {REG[r]:02X}"
    if op == 8:                      # 80RS AND
        s = y
        r = x
        REG[r] = (REG[r] & REG[s]) & 0xFF
        ZFLAG = 1 if REG[r] == 0 else 0
        PC += 1
        return f"R{r} ← R{r} AND R{s} = {REG[r]:02X}"
    if op == 9:                      # 90RS XOR
        s = y
        r = x
        REG[r] = (REG[r] ^ REG[s]) & 0xFF
        ZFLAG = 1 if REG[r] == 0 else 0
        PC += 1
        return f"R{r} ← R{r} XOR R{s} = {REG[r]:02X}"
    if op == 0xB:                    # BRXY 若零标志为 1 跳到 XY
        if ZFLAG == 1:
            PC = xy
            return f"零标志=1，PC 改为 {xy:02X}"
        PC += 1
        return "零标志=0，顺序执行"
    if op == 0xC:
        return "HALT 停机"
    return f"未定义指令 {w:04X}"


def reset():
    global PC, ZFLAG
    MEM[:] = [0] * 256
    REG[:] = [0] * 16
    PC = 0
    ZFLAG = 0


print("=== EXP1: 三步循环里 PC 与寄存器怎么变 ===")
reset()
MEM[0] = 0x2050        # R0 ← 50
MEM[1] = 0x2150        # R1 ← 50  —— 注意直接载入操作数只有 8 位，所以 0x50
MEM[2] = 0xC000
for i in range(2):
    w = MEM[PC]
    desc = step()
    print(f"第 {i + 1} 步：PC={PC - 1:02X} 取出 {w:04X} -> {desc}；执行后 PC={PC:02X}")
print("check -> " + str(REG[0] == 0x50 and PC == 2))

print()
print("=== EXP2: 位宽：CPU 一次处理多少位 ===")
for n in (8, 16, 32, 64):
    print(f"{n} 位：一个寄存器能存 0~{2 ** n - 1}；无符号最大值即 {2 ** n - 1}")
print("check -> " + str(2 ** 8 - 1 == 255 and 2 ** 32 - 1 == 4294967295))

print()
print("=== EXP3: AND / OR / XOR 在位串上的效果 ===")
val = 0b11001010       # 0xCA
mask = 0b00001111      # 0x0F
print(f"数据 {val:08b} AND 掩码 {mask:08b} = {val & mask:08b}（高 4 位被清零）")
print(f"数据 {val:08b} OR  掩码 {mask:08b} = {val | mask:08b}（低 4 位被置 1）")
print(f"数据 {val:08b} XOR 掩码 {mask:08b} = {val ^ mask:08b}（低 4 位被翻转）")
print("check -> " + str((val & mask) == 0x0A and (val | mask) == 0xCF
                          and (val ^ mask) == 0xC5))

print()
print("=== EXP4: 逻辑移位与循环移位 ===")
b = 0b10110010         # 0xB2


def rol8(v, n):
    n %= 8
    return ((v << n) | (v >> (8 - n))) & 0xFF


def ror8(v, n):
    return rol8(v, 8 - (n % 8))


print(f"原值 {b:08b}（0x{b:02X} = {b}）")
print(f"逻辑左移 1 位：{(b << 1) & 0xFF:08b}（0x{(b << 1) & 0xFF:02X}，高位被挤出、低位补 0）")
print(f"逻辑右移 1 位：{b >> 1:08b}（0x{b >> 1:02X}，低位被挤出、高位补 0）")
print(f"循环左移 1 位：{rol8(b, 1):08b}（0x{rol8(b, 1):02X}，高位绕回低位）")
print(f"循环右移 1 位：{ror8(b, 1):08b}（0x{ror8(b, 1):02X}，低位绕回高位）")
print("check -> " + str(ror8(b, 8) == b and rol8(b, 8) == b))

print()
print("=== EXP5: 补码与“用加法做减法” ===")


def comp8(x):
    return (~x + 1) & 0xFF


for a, b in [(20, 8), (8, 20), (50, 50)]:
    s = (a + comp8(b)) & 0xFF
    print(f"{a} - {b}：{b} 的补码为 {comp8(b):08b}；{a} + 补码 = {s}（十进制 {s}），"
          f"与直接相减一致：{s == (a - b) & 0xFF}")
print("check -> " + str(((20 + comp8(8)) & 0xFF) == 12
                          and ((8 + comp8(20)) & 0xFF) == ((8 - 20) & 0xFF)))

print()
print("=== EXP6: 条件跳转靠标志位实现 if ===")
ADDR = 0x10

def run_case(val):
    reset()
    MEM[0] = 0x1000 | ADDR        # LOAD R0 ← M[ADDR]
    MEM[1] = 0xB005               # JUMP 若零标志=1 到 05
    MEM[2] = 0x2102               # 否则 R1 ← 02
    MEM[3] = 0xC000
    MEM[5] = 0x2101               # 是则 R1 ← 01
    MEM[6] = 0xC000
    MEM[ADDR] = val
    trace = []
    for _ in range(3):
        w = MEM[PC]
        trace.append(f"PC={PC:02X} {w:04X} -> {step()}")
    return REG[1], trace


r0_case, tr1 = run_case(0)
for ln in tr1:
    print(ln)
print(f"M[{ADDR:02X}]=0 时 R1 = {r0_case}")
r7_case, tr2 = run_case(7)
for ln in tr2:
    print(ln)
print(f"M[{ADDR:02X}]=7 时 R1 = {r7_case}")
print("check -> " + str(r0_case == 1 and r7_case == 2))

print()
print("=== EXP7: 程序改了自己的指令（自修改代码） ===")
reset()
MEM[0] = 0x1030        # 00: LOAD R0 ← M[30]   从数据区取一个“指令字”
MEM[1] = 0x3003        # 01: STORE R0 → M[03]  把它写进 03 号单元，覆盖那条指令
MEM[2] = 0x2100        # 02: R1 ← 00（无害的过渡指令）
MEM[3] = 0xC000        # 03: 原本是 HALT —— 会被覆盖
MEM[0x30] = 0x2142     # 30: 数据区放着“R1 ← 42”
print("执行前：03 号单元 =", f"{MEM[3]:04X}")
for _ in range(2):
    w = MEM[PC]
    print(f"PC={PC:02X} 取 {w:04X} -> {step()}")
print(f"此刻 03 号已被改成 {MEM[3]:04X}（原来是 C000）")
for _ in range(2):
    w = MEM[PC]
    print(f"PC={PC:02X} 取 {w:04X} -> {step()}")
print(f"最终 R1 = {REG[1]:02X}（若没改，03 号是 HALT，会在那里停机且 R1 保持 00）")
print("check -> " + str(REG[1] == 0x42))

print()
print("=== EXP8: 跳转与函数调用的差别 ===")

# 一段程序：主程序在 0–3，子程序在 10–12
prog = {
    0: ("SET", "R0", 1),       # 主程序：R0 ← 1
    1: ("CALL", 10, None),     # 调用子程序（返回地址由机器记下）
    2: ("SET", "R2", 99),      # 主程序：R2 ← 99（应该回来执行）
    3: ("HALT", None, None),
    10: ("SET", "R1", 7),      # 子程序：R1 ← 7
    11: ("RET", None, None),   # 返回
}


def run(mode):
    pc, stack, out, trace = 0, [], {}, []
    for _ in range(20):
        ins = prog.get(pc)
        if ins is None:
            trace.append(f"{pc:02d}: 越界，停")
            break
        m = ins[0]
        if m == "SET":
            out[ins[1]] = ins[2]
            trace.append(f"{pc:02d}: {ins[1]} ← {ins[2]}")
            pc += 1
        elif m == "CALL":
            target = ins[1]
            if mode == "jump":
                trace.append(f"{pc:02d}: JUMP {target}（不存返回地址）")
                pc = target            # 不压栈
            else:
                stack.append(pc + 1)
                trace.append(f"{pc:02d}: CALL {target}（压栈返回地址 {pc + 1}）")
                pc = target
        elif m == "RET":
            if stack:
                back = stack.pop()
                trace.append(f"{pc:02d}: RET（从栈取回 {back}）")
                pc = back
            else:
                trace.append(f"{pc:02d}: RET 时栈空，无处可回 → 停")
                break
        elif m == "HALT":
            trace.append(f"{pc:02d}: HALT")
            break
    return trace, out


tj, rj = run("jump")
for ln in tj:
    print(ln)
print(f"当成跳转执行后：{rj}")
tc, rc = run("call")
for ln in tc:
    print(ln)
print(f"当成函数调用执行后：{rc}")
print("check -> " + str("R2" not in rj and rc.get("R2") == 99 and rc.get("R1") == 7))
