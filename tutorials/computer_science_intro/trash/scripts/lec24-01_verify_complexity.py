# lec22-01_verify_complexity.py
# 规模纪律：目标 < 5 秒。验证第 22 讲：顺序/二分查找比较次数增长、插入排序 O(n^2) 时间增长。
import time
import random

def seq_search_count(arr, target):
    c = 0
    for i, v in enumerate(arr):
        c += 1
        if v == target:
            return i, c
    return -1, c

def bin_search_count(arr, target):
    low, high = 0, len(arr) - 1
    c = 0
    while low <= high:
        mid = (low + high) // 2
        c += 1
        if arr[mid] == target:
            return mid, c
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1, c

def insertion_sort(arr):
    a = arr[:]
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a

def main():
    print("=== EXP1 search comparisons: sequential vs binary ===")
    for n in (1000, 10000, 100000):
        arr = list(range(n))
        target = n - 1  # worst-ish for sequential
        _, cs = seq_search_count(arr, target)
        _, cb = bin_search_count(arr, target)
        print(f"n={n}: sequential={cs}, binary={cb}, log2(n)~{n.bit_length()-1}")

    print("=== EXP2 insertion sort growth at 3 sizes (random, seed=42) ===")
    random.seed(42)
    for n in (500, 1000, 2000):
        data = [random.randint(0, 1000000) for _ in range(n)]
        t0 = time.perf_counter()
        out = insertion_sort(data)
        elapsed = time.perf_counter() - t0
        print(f"n={n}: insertion_sort {elapsed:.4f}s, sorted_ok={out == sorted(data)}")

    print("=== EXP3 built-in sort vs insertion on n=2000 (same seed) ===")
    random.seed(42)
    data = [random.randint(0, 1000000) for _ in range(2000)]
    t0 = time.perf_counter(); sorted(data); t1 = time.perf_counter()
    print(f"data n=2000: timsort {t1 - t0:.6f}s (compare to insertion above)")

if __name__ == "__main__":
    main()
