# 规模纪律：只读审计，目标<3秒；不修改讲义、不生成图。
# 来源：全课程结构契约；只检查可机械核对的项，不判断“讲得是否清楚”。
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
HEADER=['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']
CLOSING=['本讲怎么走','本讲小结','掌握度自测','作业']
BANNED=['<details','账本','旧账','核账','武器','魔法','舞台','面孔','金律','宪法']


def main():
    issues=[]
    notes=[]
    lectures=sorted([p for p in ROOT.glob('[0-2][0-9]_*.md') if not p.name.startswith('00_')])
    print(f'found {len(lectures)} lecture files')
    total_q=0
    for path in lectures:
        text=path.read_text(encoding='utf-8')
        head='\n'.join(text.splitlines()[:40])
        missing=[w for w in HEADER if w not in head]
        if missing:
            issues.append(f'{path.name}: missing header {missing}')
        missing=[w for w in CLOSING if w not in text]
        if missing:
            issues.append(f'{path.name}: missing closing {missing}')
        if text.count('$$')%2:
            issues.append(f'{path.name}: odd number of $$ delimiters')
        if len(re.findall(r'^```',text,re.M))%2:
            issues.append(f'{path.name}: unbalanced code fences')
        for word in BANNED:
            if word in text:
                issues.append(f'{path.name}: banned token {word!r}')
        qs=re.findall(r'^### (Q(\d{2})-\d{2})[：:]',text,re.M)
        if qs:
            total_q+=len(qs)
            nums=[q[1] for q in qs]
            if len(set(nums))!=1:
                issues.append(f'{path.name}: mixed lecture prefixes in question ids {sorted(set(nums))}')
            if len(set(q[0] for q in qs))!=len(qs):
                issues.append(f'{path.name}: duplicate question ids')
            answers=text.count('**参考答案：**')
            if answers!=len(qs):
                issues.append(f'{path.name}: {len(qs)} questions but {answers} answers')
        else:
            legacy=re.findall(r'\*\*Q\d+[\.．、]',text)
            notes.append(f'{path.name}: no QNN-xx ids; {len(legacy)} legacy Qn-style items')
        refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
        missing_figs=[r for r in refs if not (ROOT/r).exists()]
        if missing_figs:
            issues.append(f'{path.name}: missing figure files {missing_figs}')
        print(f'{path.name}: {len(qs)} questions, {len(refs)} figures, {len(text.splitlines())} lines')
    print(f'total questions with QNN-xx ids: {total_q}')
    if notes:
        print('\nNOTES (format differences, not structural failures):')
        for item in notes:
            print(' -',item)
    if issues:
        print('\nISSUES:')
        for item in issues:
            print(' -',item)
        sys.exit(1)
    print('\nall mechanical checks passed; this does not prove teaching quality.')


if __name__=='__main__':
    main()
