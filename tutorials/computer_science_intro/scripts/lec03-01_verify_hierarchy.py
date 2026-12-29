# 规模纪律：六组小实验，目标 < 2 秒。
# 第 03 讲（存储层次与外设）的数值断言。实验编号与讲义正文一一对应：
#   EXP1 各级存储的访问延迟量级与倍数关系
#   EXP2 缓存命中率与平均访问时间
#   EXP3 容量换算（十进制 TB 与二进制 GiB）
#   EXP4 分辨率、刷新率与每秒像素数
#   EXP5 动态功耗与频率、电压的关系
#   EXP6 机械硬盘寻道时间 + 旋转延迟
# 说明：延迟与功耗取的是常见量级（typical order of magnitude），不是某款产品的实测值。
import time

T0 = time.perf_counter()

print("=== EXP1: 各级存储的访问延迟量级 ===")
# 单位统一成纳秒；典型量级取值
levels = [
    ("寄存器", 0.5),
    ("L1 缓存", 1.0),
    ("L2 缓存", 4.0),
    ("L3 缓存", 20.0),
    ("主存", 100.0),
    ("NVMe SSD", 60_000.0),
    ("SATA SSD", 150_000.0),
    ("机械硬盘", 8_000_000.0),
]
base = dict(levels)["主存"]
for name, ns in levels:
    print(f"{name:>8}: {ns:>12,.1f} ns；相对主存 {ns / base:>12,.3f} 倍")
print("check -> " + str(levels[0][1] < levels[1][1] < levels[2][1] < levels[3][1]
                          < levels[4][1] < levels[5][1] < levels[7][1]))

print()
print("=== EXP2: 缓存命中率与平均访问时间 ===")
t_cache, t_mem = 1.0, 100.0
for hit in (0.0, 0.5, 0.9, 0.95, 0.99, 1.0):
    avg = hit * t_cache + (1 - hit) * t_mem
    print(f"命中率 {hit:>5.0%}: 平均访问时间 {avg:>7.2f} ns；"
          f"只访问主存要 {t_mem:.0f} ns；加速 {t_mem / avg:>6.2f} 倍")
print("check -> " + str(abs((0.9 * t_cache + 0.1 * t_mem) - 10.9) < 1e-9))

print()
print("=== EXP3: 容量换算（十进制 TB 与二进制 GiB）===")
for tb in (1, 2, 4):
    gib = tb * 1000 ** 4 / 1024 ** 3
    print(f"{tb} TB（十进制）= {gib:.1f} GiB（二进制）")
print("check -> " + str(abs(1 * 1000 ** 4 / 1024 ** 3 - 931.3) < 0.5))

print()
print("=== EXP4: 分辨率、刷新率与每秒像素数 ===")
for w, h, hz in [(1920, 1080, 60), (2560, 1440, 60), (3840, 2160, 60), (1920, 1080, 144)]:
    px = w * h
    print(f"{w}x{h}：像素数 {px:,}；刷新率 {hz} Hz -> 每秒 {px * hz / 1e9:.2f} G 个像素刷新")
print("check -> " + str(1920 * 1080 == 2_073_600))

print()
print("=== EXP5: 动态功耗与频率、电压的关系（相对值）===")
base_f, base_v = 1.0, 1.0
for f, v in [(1.0, 1.0), (1.0, 1.2), (1.5, 1.2), (2.0, 1.3)]:
    p = f * v * v
    print(f"频率 {f:.1f}x、电压 {v:.1f}x -> 动态功耗 {p:.3f}x（相对基准）")
print("check -> " + str(abs(2.0 * 1.3 * 1.3 - 3.38) < 1e-9))

print()
print("=== EXP6: 机械硬盘寻道时间 + 旋转延迟 ===")
rpm = 7200
# rpm 是每分钟转数：转一圈要 60000/rpm 毫秒，平均要等半圈
rot_ms = 60000 / rpm / 2
for seek_ms in (2, 8, 12):
    total = seek_ms + rot_ms
    print(f"7200 rpm：转一圈 {60000 / rpm:.2f} ms，平均旋转延迟 {rot_ms:.2f} ms；"
          f"寻道 {seek_ms} ms -> 合计 {total:.2f} ms")
print("check -> " + str(abs(60000 / 7200 / 2 - 4.1667) < 0.01))

print()
print(f"runtime={time.perf_counter() - T0:.3f}s")
