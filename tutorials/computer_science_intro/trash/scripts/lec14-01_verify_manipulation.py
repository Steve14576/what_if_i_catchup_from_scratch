# lec12-01_verify_manipulation.py
# 规模纪律：目标 < 1 秒。验证第 12 讲：Python 位运算与掩码、控制结构、函数、IO 与马拉松配速。
def pace_calculator(distance_km, time_min):
    """给定距离(km)与用时(分钟)，返回配速(分'秒"/km)与预计全马时间(分钟)。"""
    pace = time_min / distance_km
    minutes = int(pace)
    seconds = round((pace - minutes) * 60)
    if seconds == 60:
        minutes += 1
        seconds = 0
    marathon = pace * 42.195
    return minutes, seconds, marathon

def main():
    print("=== EXP1 bitwise operations ===")
    a = 0b10101100
    b = 0b00001111
    print(f"a={a:08b} b={b:08b}")
    print(f"a & b = {a & b:08b}; a | b = {a | b:08b}; a ^ b = {a ^ b:08b}")
    print(f"a << 1 = {a << 1 & 0xFF:08b}; a >> 1 = {a >> 1:08b}")
    mask = 0x20
    print(f"set bit5: {a | mask:08b}; clear bit5: {a & ~mask:08b}; toggle bit5: {a ^ mask:08b}")

    print("=== EXP2 control structures ===")
    total = 0
    for i in range(1, 5):
        if i % 2 == 0:
            total += i
        else:
            total += 10 * i
    print("if/else + for total =", total, "expect 10+2+30+4=46")
    n = 0
    total2 = 0
    while n < 5:
        n += 1
        if n == 3:
            continue
        total2 += n
    print("while + continue total2 =", total2, "expect 1+2+4+5=12")

    print("=== EXP3 functions and scope ===")
    def add(a, b=1):
        return a + b
    print("add(5) =", add(5), "add(5,3) =", add(5, 3))
    x = 10
    def shadow():
        x = 99
        return x
    print("shadow() =", shadow(), "outer x =", x)

    print("=== EXP4 marathon pace assistant ===")
    mins, secs, full = pace_calculator(10.0, 55.0)
    print(f"10 km in 55 min -> pace {mins}'{secs:02d}\"/km; marathon estimate {full:.1f} min = {full/60:.2f} h")
    print("expect pace 5'30\"/km, marathon 232.1 min")

    print("=== EXP5 pipeline throughput model ===")
    stages = 5
    instruction_time = 2  # 每个阶段 2 ns 的示意
    n = 1000
    seq = n * stages * instruction_time
    piped = (stages + n - 1) * instruction_time
    print(f"sequential {seq} ns vs pipelined {piped} ns; speedup {seq / piped:.3f} (ideal)")

if __name__ == "__main__":
    main()
