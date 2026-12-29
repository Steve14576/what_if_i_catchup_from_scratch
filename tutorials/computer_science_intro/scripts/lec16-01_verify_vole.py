# 规模纪律：八组小实验，目标 < 2 秒。不碰网络。
# 第 16 讲（计算机体系结构与机器语言）正文引用的全部行为断言。
#   EXP1 指令字长与位字段划分
#   EXP2 寻址方式：立即 vs 直接
#   EXP3 取指—译码—执行三步里 PC 的变化
#   EXP4 数据传输类指令（载入/存储）
#   EXP5 算术逻辑类指令（加/或/与/异或）
#   EXP6 控制类指令（条件跳转与停机）
#   EXP7 存储程序：程序与数据同存，指令可改数据
#   EXP8 机器码不可移植：同一串位在另一套指令集下含义不同

MEM = [0] * 256          # 256 个内存单元
REG = [0] * 16           # 16 个寄存器 R0–RF
PC = 0                   # 程序计数器


def hex4(n):
    return f"{n:04X}"


def step():
    """取指 → 译码 → 执行一步；返回 (指令字, 助记符, 说明)。"""
    global PC
    word = MEM[PC]
    op = (word >> 12) & 0xF
    r = (word >> 8) & 0xF
    x = (word >> 4) & 0xF
    y = word & 0xF
    xy = (x << 4) | y
    note = ""
    if op == 1:                       # 1RXY  LOAD R ← M[XY]
        REG[r] = MEM[xy]
        note = f"R{r} ← M[{xy:02X}] = {REG[r]}"
        PC += 1
    elif op == 2:                     # 2RXY  LOAD R ← XY（立即）
        REG[r] = xy
        note = f"R{r} ← {xy:02X}（立即数）"
        PC += 1
    elif op == 3:                     # 3RXY  STORE M[XY] ← R
        MEM[xy] = REG[r]
        note = f"M[{xy:02X}] ← R{r} = {REG[r]}"
        PC += 1
    elif op == 5:                     # 5RST  ADD R ← S + T
        s = (word >> 4) & 0xF
        t = word & 0xF
        REG[r] = (REG[s] + REG[t]) & 0xFF
        note = f"R{r} ← R{s} + R{t} = {REG[r]}"
        PC += 1
    elif op == 7:                     # 70RS  OR  R ← R OR S（R 在第 4–7 位）
        s = word & 0xF
        r = x
        REG[r] = REG[r] | REG[s]
        note = f"R{r} ← R{r} OR R{s} = {REG[r]}"
        PC += 1
    elif op == 8:                     # 80RS  AND R ← R AND S
        s = word & 0xF
        r = x
        REG[r] = REG[r] & REG[s]
        note = f"R{r} ← R{r} AND R{s} = {REG[r]}"
        PC += 1
    elif op == 9:                     # 90RS  XOR R ← R XOR S
        s = word & 0xF
        r = x
        REG[r] = REG[r] ^ REG[s]
        note = f"R{r} ← R{r} XOR R{s} = {REG[r]}"
        PC += 1
    elif op == 0xB:                   # BRXY  JUMP 若 R=0 则跳到 XY
        if REG[r] == 0:
            PC = xy
            note = f"R{r}=0，跳到 {xy:02X}"
        else:
            PC += 1
            note = f"R{r}≠0，继续"
    elif op == 0xC:                   # C000  HALT
        note = "停机"
    else:
        note = f"未定义的操作码 {op:X}"
        PC += 1
    return word, note, op


def reset():
    global PC
    MEM[:] = [0] * 256
    REG[:] = [0] * 16
    PC = 0


print("=== EXP1: 指令字长与位字段划分 ===")
word = 0x1A2B
op, r, x, y = (word >> 12) & 0xF, (word >> 8) & 0xF, (word >> 4) & 0xF, word & 0xF
print(f"指令字 {hex4(word)} = 16 位")
print(f"操作码 {op:X}（高 4 位）  寄存器 {r:X}（次 4 位）  "
      f"操作数 {x:X}{y:X}（低 8 位）")
print("check -> " + str(op == 1 and r == 0xA and x == 2 and y == 0xB))

print()
print("=== EXP2: 寻址方式：立即 vs 直接 ===")
reset()
MEM[0] = 0x20A5        # 2 0 A 5  -> R0 ← A5（立即数 165）
MEM[1] = 0x10A5        # 1 0 A 5  -> R0 ← M[A5]
MEM[0xA5] = 0x3C
step()
print(f"执行 20A5 后 R0 = {REG[0]}（立即寻址：操作数就是数本身）")
step()
print(f"再执行 10A5 后 R0 = {REG[0]}（直接寻址：操作数是地址，取 M[A5]=0x3C）")
print("check -> " + str(REG[0] == 0x3C))

print()
print("=== EXP3: 取指—译码—执行里 PC 的变化 ===")
reset()
MEM[0] = 0x20FF        # R0 ← FF
MEM[1] = 0x2101        # R1 ← 01
MEM[2] = 0xC000        # HALT
for i in range(3):
    before = PC
    w, note, op = step()
    print(f"PC {before:02X} -> 取指令 {hex4(w)} -> {note} -> PC={PC:02X}")
print("check -> " + str(PC == 2))

print()
print("=== EXP4: 数据传输类指令（载入/存储） ===")
reset()
MEM[0] = 0x2064        # R0 ← 64（立即）
MEM[1] = 0x3064        # M[64] ← R0（存储）
w, note, op = step()
w, note, op = step()
print(f"执行两条后 M[64] = {MEM[0x64]:02X}")
print("check -> " + str(MEM[0x64] == 0x64))

print()
print("=== EXP5: 算术逻辑类指令 ===")
reset()
MEM[0] = 0x200A        # R0 ← 0A
MEM[1] = 0x2103        # R1 ← 03
MEM[2] = 0x5012        # R0 ← R1 + R2? 这里用 5 R S T = 5 0 1 2 -> R0 ← R1+R2
MEM[3] = 0xC000
for _ in range(3):
    step()
print(f"R0 = {REG[0]:02X}（R1+R2，R2 为 0）")
reset()
MEM[0] = 0x200A
MEM[1] = 0x2103
MEM[2] = 0x7001        # 7 0 0 1 -> R0 ← R0 OR R1
MEM[3] = 0xC000
for _ in range(3):
    step()
print(f"OR 后 R0 = {REG[0]:02X}（0A OR 03 = 0B）")
reset()
MEM[0] = 0x200A
MEM[1] = 0x2103
MEM[2] = 0x8001        # AND
MEM[3] = 0xC000
for _ in range(3):
    step()
print(f"AND 后 R0 = {REG[0]:02X}（0A AND 03 = 02）")
reset()
MEM[0] = 0x200A
MEM[1] = 0x2103
MEM[2] = 0x9001        # XOR
MEM[3] = 0xC000
for _ in range(3):
    step()
print(f"XOR 后 R0 = {REG[0]:02X}（0A XOR 03 = 09）")
print("check -> " + str(REG[0] == 0x09))

print()
print("=== EXP6: 控制类指令（条件跳转与停机） ===")
reset()
MEM[0] = 0x2000        # R0 ← 00（为跳转做准备）
MEM[1] = 0xB004        # B 0 0 4 -> 若 R0=0 跳到 04
MEM[2] = 0x21FF        # 被跳过的指令：R1 ← FF
MEM[3] = 0xC000
MEM[4] = 0x2142        # R1 ← 42
MEM[5] = 0xC000
for _ in range(4):
    w, note, op = step()
    print(f"{hex4(w)} -> {note}")
print(f"最终 R1 = {REG[1]:02X}")
print("check -> " + str(REG[1] == 0x42))

print()
print("=== EXP7: 存储程序：程序与数据同存 ===")
reset()
MEM[0] = 0x2105        # R1 ← 05（程序区的一条指令）
MEM[0x30] = 0x2142     # 同一个 16 位字放在我们习惯叫“数据区”的地方
print(f"M[00] 当指令看 = 2105；当数据看，它只是整数 {MEM[0]}")
print(f"M[30] 当数据看，它只是整数 {MEM[0x30]}（0x{MEM[0x30]:04X}）")
print("让 PC 指向 30 号单元：")
PC = 0x30
w, note, op = step()
print(f"PC=30 取到 {hex4(w)} -> {note}")
print(f"此时 R1 = {REG[1]:02X}")
print("说明：内存里没有“指令”与“数据”的区分，是 PC 决定把哪个单元当指令")
print("check -> " + str(REG[1] == 0x42 and MEM[0x30] == 0x2142))

print()
print("=== EXP8: 机器码不可移植 ===")
w = 0x2103
print(f"同一串位 {hex4(w)} 在本模拟器里 = 操作码 2（立即载入）R1 ← 03")
print("换一套指令集，0x2 可以是别的操作 → 机器码不能跨 CPU 直接跑")
print("check -> " + str(((w >> 12) & 0xF) == 2))
