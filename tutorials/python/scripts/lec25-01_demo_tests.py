"""第 25 讲验证脚本：unittest 三类用例 / 运行与退出码 / 改坏实现看报警 / 修复回归。

规模纪律：3 次子进程 unittest 运行，< 3 秒。
运行：uv run python tutorials/python/scripts/lec25-01_demo_tests.py

讲义里引用的每一条输出都来自本脚本。
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

WIDTH = 70

CLEAN_V1 = '''"""被测代码：第 23 讲的防御性转换与读取。"""
import csv


def to_number(text):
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


def load_rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if (r.get("name") or "").strip()]
'''

CLEAN_V2 = CLEAN_V1.replace(
    "    try:\n        return int(text)\n    except ValueError:\n        pass\n",
    "",
)

TEST_FILE = '''"""测试：正常 / 边界 / 异常三类。"""
import tempfile
import unittest
from pathlib import Path

from clean import to_number, load_rows


class ToNumberTests(unittest.TestCase):
    # --- 正常 ---
    def test_int(self):
        self.assertEqual(to_number("90"), 90)

    def test_float(self):
        self.assertEqual(to_number("90.5"), 90.5)

    def test_int_keeps_int_type(self):
        self.assertIsInstance(to_number("90"), int)

    # --- 边界 ---
    def test_whitespace(self):
        self.assertEqual(to_number(" 90 "), 90)

    def test_empty_string(self):
        self.assertIsNone(to_number(""))

    def test_none(self):
        self.assertIsNone(to_number(None))

    # --- 异常（脏值） ---
    def test_na_marker(self):
        self.assertIsNone(to_number("N/A"))

    def test_plain_text(self):
        self.assertIsNone(to_number("abc"))

    def test_glued_digits(self):
        self.assertIsNone(to_number("9 0"))


class LoadRowsTests(unittest.TestCase):
    def test_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_rows("no_such_file.csv")

    def test_skips_blank_name(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "g.csv"
            p.write_text("name,score\\n张三,90\\n,88\\n", encoding="utf-8")
            rows = load_rows(p)
            self.assertEqual([r["name"] for r in rows], ["张三"])


if __name__ == "__main__":
    unittest.main()
'''


def section(title: str) -> None:
    print("=" * WIDTH)
    print(title)
    print("=" * WIDTH)


def run_tests(root: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    return subprocess.run(
        [sys.executable, "-m", "unittest", "test_clean", "-v"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=env, cwd=str(root), timeout=60,
    )


def tail(text: str, n: int) -> str:
    lines = [ln for ln in text.rstrip().splitlines() if ln.strip()]
    return "\n".join(lines[-n:])


def main() -> None:
    with tempfile.TemporaryDirectory() as raw:
        root = Path(raw)
        (root / "clean.py").write_text(CLEAN_V1, encoding="utf-8")
        (root / "test_clean.py").write_text(TEST_FILE, encoding="utf-8")

        section("1. 第一遍：实现正确，10 个用例全过")
        r = run_tests(root)
        print(f"  退出码 = {r.returncode}")
        print(tail(r.stderr, 4))
        print("  预期: 11 个用例、OK、退出码 0。退出码就是给自动化用的'结论'。")

        section("2. 改坏实现：只删掉 int 分支（都走 float）")
        (root / "clean.py").write_text(CLEAN_V2, encoding="utf-8")
        r = run_tests(root)
        print(f"  退出码 = {r.returncode}")
        fail_block = [ln for ln in r.stderr.splitlines()
                      if ln.startswith(("FAIL:", "AssertionError", "Ran ", "FAILED"))]
        for ln in fail_block:
            print(f"  {ln}")
        print("  预期: 90 与 90.0 数值相等（assertEqual 过），但 isinstance 检查抓住类型漂移；")
        print("        退出码非 0，'改坏了'这件事不再靠人眼发现。")

        section("3. 修回实现：回归通过")
        (root / "clean.py").write_text(CLEAN_V1, encoding="utf-8")
        r = run_tests(root)
        print(f"  退出码 = {r.returncode}，尾部 = {tail(r.stderr, 2)!r}")
        print("  预期: 修复后同一套用例再次全绿——这就是'回归测试'的含义。")

        section("4. 用例数与命名习惯")
        names = [ln.split()[1] for ln in
                 (run_tests(root).stderr.splitlines()) if ln.startswith("test_")]
        print(f"  用例名（共 {len(names)} 个）: {names[:5]} ...")
        print("  预期: 名字直接写'输入与期望'（test_whitespace / test_glued_digits），")
        print("        失败时读名字就知道是哪类输入出的问题，不用进函数里猜。")


if __name__ == "__main__":
    main()
