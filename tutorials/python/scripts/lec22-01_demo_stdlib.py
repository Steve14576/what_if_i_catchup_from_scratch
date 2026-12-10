"""第 22 讲验证脚本：random 种子 / datetime / Counter / re / math / itertools。

规模纪律：纯内存操作，< 1 秒。
运行：uv run python tutorials/python/scripts/lec22-01_demo_stdlib.py

讲义里引用的每一条输出都来自本脚本。
"""

import datetime as dt
import itertools
import math
import random
import re
import secrets
from collections import Counter

WIDTH = 70


def section(title: str) -> None:
    print("=" * WIDTH)
    print(title)
    print("=" * WIDTH)


def main() -> None:
    section("1. random：种子决定序列")
    random.seed(42)
    first = [round(random.random(), 4) for _ in range(3)]
    random.seed(42)
    again = [round(random.random(), 4) for _ in range(3)]
    print(f"  seed(42) 第一次三个数 = {first}")
    print(f"  seed(42) 第二次三个数 = {again}")
    print(f"  两次相同              = {first == again}")
    random.seed(7)
    third = [round(random.random(), 4) for _ in range(3)]
    print(f"  seed(7)  三个数       = {third}  ← 种子不同，序列不同")

    random.seed(42)
    pool = ["a", "b", "c"]
    print(f"  choice(pool)          = {random.choice(pool)!r}")
    print(f"  sample(pool, 2)       = {random.sample(pool, 2)}")
    xs = [1, 2, 3, 4, 5]
    random.shuffle(xs)
    print(f"  shuffle 后            = {xs}（可复现：同样种子得到同样洗牌）")
    print(f"  secrets.token_hex(8)  = {secrets.token_hex(8)}  ← 生成凭据用它，不用 random")
    print("  预期: 同种子同序列；random 不是加密安全的，凭据用 secrets。")

    section("2. datetime：日期差、加减与格式化")
    d1 = dt.date(2026, 1, 1)
    d2 = dt.date(2026, 11, 20)
    print(f"  两个 date 相减        = {d2 - d1}")
    print(f"  d1 + 30 天            = {d1 + dt.timedelta(days=30)}")
    now = dt.datetime.now()
    print(f"  now().strftime        = {now.strftime('%Y-%m-%d %H:%M:%S')}")
    back = dt.datetime.fromisoformat("2026-11-20T10:00:00")
    print(f"  fromisoformat 解析    = {back}（type={type(back).__name__}）")
    utc = dt.datetime.now(dt.timezone.utc)
    print(f"  本地 now 的时区信息   = {now.tzinfo}（naive）")
    print(f"  utcnow 的 isoformat   = {utc.isoformat()}")
    print("  预期: 相减得 timedelta 可直接加减；naive 不带时区，跨时区要用 aware。")

    section("3. Counter：计数的官方写法")
    text = "abracadabra"
    counter = Counter(text)
    print(f"  Counter(text)         = {dict(counter)}")
    print(f"  most_common(3)        = {counter.most_common(3)}")
    manual: dict[str, int] = {}
    for ch in text:
        manual[ch] = manual.get(ch, 0) + 1
    print(f"  手写词频（第 13 讲）  = {manual}")
    print(f"  与手写一致            = {manual == dict(counter)}")
    counter.update("banana")
    print(f"  update 后 most_common = {counter.most_common(3)}")
    print("  预期: Counter 与第 13 讲手写词频结果一致；它还自带 most_common 排行。")

    section("4. re：从一行日志抓字段")
    line = "2026-11-20 10:00:00 INFO 登录成功 user=admin"
    pattern = r"(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2}) (\w+) (.+)"
    m = re.match(pattern, line)
    print(f"  match 后 groups       = {m.groups() if m else None}")
    print(f"  零散写法 split 对照   = {line.split(' ', 3)[:3]}")
    logs = [
        "2026-11-20 10:00:01 INFO a",
        "2026-11-20 10:00:02 ERROR b",
        "2026-11-21 09:00:00 ERROR c",
    ]
    errors = re.findall(r"(\S+) \S+ ERROR", "\n".join(logs))
    print(f"  findall 抓 ERROR 日期 = {errors}")
    print(f"  greedy  <(.*)>  on '<a><b>'  = {re.findall(r'<(.*)>', '<a><b>')}")
    print(f"  lazy    <(.*?)> on '<a><b>'  = {re.findall(r'<(.*?)>', '<a><b>')}")
    print("  预期: 分组返回元组；贪婪吃到底、非贪婪到最近的结束符。")

    section("5. match / search / fullmatch 的分工")
    samples = ["user=admin", "prefix user=admin", "user=admin suffix"]
    for s in samples:
        print(f"  {s!r:<24} match={bool(re.match(r'user=', s))} "
              f"search={bool(re.search(r'user=', s))} "
              f"fullmatch={bool(re.fullmatch(r'user=admin', s))}")
    print("  预期: match 只看开头，search 全文找，fullmatch 要求整串匹配。")

    section("6. math 与 itertools：按需取用")
    print(f"  math.floor(-2.5)      = {math.floor(-2.5)}")
    print(f"  math.ceil(-2.5)       = {math.ceil(-2.5)}")
    print(f"  int(-2.5)             = {int(-2.5)}  ← 朝零截断，与 floor 不同")
    print(f"  math.sqrt(2)          = {math.sqrt(2):.6f}")
    print(f"  product('AB', repeat=2) = {list(itertools.product('AB', repeat=2))}")
    print(f"  accumulate([1,2,3,4]) = {list(itertools.accumulate([1, 2, 3, 4]))}")
    print("  预期: floor/ceil 朝无穷方向，int() 朝零；product 是嵌套循环的官方替代。")


if __name__ == "__main__":
    main()
