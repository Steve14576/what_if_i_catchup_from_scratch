"""第 23 讲验证脚本：防御性类型转换 / 空值 / 分组统计 / 排序 / numpy 对比。

规模纪律：临时 CSV 约 8 行 + 100 万个浮点数各算两遍，目标 < 5 秒。
运行（需临时 numpy）：
    uv run --with numpy python tutorials/python/scripts/lec23-01_demo_data.py
讲义里引用的每一条输出都来自本脚本。
"""

import csv
import random
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

WIDTH = 70

CSV_TEXT = """name,course,score
张三,数学,90
李四,数学,N/A
王五,英语,
(空行见下)
赵六,数学,85
周七,物理
钱八,英语,88
"""


def section(title: str) -> None:
    print("=" * WIDTH)
    print(title)
    print("=" * WIDTH)


def to_number(text: str | None) -> float | None:
    """防御性转换：任何非法输入都返回 None，不抛异常。"""
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        return None


def main() -> None:
    with tempfile.TemporaryDirectory() as raw:
        root = Path(raw)
        csv_path = root / "grades.csv"
        csv_path.write_text(CSV_TEXT.replace("(空行见下)\n", "\n"), encoding="utf-8")

        section("1. 原始数据长什么样（先看再洗）")
        for i, line in enumerate(csv_path.read_text(encoding="utf-8").splitlines()):
            print(f"  行{i}: {line!r}")
        print("  预期: 有表头、有 N/A、有空值、有一个空行、有一行只有两列（缺成绩）。")

        section("2. 防御性读取：每类脏值都记下来，不让任何一行炸掉")
        rows: list[dict] = []
        problems: list[str] = []
        with open(csv_path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                name = (row.get("name") or "").strip()
                if not name:
                    problems.append("空行/缺姓名 -> 跳过")
                    continue
                score = to_number(row.get("score"))
                if score is None:
                    problems.append(f"{name} 的成绩不可解析({row.get('score')!r}) -> 记为缺失")
                rows.append({"name": name, "course": row.get("course"), "score": score})
        print(f"  读到有效行 = {len(rows)}")
        for p in problems:
            print(f"  {p}")
        zhou = next((r for r in rows if r["name"] == "周七"), None)
        print(f"  缺列行（周七）读成什么样: {zhou}")
        print("  预期: 6 个有效行里 3 个缺失成绩（N/A / 空串 / 缺列给 None），全部记录而非崩溃。")

        section("3. 分组统计：按课程算平均分")
        groups: dict[str, list[float]] = defaultdict(list)
        for r in rows:
            if r["score"] is not None:
                groups[r["course"]].append(r["score"])
        for course, scores in sorted(groups.items()):
            print(f"  {course}: n={len(scores)} 平均={sum(scores) / len(scores):.2f} "
                  f"最高={max(scores):.0f}")
        print("  预期: 缺失值不参与统计（数学只剩 90 与 85，平均 87.5、n=2；物理全缺失故不出现）。")

        section("4. 排序输出：全课程前两名")
        valid = [r for r in rows if r["score"] is not None]
        top = sorted(valid, key=lambda r: (-r["score"], r["name"]))[:2]
        for r in top:
            print(f"  {r['name']} {r['course']} {r['score']}")
        print("  预期: 多级 key（分数降序、同分按名字升序），第 16 讲的写法直接复用。")

    section("5. 对象开销与数组化：先量出可量的部分")
    import array

    random.seed(42)
    n = 1_000_000
    xs = [random.random() for _ in range(n)]
    try:
        import numpy as np
    except ImportError:
        np = None
        print("  numpy 不可用（未安装且网络不可达）：本节先量标准库能量的部分，")
        print("        numpy 的加速幅度只给量级估计并标注未实测。")

    print(f"  sys.getsizeof(list)   = {sys.getsizeof(xs) / 1e6:.2f} MB（仅指针数组，不含浮点对象）")
    arr = array.array("d", xs)
    print(f"  array('d') 实占       = {arr.buffer_info()[1] * arr.itemsize / 1e6:.2f} MB（连续双精度）")

    t0 = time.perf_counter()
    total = sum(xs)
    t1 = time.perf_counter()
    print(f"  sum(list)             = {total:.6f}，耗时 {1000 * (t1 - t0):.2f} ms")

    t0 = time.perf_counter()
    arr_total = sum(arr)
    t1 = time.perf_counter()
    print(f"  sum(array('d'))       = {arr_total:.6f}，耗时 {1000 * (t1 - t0):.2f} ms")
    print(f"  两者结果一致           = {math_close(total, arr_total)}")
    print("  预期: list 存的是'指向浮点对象的指针'，遍历要逐个解引用；")
    print("        array 是连续机器数，无对象头，但仍走 Python 循环所以只快不换挡。")

    if np is not None:
        t0 = time.perf_counter()
        np_arr = np.array(xs)
        t1 = time.perf_counter()
        print(f"  转 np.array 耗时       = {1000 * (t1 - t0):.2f} ms（一次性成本，如实报）")
        t0 = time.perf_counter()
        np_total = float(np_arr.sum())
        t1 = time.perf_counter()
        print(f"  np.sum()              = {np_total:.6f}，耗时 {1000 * (t1 - t0):.4f} ms")
        print(f"  arr.nbytes            = {np_arr.nbytes / 1e6:.2f} MB")
    else:
        print("  [未实测标注] np.sum 的加速幅度是量级估计（常见为一到两个数量级），")
        print("        本机未安装 numpy 且网络不可达，此数字不算实测证据。")


def math_close(a: float, b: float) -> bool:
    import math
    return math.isclose(a, b, rel_tol=1e-12)


if __name__ == "__main__":
    main()
