"""第 26 讲验证脚本：最小项目结构 / pyproject 解析 / python -m 入口 / 从别处跑通 / 退出码。

规模纪律：临时项目一次建成，3 次子进程，< 5 秒。
运行：uv run python tutorials/python/scripts/lec26-01_demo_project.py

讲义里引用的每一条输出都来自本脚本。
"""

import os
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

WIDTH = 70

PYPROJECT = """[project]
name = "gradetools"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = []
"""

INIT = '''"""gradetools：第 26 讲的最小项目示例。"""
'''

CLEAN = '''"""数据清洗：第 23 讲的 to_number 与 load_rows。"""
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

STATS = '''"""统计：第 23 讲的 course_stats（含最小捕获）。"""
import csv
from collections import defaultdict

from gradetools.clean import to_number


def course_stats(path):
    groups = defaultdict(list)
    try:
        with open(path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                name = (row.get("name") or "").strip()
                score = to_number(row.get("score"))
                if name and score is not None:
                    groups[row.get("course")].append(score)
    except (OSError, csv.Error):
        return {}
    return {c: {"n": len(s), "avg": sum(s) / len(s), "max": max(s)}
            for c, s in sorted(groups.items()) if s}
'''

MAIN = '''"""入口：python -m gradetools <成绩csv>"""
import sys

from gradetools.stats import course_stats


def main(argv):
    if len(argv) != 2:
        print("用法: python -m gradetools <成绩csv>", file=sys.stderr)
        return 2
    stats = course_stats(argv[1])
    if not stats:
        print("没有可用数据（文件不存在，或有效成绩为空）", file=sys.stderr)
        return 1
    for course, s in stats.items():
        print(f"{course}: n={s['n']} 平均={s['avg']:.2f} 最高={s['max']:.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
'''

README = """# gradetools

统计成绩 CSV：每门课的有效人数、平均分、最高分。

## 运行

    # 项目根目录下
    # Windows PowerShell:
    $env:PYTHONPATH = "src"; python -m gradetools data/grades.csv

## 数据格式

首行为表头 name,course,score；缺失成绩写空或 N/A。

## 退出码

0 成功；1 没有可用数据；2 参数不对。
"""

GITIGNORE = """.venv/
__pycache__/
*.pyc
data/*.csv
"""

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


def run(args, cwd, env_extra=None):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    env.update(env_extra or {})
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
        (pkg / "__init__.py").write_text(INIT, encoding="utf-8")
        (pkg / "clean.py").write_text(CLEAN, encoding="utf-8")
        (pkg / "stats.py").write_text(STATS, encoding="utf-8")
        (pkg / "__main__.py").write_text(MAIN, encoding="utf-8")
        (proj / "README.md").write_text(README, encoding="utf-8")
        (proj / ".gitignore").write_text(GITIGNORE, encoding="utf-8")
        (proj / "data" / "grades.csv").write_text(GRADES, encoding="utf-8")

        section("1. 项目结构（README 描述的东西必须真实存在）")
        for p in sorted(proj.rglob("*")):
            rel = p.relative_to(proj)
            print(f"  {'目录' if p.is_dir() else '文件'}: {rel}")

        section("2. pyproject.toml：机器可读的元数据")
        meta = tomllib.loads((proj / "pyproject.toml").read_text(encoding="utf-8"))
        print(f"  tomllib 解析成功, name={meta['project']['name']!r}, "
              f"version={meta['project']['version']!r}")
        print(f"  requires-python = {meta['project']['requires-python']!r}")
        print("  预期: 写进 README 的'需要什么'，同时要有一份机器能读的版本。")

        section("3. 从项目根跑 python -m gradetools")
        r = run([sys.executable, "-m", "gradetools", "data/grades.csv"],
                cwd=proj, env_extra={"PYTHONPATH": "src"})
        print(f"  退出码 = {r.returncode}")
        for line in r.stdout.splitlines():
            print(f"  {line}")
        print("  预期: 数学 n=2 平均 87.50（缺失不进统计），英语 n=1 平均 88.00。")

        section("4. 从别处跑：换 cwd 与绝对路径")
        r = run([sys.executable, "-m", "gradetools", str(proj / "data" / "grades.csv")],
                cwd=home, env_extra={"PYTHONPATH": str(proj / "src")})
        print(f"  在上级目录运行: 退出码 = {r.returncode}，首行 = {r.stdout.splitlines()[0] if r.stdout else '(无)'}")
        print("  预期: 包经 PYTHONPATH 可被找到，数据用绝对路径，结果一致。")

        section("5. 出错时的退出码与提示")
        r = run([sys.executable, "-m", "gradetools", "no_such.csv"],
                cwd=proj, env_extra={"PYTHONPATH": "src"})
        print(f"  文件不存在: 退出码 = {r.returncode}，stderr = {r.stderr.strip()!r}")
        r = run([sys.executable, "-m", "gradetools"], cwd=proj,
                env_extra={"PYTHONPATH": "src"})
        print(f"  缺参数:     退出码 = {r.returncode}，stderr = {r.stderr.strip()!r}")
        print("  预期: 1 与 2 分开，提示走 stderr；traceback 留给真正的意外（第 18 讲）。")

        section("6. README 与 .gitignore")
        print("  README.md 关键行:")
        for ln in README.splitlines():
            if ln.strip() and not ln.startswith(" ") and not ln.startswith("#"):
                print(f"    {ln}")
        print("  .gitignore:")
        for ln in GITIGNORE.splitlines():
            if ln.strip():
                print(f"    {ln}")
        print("  预期: README 里的运行命令与实测命令一致（第 3 节）；环境与数据不进仓库。")

        section("7. 没装包时 pip install -e . 会怎样（如实标注）")
        print("  [未实测标注] 本机网络不可达，未执行 pip install -e .；")
        print("        editable 安装需要构建后端（setuptools 等），本课程只描述流程：")
        print("        pyproject 加 [build-system] -> pip install -e . -> 命令行直接 gradetools。")


if __name__ == "__main__":
    main()
