# 规模纪律：六组小实验，目标 < 2 秒。
# 第 02 讲（一台计算机长什么样）的全部数值断言。实验编号与讲义正文一一对应：
#   EXP1 字长与字节数、地址空间上限
#   EXP2 主频与时钟周期
#   EXP3 时钟周期数与"一次运算要几个周期"的量级
#   EXP4 中断开销占 CPU 时间的比例
#   EXP5 存储容量十进制与二进制前缀换算
#   EXP6 开机引导的步骤顺序（清单核对，非数值）
import time

T0 = time.perf_counter()

print("=== EXP1: 字长与字节数、地址空间上限 ===")
for bits in (8, 16, 32, 64):
    addrs = 2 ** bits
    print(f"字长 {bits} 位 = {bits // 8} 字节；地址空间 2^{bits} = {addrs} 个位置"
          f" = {addrs / 1024 ** 3:.2f} GiB")

print()
print("=== EXP2: 主频与时钟周期 ===")
for hz in (1_000_000, 100_000_000, 1_000_000_000, 3_000_000_000):
    period = 1 / hz
    print(f"主频 {hz / 1e6:.0f} MHz -> 周期 {period * 1e9:.3f} ns；"
          f"每秒 {hz / 1e9:.3f} G 个周期")

print()
print("=== EXP3: 一秒里的周期数与一条指令的耗时量级 ===")
for hz, cycles in [(3_000_000_000, 1), (3_000_000_000, 4), (3_000_000_000, 20)]:
    t = cycles / hz
    print(f"主频 3 GHz、{cycles} 个周期的一条指令 -> {t * 1e9:.3f} ns")

print()
print("=== EXP4: 中断开销占 CPU 时间的比例 ===")
for rate, cost_us in [(1000, 2), (10_000, 2), (1000, 10)]:
    busy = rate * cost_us * 1e-6
    print(f"每秒 {rate} 次中断、每次 {cost_us} 微秒 -> 占用 {busy * 100:.2f}% 的 CPU 时间；"
          f"剩余 {(1 - busy) * 100:.2f}%")

print()
print("=== EXP5: 存储容量十进制与二进制前缀换算 ===")
for tb in (1, 2):
    gib = tb * 1000 ** 4 / 1024 ** 3
    print(f"{tb} TB（十进制）= {gib:.1f} GiB（二进制）")

print()
print("=== EXP6: 开机引导的步骤顺序 ===")
steps = ["上电", "固件自检（BIOS/UEFI 的 POST）", "固件读取引导设备",
         "引导加载器接管", "操作系统内核启动", "系统服务与登录界面"]
for i, s in enumerate(steps, 1):
    print(f"{i}. {s}")
print("check -> " + str(steps[0] == "上电" and steps[-1] == "系统服务与登录界面"))

print()
print(f"runtime={time.perf_counter() - T0:.3f}s")
