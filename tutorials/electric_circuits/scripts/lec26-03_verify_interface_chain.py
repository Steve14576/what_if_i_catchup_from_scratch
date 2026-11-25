# 规模纪律：纯计算目标<2秒，1组双格式图目标<4秒；不覆盖旧图。
# 来源：第26讲结构检查与概念地图；无新数值结论。
from pathlib import Path
import argparse
import re
import time

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / '26_与后续的接口.md'
COUNT=0


def check(name,ok):
    global COUNT
    assert ok,name
    COUNT+=1
    print('[OK]',name)


def audit():
    text=DOC.read_text(encoding='utf-8')
    qs=re.findall(r'^### (Q26-\d{2})：',text,re.M)
    check('ten review questions',qs==[f'Q26-{n:02d}' for n in range(1,11)])
    check('answers laid out',text.count('**参考答案：**')==10)
    check('no details blocks','<details' not in text)
    check('balanced display math',text.count('$$')%2==0)
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        check(f'header slot {word}',word in '\n'.join(text.splitlines()[:30]))
    for word in ['本讲怎么走','本讲小结','掌握度自测','作业']:
        check(f'closing slot {word}',word in text)
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    check('one map figure',refs==['figures/lec26c_fig1_map.svg'])
    for word in ['集总','线性','时不变','状态方程','传递函数','三相']:
        check(f'boundary or mapping {word}',word in text)
    check('no PLAN leakage','PLAN' not in text)
    print('[OK] structure and mapping coverage; manual reading still required.')
    return refs


def render(redraw=False):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    from matplotlib.font_manager import FontProperties,findfont
    check('font available','msyh' in findfont(FontProperties(family='Microsoft YaHei'),fallback_to_default=False).lower())
    plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':11,'axes.unicode_minus':False,'svg.fonttype':'path'})
    directory=ROOT/'figures'
    names={1:'map'}
    outputs=[directory/f'lec26c_fig{n}_{name}.{ext}' for n,name in names.items() for ext in ['svg','png']]
    assert redraw or not any(p.exists() for p in outputs),'new figure exists; pass --redraw.'

    fig,ax=plt.subplots(figsize=(10,6))
    ax.axis('off')
    def box(x,y,w,h,text,col):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08',fill=False,edgecolor=col,lw=1.4))
        ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=10,color=col)
    box(0.3,2.6,2.8,1.2,'本课程\n电路分析基础','#265aab')
    targets=[(4.3,4.5,'模电\n受控源·运放·二端口'),
             (4.3,3.2,'信号与系统\n变换·卷积·系统函数'),
             (4.3,1.9,'控制\n状态空间·传递函数'),
             (7.6,3.9,'电力\n三相·变压器·电机'),
             (7.6,2.6,'电磁场/微波\n分布参数·传输线')]
    cols=['#c0392b','#23835c','#8e44ad','#d68910','#555555']
    for (x,y,t),c in zip(targets,cols):
        box(x,y,2.9,0.95,t,c)
        ax.annotate('',xy=(x,y+0.48),xytext=(3.1,3.2),
                    arrowprops={'arrowstyle':'->','lw':1.0,'color':c,'alpha':.8,
                                'connectionstyle':'arc3,rad=0.05'})
    ax.text(0.3,0.75,'边界：集总假设（尺寸远小于波长）、线性、时不变。越过边界需换模型。',fontsize=9)
    ax.set(xlim=(0,10.8),ylim=(0.3,5.9),title='从本课程到后续课程的概念接口')
    for ext in ['svg','png']:
        fig.savefig(directory/f'lec26c_fig1_map.{ext}',dpi=160,bbox_inches='tight')
    plt.close(fig)
    print('[OK] one new SVG/PNG pair; old lec26 figures untouched.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--figures',action='store_true')
    parser.add_argument('--redraw',action='store_true')
    args=parser.parse_args()
    start=time.perf_counter()
    refs=audit()
    if args.figures or args.redraw:
        render(args.redraw)
        assert all((ROOT/p).exists() for p in refs)
    print(f'{COUNT} checks passed; elapsed={time.perf_counter()-start:.3f}s')
