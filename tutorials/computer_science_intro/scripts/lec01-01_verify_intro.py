# 规模纪律：五组小实验，目标 < 2 秒。
# 验证第 01 讲正文引用的数字与行为：
#   EXP1 找最大值 [12, 7, 25, 3, 18] 的最大值、位置与比较次数
#   EXP2 顺序查找与二分查找在同一有序数组上的比较次数
#   EXP3 同一个 8 位位串按整数与按 ASCII 两种规则解释的结果
#   EXP4 同一问题两种算法：1000 个有序数里找最后一个的比较次数
#   EXP5 没有终止条件的步骤在限定步数内跑不完
import time

T0 = time.perf_counter()


def find_max(nums):
    """返回 (最大值, 0 起始下标, 比较次数)。"""
    best = nums[0]
    best_idx = 0
    compares = 0
    for i in range(1, len(nums)):
        compares += 1
        if nums[i] > best:
            best = nums[i]
            best_idx = i
    return best, best_idx, compares


def sequential_search(a, target):
    """从左到右逐个比较；返回 (0 起始下标或 -1, 比较次数)。"""
    compares = 0
    for i, v in enumerate(a):
        compares += 1
        if v == target:
            return i, compares
    return -1, compares


def binary_search(a, target):
    """要求 a 已升序；返回 (0 起始下标或 -1, 比较次数)。"""
    low, high = 0, len(a) - 1
    compares = 0
    while low <= high:
        mid = (low + high) // 2
        compares += 1
        if a[mid] == target:
            return mid, compares
        if a[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1, compares


print("=== EXP1: find_max on [12, 7, 25, 3, 18] ===")
nums = [12, 7, 25, 3, 18]
best, idx, c = find_max(nums)
print(f"measured: max={best}, index0={idx} (1-based position={idx + 1}), comparisons={c}")
print("expect:   max=25, position=3, comparisons=4")
print(f"match -> {best == 25 and idx + 1 == 3 and c == 4}")

print()
print("=== EXP2: sequential vs binary search on sorted [1,3,5,7,9,11,13,15] ===")
sorted_nums = [1, 3, 5, 7, 9, 11, 13, 15]
for target in (11, 13, 4):
    s_idx, s_c = sequential_search(sorted_nums, target)
    b_idx, b_c = binary_search(sorted_nums, target)
    print(f"target={target}: sequential index0={s_idx} comparisons={s_c}; "
          f"binary index0={b_idx} comparisons={b_c}")
print("expect: target=11 -> seq 6 / bin 2; target=13 -> seq 7 / bin 3; target=4 -> seq 8 / bin 3")
ok2 = (sequential_search(sorted_nums, 11)[1] == 6 and binary_search(sorted_nums, 11)[1] == 2
       and sequential_search(sorted_nums, 13)[1] == 7 and binary_search(sorted_nums, 13)[1] == 3
       and sequential_search(sorted_nums, 4)[1] == 8 and binary_search(sorted_nums, 4)[1] == 3)
print(f"match -> {ok2}")

print()
print("=== EXP3: one bit pattern, two interpretation rules ===")
for bits in ("01000001", "01000010"):
    value = int(bits, 2)
    ch = chr(value)
    print(f"bits={bits}: as unsigned integer -> {value}; as ASCII code -> {ch!r}")
print("expect: 01000001 -> 65 and 'A'; 01000010 -> 66 and 'B'")
ok3 = int("01000001", 2) == 65 and chr(65) == "A" and int("01000010", 2) == 66 and chr(66) == "B"
print(f"match -> {ok3}")

print()
print("=== EXP4: 同一问题两种算法（1000 个有序数里找最后一个） ===")
data = list(range(1, 1001))
target = 1000
seq = 0
for v in data:
    seq += 1
    if v == target:
        break
low, high, bis = 0, len(data) - 1, 0
while low <= high:
    mid = (low + high) // 2
    bis += 1
    if data[mid] == target:
        break
    if data[mid] < target:
        low = mid + 1
    else:
        high = mid - 1
print(f"顺序查找比较 {seq} 次；二分查找比较 {bis} 次；expect 1000 与 10; "
      f"match -> {seq == 1000 and bis == 10}")

print()
print("=== EXP5: 没有终止条件的步骤跑不完 ===")
steps = 0
n = 1
while n > 0:            # 条件永远为真
    n = n + 1
    steps += 1
    if steps >= 1_000_000:
        break
print(f"限定 {steps} 步后仍未结束（n={n}），说明步骤必须能终止")

print()
print(f"runtime={time.perf_counter() - T0:.3f}s")
