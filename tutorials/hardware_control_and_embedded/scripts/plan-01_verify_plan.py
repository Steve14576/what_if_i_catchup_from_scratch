"""规划复核：只读同课程 PLAN.md，目标 < 2 秒，无第三方依赖。

对应文档：../PLAN.md，第五区“规划复核脚本”。
本脚本验证文件组织，不证明技术事实、专业覆盖、教学质量或实物安全。
损坏文本只放在内存中测试，不修改 PLAN 或创建临时文件。
"""

from __future__ import annotations

import hashlib
import re
import sys
import time
from pathlib import Path


COURSE = Path(__file__).resolve().parents[1]
ROOT = COURSE.parents[1]
PLAN = COURSE / "PLAN.md"
EXPECTED = [f"{number:02d}" for number in range(1, 81)]
SECTION_NAMES = [
    "一、目标与读者画像",
    "二、骨架大纲",
    "三、地毯式覆盖清单",
    "四、每讲认知思维链条",
    "五、两遍走状态",
]
COVERAGE_LABELS = [
    "覆盖",
    "标准与自由度",
    "嵌套与组合",
    "被控与外部打断",
    "重复与共存",
    "规范",
    "相邻边界",
]
CHAIN_LABELS = [
    "我带着什么来",
    "第一反应",
    "巩固疑问（按顺序）",
    "自由发问",
    "学完后我的新心智模型",
    "还悬着的钩子",
]


def validate(text: str) -> tuple[list[str], dict[str, int]]:
    """返回所有发现与计数，不因为某一项失败而跳过剩余检查。"""
    errors: list[str] = []
    headings = list(re.finditer(r"^## (.+)$", text, re.M))
    if [match.group(1) for match in headings] != SECTION_NAMES:
        errors.append("section_order")
        return errors, {}
    sections = {
        match.group(1): text[match.end():headings[index + 1].start()]
        if index + 1 < len(headings) else text[match.end():]
        for index, match in enumerate(headings)
    }
    outline = sections[SECTION_NAMES[1]]
    rows = list(re.finditer(r"^\| (\d{2}) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", outline, re.M))
    if [row.group(1) for row in rows] != EXPECTED:
        errors.append("outline_ids")
    titles = {row.group(1): row.group(2).strip() for row in rows}
    if any(row.group(5).strip() not in {"待写", "已写"} for row in rows):
        errors.append("outline_status")

    coverage_text = sections[SECTION_NAMES[2]]
    coverage = list(re.finditer(r"^#### 第 (\d{2}) 讲：(.+)$", coverage_text, re.M))
    if [item.group(1) for item in coverage] != EXPECTED:
        errors.append("coverage_ids")
    for index, item in enumerate(coverage):
        number = item.group(1)
        if item.group(2) != titles.get(number):
            errors.append(f"coverage_title_{number}")
        end = coverage[index + 1].start() if index + 1 < len(coverage) else len(coverage_text)
        body = coverage_text[item.end():end]
        for label in COVERAGE_LABELS:
            matches = re.findall(rf"^- {re.escape(label)}：(.+)$", body, re.M)
            if len(matches) != 1 or len(matches[0].strip()) < 8:
                errors.append(f"coverage_field_{number}_{label}")

    chain_text = sections[SECTION_NAMES[3]]
    chains = list(re.finditer(r"^### 4\.(\d+) 第 (\d{2}) 讲：(.+)$", chain_text, re.M))
    if [item.group(2) for item in chains] != EXPECTED:
        errors.append("chain_ids")
    fixed_questions = free_questions = 0
    for index, item in enumerate(chains):
        number = item.group(2)
        if int(item.group(1)) != int(number):
            errors.append(f"chain_heading_{number}")
        if item.group(3) != titles.get(number):
            errors.append(f"chain_title_{number}")
        end = chains[index + 1].start() if index + 1 < len(chains) else len(chain_text)
        body = chain_text[item.end():end]
        positions = []
        for label in CHAIN_LABELS:
            matches = list(re.finditer(rf"^- {re.escape(label)}：", body, re.M))
            if len(matches) != 1:
                errors.append(f"chain_field_{number}_{label}")
            else:
                positions.append(matches[0].start())
        if len(positions) == len(CHAIN_LABELS) and positions != sorted(positions):
            errors.append(f"chain_order_{number}")
        parts = re.search(
            r"^- 巩固疑问（按顺序）：\n(.*?)^- 自由发问：\n(.*?)^- 学完后我的新心智模型：",
            body, re.M | re.S,
        )
        if not parts:
            errors.append(f"question_parts_{number}")
            continue
        for label, part, lower, upper in [
            ("fixed", parts.group(1), 6, 14),
            ("free", parts.group(2), 4, 9),
        ]:
            questions = re.findall(r"^  - (.+)$", part, re.M)
            if not lower <= len(questions) <= upper:
                errors.append(f"question_count_{number}_{label}")
            if any(not re.search(r"[？?]→ .+。$", question) for question in questions):
                errors.append(f"question_target_{number}_{label}")
            if label == "fixed":
                fixed_questions += len(questions)
            else:
                free_questions += len(questions)

    goals = sections[SECTION_NAMES[0]]
    for phrase in ["独立成立", "不依赖仓库里的其他课程", "未上板验证", "403", "待精读"]:
        if phrase not in goals:
            errors.append(f"scope_boundary_{phrase}")
    sources = re.findall(r"^\| .*https://.* \| .* \| .* \|$", goals, re.M)
    if len(sources) < 10:
        errors.append("source_table")
    for token in ["“", "”", "<details>", "\\(", "\\["]:
        if token in text:
            errors.append(f"format_token_{token}")
    state = sections[SECTION_NAMES[4]]
    for phrase in ["05 已写", "实物验证 | 01—05 未开展", "不声称课程教学完成"]:
        if phrase not in state:
            errors.append(f"stage_boundary_{phrase}")
    return errors, {
        "lectures": len(rows),
        "coverage_groups": len(coverage),
        "six_question_decisions": len(coverage) * 6,
        "chains": len(chains),
        "fixed_questions": fixed_questions,
        "free_questions": free_questions,
        "source_rows": len(sources),
        "lines": len(text.splitlines()),
    }


def main() -> int:
    start = time.perf_counter()
    before = PLAN.read_bytes()
    text = before.decode("utf-8-sig").replace("\r\n", "\n")
    errors, counts = validate(text)
    print("PLAN structural verification; expect 80 lectures, 80 coverage groups, 80 chains")
    for key, value in counts.items():
        print(f"{key}: {value}")
    print(f"sha256: {hashlib.sha256(before).hexdigest()}")
    skill = ROOT / "wiicufs--tutorialgen" / "SKILL.md"
    reference = ROOT / "wiicufs--tutorialgen" / "reference.md"
    for path in [skill, reference]:
        content = path.read_bytes()
        lines = len(content.decode("utf-8-sig").splitlines())
        print(f"skill_source: {path.name}; lines={lines}; sha256={hashlib.sha256(content).hexdigest()}")
    if errors:
        print(f"[FAIL] positive_case: {len(errors)} errors")
        for error in errors:
            print(error.encode("ascii", "backslashreplace").decode("ascii"))
        return 1
    print("[OK] positive_case")

    mutations = {
        "missing_six_question": text.replace("- 嵌套与组合：", "- 删除字段：", 1),
        "missing_chain_question": re.sub(r"^  - 我现在到底要学哪几类东西？→ 系统全景。\n", "", text, count=1, flags=re.M),
        "duplicate_lecture": text.replace("| 80 | 复刻前准备", "| 79 | 复刻前准备", 1),
        "false_delivery_status": text.replace("| 已写 |", "| 已交付 |", 1),
        "missing_mapping": text.replace("？→ 系统全景。", "？", 1),
        "bad_section_order": text.replace("## 二、骨架大纲", "## 二、错误区域", 1),
    }
    for name, damaged in mutations.items():
        if damaged == text or not validate(damaged)[0]:
            print(f"[FAIL] negative_case: {name}")
            return 1
        print(f"[OK] negative_case: {name}")
    if PLAN.read_bytes() != before:
        print("[FAIL] input_changed_during_run")
        return 1
    print("[OK] input_unchanged")
    print(f"runtime_seconds: {time.perf_counter() - start:.4f}")
    print("LIMIT: not a technical, teaching-quality, factual, or hardware-safety approval")
    return 0


if __name__ == "__main__":
    sys.exit(main())
