# 规模纪律：八组小实验，目标 < 5 秒。
# 第 19 讲（数据操控编程与其他体系结构）正文引用的全部行为断言。
#   EXP1 Python 位运算与机器位串的对应（含 ~ 的负数）
#   EXP2 for 与 while 互换
#   EXP3 函数打包位运算逻辑 + 参数传递的可变/不可变
#   EXP4 输入输出（用 StringIO 模拟，不挂起交互）
#   EXP5 输入-处理-输出的完整小例子
#   EXP6 流水线的吞吐提升与灌入排空开销
#   EXP7 流水线冒险：数据冒险与分支预测失误
#   EXP8 多核并行：GIL 下线程加速 vs 多进程加速
import io
import multiprocessing as mp
import os
import threading
import time


def cpu_heavy(n):
    s = 0
    for i in range(n):
        s += (i * 7) % 13
    return s


print("=== EXP1: Python 位运算与机器位串 ===")
x, m = 0xCA, 0x0F
print(f"x={x:08b}, m={m:08b} -> AND={x & m:08b}, OR={x | m:08b}, XOR={x ^ m:08b}")
print(f"~x = {~x}（Python 用无限精度补码，~x = -x-1）；(~x) & 0xFF = {(~x) & 0xFF:08b}")
print(f"左移 x<<1 = {x << 1}（{x << 1:08b}）；右移 x>>1 = {x >> 1}（{x >> 1:08b}）")
print("check -> " + str(~x == -x - 1 and ((~x) & 0xFF) == (~x % 256)))


print("=== EXP2: for 与 while 互换 ===")


def sum_for(nums):
    t = 0
    for x in nums:
        t += x
    return t


def sum_while(nums):
    t, i = 0, 0
    while i < len(nums):
        t += nums[i]
        i += 1
    return t


nums = [3, -1, 4, 1, 5]
print(f"for 得 {sum_for(nums)}，while 得 {sum_while(nums)}")
print("check -> " + str(sum_for(nums) == sum_while(nums)))


print()
print("=== EXP3: 函数打包位运算 + 参数传递 ===")


def clear_low4(v):
    return v & 0xF0


print(f"clear_low4(0xCA) = {clear_low4(0xCA):02X}；clear_low4(0x35) = {clear_low4(0x35):02X}")


def f_int(v):
    v += 1


def f_list(lst):
    lst.append(1)


a = 5
f_int(a)
print(f"传不可变对象：原变量 a 不变 -> {a}")
lst = [1]
f_list(lst)
print(f"传可变对象：原列表跟着变 -> {lst}")
print("check -> " + str(clear_low4(0xCA) == 0xC0 and a == 5 and lst == [1, 1]))


print()
print("=== EXP4: 输入输出（StringIO 模拟，不挂起） ===")
fake_stdin = io.StringIO("85\n")
line = fake_stdin.readline().strip()
score = int(line)
buf = io.StringIO()
buf.write(f"你的成绩是 {score} 分，等级为" + ("及格" if score >= 60 else "不及格") + "\n")
print(f"模拟键盘读入 {line!r} -> 转成整数 {score} -> 输出 {buf.getvalue()!r}")
print("check -> " + str(score == 85 and "及格" in buf.getvalue()))


print()
print("=== EXP5: 输入-处理-输出的完整例子 ===")


def summarize(times):
    total = sum(times)
    avg = total / len(times)
    best = min(times)
    return avg, best


vals = [150.5, 152.0, 148.0]
avg, best = summarize(vals)
print(f"三次用时 {vals} -> 平均 {avg:.2f}s，最快 {best:.2f}s")
print("check -> " + str(round(avg, 2) == 150.17 and best == 148.0))


print()
print("=== EXP6: 流水线的吞吐提升与灌入开销 ===")


def pipe_time(n, stages, stage_t=1):
    return stages * stage_t + (n - 1) * stage_t        # 灌满 k-1 拍 + 每拍出一


for n in (1, 10, 100):
    seq = n * 4
    p = pipe_time(n, 4)
    print(f"{n} 条任务：非流水 {seq} 拍；4 级流水线 {p} 拍"
          f"（加速 {seq / p:.2f} 倍）")
print("check -> " + str(pipe_time(1, 4) == 4 and pipe_time(100, 4) == 103))


print()
print("=== EXP7: 数据冒险与分支预测 ===")
# 指令序列：I1 写 R1，I2 立即读 R1 -> 需停顿；I3 与 R1 无关可继续
seq = [("写", "R1"), ("读", "R1"), ("写", "R2")]
stall = 0
prev = None
for act, reg in seq:
    if act == "读" and prev is not None and prev[0] == "写" and prev[1] == reg:
        stall += 1
    prev = (act, reg)
print(f"序列 {seq} 的数据冒险停顿 = {stall} 次")
# 分支预测：预测 60% 正确，10 条中 4 次预测错，每次惩罚 3 拍
pen = 4 * 3
print(f"10 条里预测错 4 次，每次惩罚 3 拍 -> 额外浪费 {pen} 拍")
print("check -> " + str(stall == 1 and pen == 12))


def heavy_proc(n):
    s = 0
    for i in range(n):
        s += (i * 7) % 13
    return s


print()
if __name__ == "__main__":
    print("=== EXP8: 多核并行：GIL 下线程加速 vs 多进程加速 ===")
    print(f"os.cpu_count() = {os.cpu_count()}")
    N = 3_000_000
    t0 = time.perf_counter()
    cpu_heavy(N)
    cpu_heavy(N)
    t1 = time.perf_counter()
    ts = [threading.Thread(target=cpu_heavy, args=(N,)),
          threading.Thread(target=cpu_heavy, args=(N,))]
    t2 = time.perf_counter()
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    t3 = time.perf_counter()
    print(f"两份 CPU 密集任务：串行 {t1 - t0:.3f}s；两个线程 {t3 - t2:.3f}s（几乎不省）")
    with mp.Pool(2) as pool:
        t4 = time.perf_counter()
        pool.map(heavy_proc, [N, N])
        t5 = time.perf_counter()
    print(f"两个进程 {t5 - t4:.3f}s（能多核并行，但有进程开销）")
    print("check -> " + str((t3 - t2) > (t1 - t0) * 0.8))
