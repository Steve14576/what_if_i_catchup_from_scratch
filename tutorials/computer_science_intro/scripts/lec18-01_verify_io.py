# 规模纪律：八组小实验，目标 < 2 秒。纯模拟与计算。
# 第 18 讲（与其他设备通信）正文引用的全部行为断言。
#   EXP1 轮询：设备没就绪时 CPU 在忙等
#   EXP2 DMA：让控制器搬，CPU 只下命令
#   EXP3 中断：设备主动找 CPU，省掉反复问
#   EXP4 波特率与比特率
#   EXP5 带宽单位换算（Mbps 与 MB/s）
#   EXP6 延迟 + 带宽一起算传输时间
#   EXP7 并行与串行：为什么现在多用串行
#   EXP8 USB 针脚分工：为什么有的线能充电不能传数据

import math

print("=== EXP1: 轮询——设备没就绪时 CPU 在忙等 ===")
cpu_cycles_used = 0
device_ready_at = 1000        # 设备到第 1000 个周期才就绪
cycle = 0
polls = 0
while True:
    polls += 1
    cpu_cycles_used += 10     # 每次问一次花 10 个周期
    cycle += 10
    if cycle >= device_ready_at:
        break
print(f"设备第 {device_ready_at} 个周期就绪，期间 CPU 反复问了 {polls} 次，"
      f"花掉 {cpu_cycles_used} 个周期——全在空转")
print("check -> " + str(polls == 100 and cpu_cycles_used == 1000))

print()
print("=== EXP2: DMA——让控制器搬，CPU 只下命令 ===")
bytes_to_move = 4096
poll_cpu = bytes_to_move // 4 * 5      # 假设每 4 字节 CPU 要搬一次、花 5 周期
dma_setup = 200                         # 下 DMA 命令一次性花 200 周期
print(f"搬运 {bytes_to_move} 字节：纯 CPU 搬约 {poll_cpu} 周期；DMA 只要 {dma_setup} 周期下命令")
print("说明：DMA 期间 CPU 还能干别的活；内存访问冲突由总线仲裁协调")
print("check -> " + str(dma_setup < poll_cpu))

print()
print("=== EXP3: 中断 vs 轮询的 CPU 开销 ===")
interval = 5000
wait_cycles = 20
cpu_poll = interval // 10 * 10
int_cost = wait_cycles
print(f"设备 {interval} 周期才来一回：轮询耗 {cpu_poll} 周期，中断只在到的时候处理约 {int_cost} 周期")
print("check -> " + str(int_cost < cpu_poll))

print()
print("=== EXP4: 波特率与比特率 ===")
for bits_per_symbol in (1, 2, 4):
    baud = 100_000
    bps = baud * bits_per_symbol
    print(f"符号率（波特率）{baud} 波特，每符号 {bits_per_symbol} 位 -> 比特率 {bps} bps")
print("说明：一个符号可以携带多位（如 4 种电平 = 2 位），所以比特率 ≥ 波特率")
print("check -> " + str(100_000 * 2 == 200_000))

print()
print("=== EXP5: 带宽单位换算 ===")
mbps = 100
print(f"{mbps} Mbps = {mbps} * 10^6 / 8 = {mbps * 1_000_000 / 8 / 1_000_000:.1f} MB/s（十进制 MB）")
print(f"若按 MiB（2^20）算：{mbps * 1_000_000 / 8 / (2**20):.2f} MiB/s")
print("check -> " + str(abs(mbps * 1e6 / 8 - 12.5e6) < 1))

print()
print("=== EXP6: 延迟 + 带宽一起算传输时间 ===")
size_bits = 1_000_000
bw_bps = 10_000_000        # 10 Mbps
lat = 0.02                 # 20 ms 传播/处理延迟
t_trans = size_bits / bw_bps
t_total = lat + t_trans
print(f"传 {size_bits} 位，带宽 {bw_bps / 1e6:.0f} Mbps，延迟 {lat * 1000:.0f} ms")
print(f"传输时间 = {t_trans * 1000:.0f} ms；加上延迟共 {t_total * 1000:.0f} ms")
print("小数据包（1 KB）同样条件：")
s_small = 8_000 / bw_bps + lat
print(f"总时间 = {s_small * 1000:.1f} ms——这时延迟占大头")
print("check -> " + str(abs(t_total - 0.12) < 1e-9 and s_small * 1000 < 21))

print()
print("=== EXP7: 并行与串行 ===")
lanes = 8
serial_bit_time = 1.0           # 串行每位 1 个时间单位
parallel_clock_skew = 0.6       # 并行多根线信号到达不齐，摆幅被吃掉
print(f"并行 {lanes} 根线名义上快 {lanes} 倍，但线间时钟偏移使有效周期拉长")
t_parallel = serial_bit_time + parallel_clock_skew
print(f"并行每组数据要等 {t_parallel:.1f} 个单位才能发下一组")
print("check -> " + str(t_parallel > serial_bit_time))

print()
print("=== EXP8: USB 针脚分工 ===")
pins = {"VBUS": "供电（充电）", "GND": "地线", "D+": "数据+", "D-": "数据-"}
only_charge = ["VBUS", "GND"]
print(f"完整针脚：{pins}")
print(f"只接 {only_charge} 的线：能充电，不能传数据（缺数据通道）")
print("check -> " + str(set(only_charge).isdisjoint({"D+", "D-"})))
