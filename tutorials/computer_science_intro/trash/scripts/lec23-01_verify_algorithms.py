# lec21-01_verify_algorithms.py
# 规模纪律：目标 < 1 秒。验证第 21 讲：顺序查找、插入排序、二分查找、递归与迭代。
def sequential_search(arr, target):
    comparisons = 0
    for i, v in enumerate(arr):
        comparisons += 1
        if v == target:
            return i, comparisons
    return -1, comparisons

def insertion_sort(arr, verbose=False):
    a = arr[:]
    comparisons = 0
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if a[j] > key:
                a[j + 1] = a[j]
                j -= 1
            else:
                break
        a[j + 1] = key
        if verbose:
            print(f"pass i={i}, key={key} -> {a}")
    return a, comparisons

def binary_search(arr, target):
    low, high = 0, len(arr) - 1
    comparisons = 0
    while low <= high:
        mid = (low + high) // 2
        comparisons += 1
        print(f"  low={low} high={high} mid={mid} value={arr[mid]}")
        if arr[mid] == target:
            return mid, comparisons
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1, comparisons

def fact_rec(n):
    if n == 0:
        return 1
    return n * fact_rec(n - 1)

def sum_iter(n):
    total = 0
    for i in range(1, n + 1):
        total += i
    return total

def sum_rec(n):
    if n == 0:
        return 0
    return n + sum_rec(n - 1)

def main():
    print("=== EXP1 sequential search ===")
    arr = [12, 7, 25, 3, 18]
    idx, c = sequential_search(arr, 25)
    print("target 25 -> index", idx, "comparisons", c, "expect index 2, 3 comparisons")
    idx, c = sequential_search(arr, 99)
    print("target 99 -> index", idx, "comparisons", c, "expect -1, 5 comparisons")

    print("=== EXP2 insertion sort trace ===")
    sorted_a, comps = insertion_sort([5, 2, 9, 1, 3], verbose=True)
    print("sorted =", sorted_a, "comparisons =", comps)

    print("=== EXP3 binary search trace ===")
    sorted_list = [1, 3, 5, 7, 9, 11, 13, 15]
    idx, c = binary_search(sorted_list, 11)
    print("target 11 -> index", idx, "comparisons", c, "expect index 5, 3 comparisons")

    print("=== EXP4 recursion vs iteration ===")
    print("fact_rec(5) =", fact_rec(5), "expect 120")
    print("sum_iter(5) =", sum_iter(5), "sum_rec(5) =", sum_rec(5), "expect 15")

if __name__ == "__main__":
    main()
