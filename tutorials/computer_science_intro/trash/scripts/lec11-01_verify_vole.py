# lec09-01_verify_vole.py
# 规模纪律：目标 < 1 秒。验证第 09/10 讲：Vole 机器模拟器（附录 C 指令集），执行一个求和循环。
class Vole:
    def __init__(self):
        self.mem = [0] * 256
        self.reg = [0] * 16
        self.pc = 0
        self.ir = 0
        self.steps = 0

    def load(self, instructions):
        for i, ins in enumerate(instructions):
            self.mem[i] = int(ins, 16)

    def step(self, verbose=False):
        addr = self.pc
        self.ir = self.mem[addr]
        op = (self.ir >> 12) & 0xF
        d2 = (self.ir >> 8) & 0xF
        d1 = (self.ir >> 4) & 0xF
        d0 = self.ir & 0xF
        xy = self.ir & 0xFF
        old_pc = self.pc
        self.pc = (self.pc + 1) & 0xFF
        self.steps += 1
        if op == 1:  # 1RXY: load R from memory XY
            self.reg[d2] = self.mem[xy]
        elif op == 2:  # 2RXY: load R with immediate XY
            self.reg[d2] = xy
        elif op == 3:  # 3RXY: store R to memory XY
            self.mem[xy] = self.reg[d2]
        elif op == 4:  # 40RS: copy R to S
            if d2 == 0:
                self.reg[d0] = self.reg[d1]
        elif op == 5:  # 5RST: R = S + T (two's complement 8-bit)
            self.reg[d2] = (self.reg[d1] + self.reg[d0]) & 0xFF
        elif op in (7, 8, 9):  # 7/8/9 RST: OR / AND / XOR
            if op == 7:
                v = self.reg[d1] | self.reg[d0]
            elif op == 8:
                v = self.reg[d1] & self.reg[d0]
            else:
                v = self.reg[d1] ^ self.reg[d0]
            self.reg[d2] = v
        elif op == 10:  # AR0X: rotate R right X times
            v = self.reg[d2]
            for _ in range(d0 % 8):
                v = ((v >> 1) | ((v & 1) << 7)) & 0xFF
            self.reg[d2] = v
        elif op == 11:  # BRXY: jump to XY if R == R0
            if self.reg[d2] == self.reg[0]:
                self.pc = xy
        elif op == 12:  # C000 halt
            if verbose:
                print(f"pc={old_pc:02X} ir={self.ir:04X} HALT")
            return False
        if verbose:
            print(f"pc={old_pc:02X} ir={self.ir:04X} -> pc={self.pc:02X} R1={self.reg[1]:02X} R2={self.reg[2]:02X} R5={self.reg[5]:02X}")
        return self.steps < 1000

    def run(self, verbose=False):
        while self.step(verbose):
            pass
        return self.steps

def main():
    program = [
        "2000",  # 00: R0 = 0 (permanent zero)
        "2100",  # 01: R1 = 0 (sum)
        "2201",  # 02: R2 = 1 (counter)
        "2301",  # 03: R3 = 1 (increment)
        "24FC",  # 04: R4 = -4 (compare target)
        "5524",  # 05: R5 = R2 + R4  (counter - 4)
        "B50B",  # 06: if R5 == R0 jump to 0B (exit)
        "5112",  # 07: R1 = R1 + R2  (sum += counter)
        "5232",  # 08: R2 = R2 + R3  (counter += 1)
        "B005",  # 09: if R0 == R0 jump to 05
        "C000",  # 0A: halt
        "C000",  # 0B: halt (exit)
    ]
    vm = Vole()
    vm.load(program)
    print("=== EXP1 Vole program: sum 1+2+3 ===")
    steps = vm.run(verbose=False)
    print("steps =", steps)
    print("R1 (sum) =", vm.reg[1], "expect 6")
    print("R2 (counter) =", vm.reg[2], "expect 4")
    print("PC =", hex(vm.pc))

    print("=== EXP2 one-step trace ===")
    vm2 = Vole()
    vm2.load(["2005", "2103", "5201", "3210", "C000"])
    vm2.run(verbose=True)
    print("final R2 =", vm2.reg[2], "expect 8; mem[0x10] =", vm2.mem[0x10], "expect 8")

    print("=== EXP3 rotate and logic ===")
    vm4 = Vole()
    vm4.load(["2181", "A112", "C000"])
    vm4.pc = 0
    vm4.run()
    print("rotate right 2 of 0x81 ->", hex(vm4.reg[1]), "expect 0x60")

if __name__ == "__main__":
    main()
