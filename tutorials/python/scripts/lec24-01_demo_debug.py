"""第 24 讲验证脚本：traceback 定位 / assert 与 -O / logging 分级 / pdb 会话 / 最小复现。

规模纪律：5 个子进程 + 纯内存操作，< 3 秒。
运行：uv run python tutorials/python/scripts/lec24-01_demo_debug.py

讲义里引用的每一条输出都来自本脚本。
"""

import logging
import os
import subprocess
import sys
import tempfile
from pathlib import Path

WIDTH = 70


def section(title: str) -> None:
    print("=" * WIDTH)
    print(title)
    print("=" * WIDTH)


def run_file(path: Path, args: list[str] | None = None,
             stdin: str | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    return subprocess.run(
        [sys.executable, *(args or []), str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=env, timeout=30, input=stdin, cwd=str(cwd) if cwd else None,
    )


def indent(text: str, prefix: str = "    ") -> None:
    for line in text.rstrip().splitlines():
        print(prefix + line)


def main() -> None:
    with tempfile.TemporaryDirectory() as raw:
        root = Path(raw)

        section("1. 坏程序 A：越界，traceback 直接给出行号")
        bad = root / "bad_a.py"
        bad.write_text(
            "def average_ignore_last(scores):\n"
            "    total = 0\n"
            "    for i in range(len(scores)):\n"
            "        total += scores[i + 1]        # 想跳过第一个，写成了 i+1\n"
            "    return total / len(scores)\n"
            "\n"
            "print(average_ignore_last([90, 85, 88]))\n",
            encoding="utf-8",
        )
        r = run_file(bad)
        print(f"  退出码 = {r.returncode}")
        indent(r.stderr)
        print("  预期: traceback 指到第 4 行 scores[i + 1]；读法按第 18 讲：")
        print("        类型 IndexError + 最下面块 = 出错位置 + 上面块 = 调用链。")

        section("2. 坏程序 A 修复后 + 坏程序 B：不报错但结果错，assert 抓不变量")
        fixed = root / "fixed_a.py"
        fixed.write_text(
            "def average_skip_first(scores):\n"
            "    assert len(scores) >= 1, '至少要有一个成绩'\n"
            "    return sum(scores[1:]) / len(scores[1:])\n"
            "\n"
            "print(average_skip_first([90, 85, 88]))\n",
            encoding="utf-8",
        )
        r = run_file(fixed)
        print(f"  修复后输出 = {r.stdout.strip()!r}，退出码 {r.returncode}")

        empty = root / "bad_b.py"
        empty.write_text(
            "def average(scores):\n"
            "    assert scores, '成绩列表为空，除法会炸'\n"
            "    return sum(scores) / len(scores)\n"
            "\n"
            "print(average([]))\n",
            encoding="utf-8",
        )
        r = run_file(empty)
        print(f"  assert 失败（默认模式）: 退出码 {r.returncode}")
        indent(r.stderr)
        r_o = run_file(empty, args=["-O"])
        print(f"  python -O（剥离 assert）: 退出码 {r_o.returncode}")
        indent(r_o.stderr)
        print("  预期: assert 是开发期检查，-O 下被剥离，防线消失（这里退成 ZeroDivisionError）。")

        section("3. logging：分级输出，默认只看 WARNING 以上")
        log = root / "use_log.py"
        log.write_text(
            "import logging\n"
            "logging.basicConfig(level=logging.INFO, format='%(levelname)s %(message)s')\n"
            "logging.debug('这一行默认看不到')\n"
            "logging.info('读到 3 行有效数据')\n"
            "logging.warning('2 个缺失成绩被跳过')\n"
            "logging.error('课程列全部缺失')\n",
            encoding="utf-8",
        )
        r = run_file(log)
        print(f"  level=INFO 时输出（走 stderr，这里合并显示）:")
        indent(r.stderr)
        log2 = root / "use_log2.py"
        log2.write_text(log.read_text(encoding="utf-8").replace("INFO", "DEBUG"), encoding="utf-8")
        r = run_file(log2)
        print(f"  level=DEBUG 时 debug 行也出现 = {'这一行默认看不到' in r.stderr}")
        print("  预期: 比 print 好在两件事——分级别可开关、输出带级别标签且走 stderr。")

        section("4. breakpoint()：pdb 里看变量")
        bp = root / "with_bp.py"
        bp.write_text(
            "scores = [90, 85, 88]\n"
            "cleaned = [s for s in scores if s >= 60]\n"
            "breakpoint()\n"
            "print('never reached in this demo')\n",
            encoding="utf-8",
        )
        r = run_file(bp, stdin="p scores\np cleaned\nq\n")
        print("  pdb 交互原文（喂了 p scores / p cleaned / q 三个命令）：")
        indent(r.stdout)
        print("  预期: p 命令打印变量当前值；q 退出。图形调试器（第 07 讲）做的是同一件事。")

        section("5. 最小复现：把 6 行的故障缩成 2 行")
        big = root / "big.py"
        big.write_text(
            "def load(path):\n"
            "    return open(path, encoding='utf-8').readlines()\n"
            "\n"
            "def clean(lines):\n"
            "    return [ln.split(',')[2] for ln in lines]\n"
            "\n"
            "def report(lines):\n"
            "    return sorted(set(clean(lines)))[:3]\n"
            "\n"
            "print(report(load('grades.csv')))\n",
            encoding="utf-8",
        )
        (root / "grades.csv").write_text("a,b,90\nc,d\n", encoding="utf-8")  # 第二行缺一列
        r = run_file(big, cwd=root)
        tail = [ln for ln in r.stderr.strip().splitlines() if ln.strip()][-2:]
        print(f"  大脚本退出码 = {r.returncode}，最后两行报错：")
        for ln in tail:
            print(f"      {ln}")
        print("  现在把可疑函数逐一替换成'只保留出错输入'的最小版本：")
        mini = root / "mini.py"
        mini.write_text(
            "lines = open('grades.csv', encoding='utf-8').readlines()\n"
            "print(lines[1].split(',')[2])   # 若这行也炸，bug 就在这两行里\n",
            encoding="utf-8",
        )
        r2 = run_file(mini, cwd=root)
        tail2 = [ln for ln in r2.stderr.strip().splitlines() if ln.strip()][-1:]
        print(f"  最小版退出码 = {r2.returncode}，报错尾行：")
        for ln in tail2:
            print(f"      {ln}")
        print(f"  两次报错同类型 = {('IndexError' in r.stderr) == ('IndexError' in r2.stderr)}")
        print("  预期: 复现脚本越小，'哪个假设错了'越清楚；这也是发求助帖时该贴的东西。")

        section("6. 二分定位：把'不知道哪里错'变成'只剩一半'")
        print("  策略（对 12 个函数组成的脚本）：")
        print("  1) 在输出处 assert 一个应成立的中间结果 -> 若炸，错在前面一半")
        print("  2) 对出错的那一半再插一次 assert -> 又砍一半")
        print("  3) log(n) 次后只剩一个函数")
        print("  预期: 这是 git bisect 与'注释一半'共用的思想：每次比较都排除一半。")


if __name__ == "__main__":
    main()
