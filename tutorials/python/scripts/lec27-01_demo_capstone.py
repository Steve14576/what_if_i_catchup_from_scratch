"""第 27 讲验证脚本：完整小项目流水线（读 -> 洗 -> 统计 -> 报告）+ 测试 + 退出码。

规模纪律：一次建项目 + 4 次子进程，< 5 秒。
运行：uv run python tutorials/python/scripts/lec27-01_demo_capstone.py

讲义里引用的每一条输出都来自本脚本。
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

WIDTH = 70

PYPROJECT = """[project]
name = "gradetools"
version = "0.2.0"
requires-python = ">=3.12"
dependencies = []
"""

CLEAN = '''"""读与洗。"""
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


def load_valid(path):
    rows = []
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            name = (r.get("name") or "").strip()
            score = to_number(r.get("score"))
            if name and score is not None:
                rows.append({"name": name, "course": r.get("course"), "score": score})
    return rows
'''

STATS = '''"""统计。"""
from collections import defaultdict


def course_stats(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["course"]].append(r["score"])
    return {c: {"n": len(s), "avg": sum(s) / len(s), "max": max(s)}
            for c, s in sorted(groups.items()) if s}
'''

REPORT = '''"""报告：把统计结果排成 Markdown 表。"""


def render_markdown(stats):
    lines = ["| 课程 | 人数 | 平均 | 最高 |", "|---|---|---|---|"]
    for course, s in stats.items():
        lines.append(f"| {course} | {s['n']} | {s['avg']:.2f} | {s['max']:.0f} |")
    return "\\n".join(lines) + "\\n"
'''

MAIN = '''"""入口：python -m gradetools [--out 文件] <成绩csv>"""
import sys

from gradetools.clean import load_valid
from gradetools.report import render_markdown
from gradetools.stats import course_stats


def main(argv):
    args = argv[1:]
    out = None
    if len(args) >= 2 and args[0] == "--out":
        out, args = args[1], args[2:]
    if len(args) != 1:
        print("用法: python -m gradetools [--out 文件] <成绩csv>", file=sys.stderr)
        return 2
    try:
        rows = load_valid(args[0])
    except OSError:
        print("读不到数据文件", file=sys.stderr)
        return 1
    stats = course_stats(rows)
    if not stats:
        print("没有可用数据（全部缺失或空文件）", file=sys.stderr)
        return 1
    text = render_markdown(stats)
    if out:
        with open(out, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        print(f"已写入 {out}（{len(stats)} 门课）")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
'''

TEST_CLEAN = '''import unittest
from gradetools.clean import to_number


class ToNumberTests(unittest.TestCase):
    def test_int_keeps_type(self):
        self.assertIsInstance(to_number("90"), int)

    def test_float(self):
        self.assertEqual(to_number("90.5"), 90.5)

    def test_dirty(self):
        for bad in ("", None, "N/A", "9 0"):
            with self.subTest(bad=bad):
                self.assertIsNone(to_number(bad))
'''

TEST_REPORT = '''import unittest
from gradetools.report import render_markdown


class ReportTests(unittest.TestCase):
    def test_table_shape(self):
        text = render_markdown({"数学": {"n": 2, "avg": 87.5, "max": 90}})
        self.assertIn("| 课程 | 人数 | 平均 | 最高 |", text)
        self.assertIn("| 数学 | 2 | 87.50 | 90 |", text)
'''

GRADES = """name,course,score
张三,数学,90
李四,数学,N/A
王五,英语,
赵六,数学,85
钱八,英语,88
"""


def section(title: str) -> None:
    print("=" * WIDTH)
    print(title)
    print("=" * WIDTH)


def run(args, cwd, pythonpath):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1",
               PYTHONPATH=pythonpath)
    return subprocess.run(args, cwd=str(cwd), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env, timeout=60)


def main() -> None:
    with tempfile.TemporaryDirectory() as raw:
        home = Path(raw)
        proj = home / "gradetools"
        pkg = proj / "src" / "gradetools"
        pkg.mkdir(parents=True)
        (proj / "tests").mkdir()
        (proj / "data").mkdir()

        (proj / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
        (pkg / "__init__.py").write_text('"""gradetools 0.2.0"""\n', encoding="utf-8")
        (pkg / "clean.py").write_text(CLEAN, encoding="utf-8")
        (pkg / "stats.py").write_text(STATS, encoding="utf-8")
        (pkg / "report.py").write_text(REPORT, encoding="utf-8")
        (pkg / "__main__.py").write_text(MAIN, encoding="utf-8")
        (proj / "tests" / "test_clean.py").write_text(TEST_CLEAN, encoding="utf-8")
        (proj / "tests" / "test_report.py").write_text(TEST_REPORT, encoding="utf-8")
        (proj / "data" / "grades.csv").write_text(GRADES, encoding="utf-8")

        src = str(proj / "src")

        section("1. 流水线第一段：读 + 洗")
        r = run([sys.executable, "-c",
                 "from gradetools.clean import load_valid;"
                 "rows=load_valid('data/grades.csv');"
                 "print('有效行', len(rows)); print(rows[0]); print(rows[-1])"],
                cwd=proj, pythonpath=src)
        for line in r.stdout.splitlines():
            print(f"  {line}")

        section("2. 流水线第二段：统计 + 报告（Markdown）")
        r = run([sys.executable, "-m", "gradetools", "data/grades.csv"],
                cwd=proj, pythonpath=src)
        print(f"  退出码 = {r.returncode}")
        for line in r.stdout.splitlines():
            print(f"  {line}")

        section("3. 报告落盘：--out")
        r = run([sys.executable, "-m", "gradetools", "--out", "report.md", "data/grades.csv"],
                cwd=proj, pythonpath=src)
        print(f"  退出码 = {r.returncode}，stdout = {r.stdout.strip()!r}")
        report = (proj / "report.md").read_text(encoding="utf-8")
        print(f"  report.md 字节数 = {len(report.encode('utf-8'))}")
        for line in report.splitlines():
            print(f"  {line}")

        section("4. 流水线验收：跑测试")
        r = run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                cwd=proj, pythonpath=src)
        print(f"  退出码 = {r.returncode}")
        for line in [ln for ln in r.stderr.splitlines() if ln.startswith(("Ran ", "OK", "FAILED"))]:
            print(f"  {line}")

        section("5. 全链路反例：数据全缺失 / 读不到文件")
        (proj / "data" / "empty.csv").write_text("name,course,score\n李四,数学,N/A\n",
                                                 encoding="utf-8")
        r = run([sys.executable, "-m", "gradetools", "data/empty.csv"],
                cwd=proj, pythonpath=src)
        print(f"  全缺失: 退出码 = {r.returncode}，stderr = {r.stderr.strip()!r}")
        r = run([sys.executable, "-m", "gradetools", "no_such.csv"],
                cwd=proj, pythonpath=src)
        print(f"  无文件: 退出码 = {r.returncode}，stderr = {r.stderr.strip()!r}")
        print("  预期: 两种失败都走 1 且一句话提示——第 26 讲的 CLI 约定在完整项目里仍然成立。")

        section("6. 交付物清单")
        for p in sorted(proj.rglob("*")):
            if p.is_file():
                print(f"  {p.relative_to(proj)}  {p.stat().st_size} B")


if __name__ == "__main__":
    main()
