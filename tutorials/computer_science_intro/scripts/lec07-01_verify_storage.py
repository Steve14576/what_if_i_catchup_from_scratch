# 规模纪律：八组小实验，目标 < 2 秒。
# 第 07 讲（主存储器与海量存储器）正文引用的全部数值。实验编号与讲义正文一一对应：
#   EXP-A 内存模型：单元数、每单元位数 -> 地址位数与总容量
#   EXP-B 容量单位换算（二进制前缀与十进制前缀）
#   EXP-C 由容量求地址位数
#   EXP-D 磁盘一次读写的耗时分解与内存对比
#   EXP-E 磁盘容量计算
#   EXP-F CD 音频数据量与标称容量对比
#   EXP-G 闪存磨损均衡的简化演示
#   EXP-H DRAM 刷新间隔与占用比例
import random
import time

T0 = time.perf_counter()


def addr_bits(cells):
    """n 个存储单元需要几位地址。"""
    n = 0
    while (1 << n) < cells:
        n += 1
    return n


print("=== EXP-A: 内存模型（256 个单元，每单元 8 位） ===")
cells, bits_per_cell = 256, 8
n_addr = addr_bits(cells)
total_bits = cells * bits_per_cell
print(f"单元数={cells} -> 地址位数={n_addr}（地址 0..{cells - 1}，十六进制 00..{cells - 1:02X}）")
print(f"总位数={total_bits} 位；总字节={total_bits // 8} 字节")
print(f"地址 0x1A 的十进制值={0x1A}；0x1A+1={0x1A + 1}")
print(f"check -> {n_addr == 8 and total_bits == 2048 and total_bits // 8 == 256}")

print()
print("=== EXP-B: 容量单位换算 ===")
units = [("KiB", 2 ** 10), ("MiB", 2 ** 20), ("GiB", 2 ** 30), ("TiB", 2 ** 40)]
for name, value in units:
    print(f"1 {name} = {value} 字节")
for name, value in [("KB", 10 ** 3), ("MB", 10 ** 6), ("GB", 10 ** 9)]:
    print(f"1 {name}（十进制）= {value} 字节")
print(f"1 GiB / 1 GB = {2 ** 30 / 10 ** 9:.4f}（二进制 GiB 比十进制 GB 大约 7.4%）")
print(f"4 GiB = {4 * 2 ** 30} 字节；4 GB = {4 * 10 ** 9} 字节")

print()
print("=== EXP-C: 由容量求地址位数 ===")
for label, cap_bytes in [("1 MiB", 2 ** 20), ("16 MiB", 16 * 2 ** 20),
                         ("256 MiB", 256 * 2 ** 20), ("4 GiB", 4 * 2 ** 30)]:
    n = addr_bits(cap_bytes)
    print(f"{label} = {cap_bytes} 字节 -> 需要 {n} 位地址（2^{n} = {1 << n}）")

print()
print("=== EXP-D: 磁盘一次读写耗时分解 ===")
seek_ms = 8.0
rpm = 7200
rev_ms = 60_000 / rpm
rot_ms = rev_ms / 2
transfer_ms = 512 / (100 * 10 ** 6) * 1000
total_ms = seek_ms + rot_ms + transfer_ms
mem_ms = 100e-6
print(f"平均寻道 {seek_ms} ms；{rpm} rpm 一圈 {rev_ms:.3f} ms，平均旋转延迟 {rot_ms:.3f} ms；"
      f"传 512 字节（100 MB/s）{transfer_ms:.4f} ms")
print(f"合计约 {total_ms:.3f} ms；内存一次访问约 100 ns = {mem_ms:.4f} ms")
print(f"磁盘比内存慢约 {total_ms / mem_ms:,.0f} 倍")

print()
print("=== EXP-E: 磁盘容量计算 ===")
platters, tracks, sectors, sector_bytes = 2, 1000, 500, 512
cap = platters * tracks * sectors * sector_bytes
print(f"{platters} 个盘面 x {tracks} 磁道 x {sectors} 扇区 x {sector_bytes} 字节 = {cap} 字节 "
      f"= {cap / 10 ** 6:.1f} MB（十进制）= {cap / 2 ** 20:.1f} MiB")

print()
print("=== EXP-F: CD 音频数据量与标称容量 ===")
minutes, rate, sample_bytes, channels = 74, 44100, 2, 2
seconds = minutes * 60
samples = seconds * rate
bytes_total = samples * sample_bytes * channels
print(f"{minutes} 分钟 = {seconds} 秒；每秒 {rate} 采样 x {sample_bytes} 字节 x {channels} 声道")
print(f"原始数据 = {bytes_total} 字节 = {bytes_total / 10 ** 6:.1f} MB（十进制）；"
      f"数据 CD 标称约 700 MB")
print(f"原始数据 / 标称容量 = {bytes_total / (700 * 10 ** 6):.3f}")

print()
print("=== EXP-G: 闪存磨损均衡的简化演示 ===")
blocks, writes = 16, 1000
random.seed(42)
naive = [0] * blocks
for _ in range(writes):
    naive[random.randrange(blocks)] += 1
balanced = [0] * blocks
for i in range(writes):
    balanced[i % blocks] += 1
print(f"块数={blocks}，写入次数={writes}，平均每块 {writes / blocks:.1f} 次")
print(f"随机写入：最多 {max(naive)} 次、最少 {min(naive)} 次、极差 {max(naive) - min(naive)}")
print(f"轮转写入：最多 {max(balanced)} 次、最少 {min(balanced)} 次、极差 {max(balanced) - min(balanced)}")
print("结论：不做均衡时个别块会被反复擦写而提前损坏；轮转分配把次数摊平")

print()
print("=== EXP-H: DRAM 刷新间隔与占用比例 ===")
rows, period_ms, row_cost_ns = 8192, 64.0, 50.0
interval_us = period_ms * 1000 / rows
ratio = (row_cost_ns / 1000) / interval_us
print(f"{rows} 行、刷新周期 {period_ms} ms -> 平均每 {interval_us:.2f} 微秒刷新一行")
print(f"按每行耗时 {row_cost_ns} ns 计，刷新占用约 {ratio * 100:.2f}% 的时间")
print("check -> " + str(abs(interval_us - 7.81) < 0.01 and abs(ratio * 100 - 0.64) < 0.01))

print()
print(f"runtime={time.perf_counter() - T0:.3f}s")
