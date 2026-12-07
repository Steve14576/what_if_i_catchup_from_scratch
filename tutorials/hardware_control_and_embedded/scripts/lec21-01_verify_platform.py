"""第21讲：选型资料讲，无C代码实验；--doc-only文档审计（skill读者合同版）。
事实来源：ST官网/UM1724/社区核实（2026-11），正文已标注；本讲无芯片实测。
"""
from __future__ import annotations
import argparse
import hashlib
import re
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
COUNT = 0


def check(condition, label):
    global COUNT
    COUNT += 1
    if not condition:
        raise AssertionError(label)


def audit():
    text = (COURSE / "21_STM32系列、开发板与平台选择.md").read_text(encoding="utf-8-sig")
    opening = text.split("## 本讲怎么走（脉络图）", 1)[0]
    for term in ["> **前置", "> **预计时间**", "> **一句话定位**", "> **本讲回答什么**",
                 "> **本讲目标（学完你能）**",
                 "> **目标达成 = 末尾\"掌握度自测\"全部打勾。**",
                 "> **怎么学这一讲**", "> **这一讲有真实验证**"]:
        check(term in opening, "reader contract bold fields")
    check("```text" in text.split("## 1 ")[0], "roadmap code block")
    check(len(re.findall(r"^## \d+ ", text, re.M)) == 9, "nine numbered system sections")
    check(len(re.findall(r"^下一站：", text, re.M)) == 10, "ten navigation slots")
    heads = re.findall(r"^\*\*Q21-(\d{2})：", text, re.M)
    check(heads == [f"{n:02d}" for n in range(1, 13)], "twelve exercise heads")
    check(text.count("**参考答案：**") == 17, "answers flat: 12 exercises + 5 homework")
    check("## 掌握度自测（行为化）" in text, "mastery section name")
    check(len(re.findall(r"^- \[ \]", text, re.M)) == 5, "five behavior targets")
    check("## 本讲小结" in text, "summary section name")
    for token in ["<details>", "\u201c", "\u201d", "待回填"]:
        check(token not in text, "format hygiene")
    check(not re.search(r"(?:^|[，。：\s])同上", text, re.M), "no abbreviated head")
    check(text.count("```") % 2 == 0, "paired fences")
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    check(len(images) == 4 and len(set(images)) == 4, "four distinct pictures")
    for image in images:
        check((COURSE / image).is_file(), "image exists")
    guide = (COURSE / "00_导览.md").read_text(encoding="utf-8-sig")
    plan = (COURSE / "PLAN.md").read_text(encoding="utf-8-sig")
    aa = (COURSE / "AA_一览.md").read_text(encoding="utf-8-sig")
    check(re.search(r"第17讲已按1\.1\.1新标准重写完成|状态：22/80", guide) is not None,
          "course progress")
    check(re.search(r"\| 21 \| STM32 系列、开发板与平台选择.*\| 已写 \|", plan) is not None,
          "outline progress")
    check(plan.count("### 4.21 第 21 讲") == 1, "one existing cognitive chain")
    check("语言风格与讲解粒度硬要求" in plan, "style discipline recorded")
    for term in ["命名规则", "开发板", "引脚可达", "克隆芯片", "封装"]:
        check(term in aa, "dictionary support")
    for term in ["STM32F103C8T6", "Nucleo", "Blue Pill", "ST-Link", "Morpho",
                 "未上板", "GD32", "CS32", "UM1724", "勘误"]:
        check(term in text, "specific boundary")
    check("2026-11" in text, "web-check date stamped")
    check(hashlib.sha256((COURSE / "sources/lec15/n1570.pdf").read_bytes()).hexdigest() ==
          "208969fec021e4f4ce87a1873765298c73e7bbb5209b1c5868967c7adfc8492e",
          "standard source untouched")
    print("[OK] document: contract, snippets, images and 3 course files", flush=True)


def main():
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="gbk", errors="backslashreplace", line_buffering=True)
    p = argparse.ArgumentParser()
    p.add_argument("--doc-only", action="store_true", help="本讲无运行实验，仅文档审计")
    args = p.parse_args()
    audit()
    print(f"[OK] document_checks={COUNT}; total={COUNT}")
    print("LIMIT: no board held or tested this lecture; facts from ST pages/community, web-checked 2026-11")


if __name__ == "__main__":
    main()
