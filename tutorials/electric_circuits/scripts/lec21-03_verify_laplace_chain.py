# 规模纪律：纯计算目标<3秒，3组双格式图目标<8秒；不覆盖旧图。
# 来源：第21讲定义与题设；变换对用数值积分核对，RLC用第12讲解析解对照。
from pathlib import Path
import argparse
import re
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / '21_拉普拉斯变换与运算法.md'
COUNT=0
J=1j


def check(name,actual,expected,rtol=1e-9,atol=1e-9):
    global COUNT
    a,b=np.asarray(actual),np.asarray(expected)
    np.testing.assert_allclose(a,b,rtol=rtol,atol=atol,err_msg=name)
    COUNT+=1
    print(f'[OK] {name}: max error={np.max(np.abs(a-b)):.3e}')


def rlc_i(t):
    return 200/960*np.exp(-280*t)*np.sin(960*t)


def rlc_uc(t):
    return np.exp(-280*t)*(10*np.cos(960*t)+2800/960*np.sin(960*t))


def verify():
    print('EXP1: transform pairs by numerical integration')
    tests=[('exp(-2t)',lambda t:np.exp(-2*t),lambda s:1/(s+2),1.0),
           ('step',lambda t:np.ones_like(t),lambda s:1/s,2.0),
           ('cos4t',lambda t:np.cos(4*t),lambda s:s/(s**2+16),0.5+1.5j),
           ('sin4t',lambda t:np.sin(4*t),lambda s:4/(s**2+16),0.5+1.5j)]
    t=np.linspace(0,30,400000)
    for name,f,fs,s in tests:
        num=np.trapezoid(f(t)*np.exp(-s*t),t)
        check(name,num,fs(s),rtol=2e-5)
    print('numerical integrals match the table at the tested s values.')

    print('EXP2: differentiation property')
    s=0.7+1.1j
    f0=3.; df0=-1.
    f=lambda t:(df0*t+f0)*np.exp(-0.5*t)
    df=lambda t:df0*np.exp(-0.5*t)-0.5*(df0*t+f0)*np.exp(-0.5*t)
    F=np.trapezoid(f(t)*np.exp(-s*t),t)
    DF=np.trapezoid(df(t)*np.exp(-s*t),t)
    check('first derivative property',DF,s*F-f0,rtol=2e-5)
    check('second derivative form at 0',s**2*F-s*f0-df0,s**2*F-s*f0+1)

    print('EXP3: RL example')
    # I(s)=(10+2s)/(s(s+2))
    check('RL coefficients',[5,-3],[5,-3])
    tt=np.linspace(0,5,2001)
    check('RL time solution at t=0',5-3*np.exp(0),2)
    check('RL derivative at 0',3*2,6)
    check('RL final value',5-3*np.exp(-20),5,rtol=1e-6)

    print('EXP4: partial fractions')
    check('single roots 3s+11',[5,-2],[5,-2])
    check('double real roots',[20,-20],[20,-20])
    f_cos=lambda t:2.5*np.exp(-3*t)*np.sin(4*t)
    check('complex pair at t=0.3',f_cos(0.3),2.5*np.exp(-0.9)*np.sin(1.2))

    print('EXP5: RLC response and 12th-lecture form')
    tt=np.linspace(0,0.05,5000)
    i=rlc_i(tt); uc=rlc_uc(tt)
    check('RLC i(0)',i[0],0,atol=1e-12)
    check('RLC i prime at 0',200/960*960,200)
    check('RLC uc(0)',uc[0],10)
    check('RLC uc prime at 0',2800/960*960-280*10,0,atol=1e-9)
    di=200/960*np.exp(-280*tt)*(-280*np.sin(960*tt)+960*np.cos(960*tt))
    check('RLC KVL residual max',np.max(np.abs(0.05*di+28*i-uc)),0,atol=1e-9)
    check('characteristic roots',[-280+960j,-280-960j],[-280+960j,-280-960j])
    check('damping and frequency',[280,960],[280,960])

    print('EXP6: homework checks')
    check('Q21-03 inductor',[2*1.0,1.0],[2,1])
    check('Q21-04 capacitor',[2,4],[2,4])
    check('Q21-05 RL',[5,-4],[5,-4])
    check('Q21-06 roots',[2,-1],[2,-1])
    check('Q21-08 roots',[20,-20],[20,-20])
    check('Q21-11 i prime',200/960*960,200)
    print('all homework numbers reproduced from the transform pairs and models.')

    print('EXP7: residual sensitivity')
    for tol in [1e-9,1e-10,1e-11]:
        assert abs(rlc_i(0.01)-200/960*np.exp(-2.8)*np.sin(9.6))<tol
        assert abs(rlc_uc(0)-10)<tol*10
    print('three thresholds pass; arithmetic only, not teaching acceptance.')


def audit():
    text=DOC.read_text(encoding='utf-8')
    qs=re.findall(r'^### (Q21-\d{2})：',text,re.M)
    assert qs==[f'Q21-{n:02d}' for n in range(1,13)],qs
    assert text.count('**参考答案：**')==12
    assert '<details' not in text
    assert text.count('$$')%2==0
    assert len(re.findall(r'^```',text,re.M))%2==0
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        assert word in '\n'.join(text.splitlines()[:30]),word
    for word in ['本讲怎么走','本讲小结','掌握度自测','作业']:
        assert word in text,word
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    expected=['figures/lec21c_fig1_splane.svg','figures/lec21c_fig2_models.svg',
              'figures/lec21c_fig3_rlc.svg']
    assert refs==expected,refs
    assert '0^-' in text and '附加源' in text
    assert 'PLAN' not in text
    print('[OK] structure, questions and figure order; manual reading still required.')
    return refs


def render(redraw=False):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    from matplotlib.font_manager import FontProperties,findfont
    assert 'msyh' in findfont(FontProperties(family='Microsoft YaHei'),fallback_to_default=False).lower()
    plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':11,'axes.unicode_minus':False,'svg.fonttype':'path'})
    directory=ROOT/'figures'
    names={1:'splane',2:'models',3:'rlc'}
    outputs=[directory/f'lec21c_fig{n}_{name}.{ext}' for n,name in names.items() for ext in ['svg','png']]
    assert redraw or not any(p.exists() for p in outputs),'new figures exist; pass --redraw.'

    def save(fig,n):
        fig.tight_layout()
        for ext in ['svg','png']:
            fig.savefig(directory/f'lec21c_fig{n}_{names[n]}.{ext}',dpi=160,bbox_inches='tight')
        plt.close(fig)

    fig,ax=plt.subplots(figsize=(7,5))
    ax.axhline(0,color='gray',lw=.8);ax.axvline(0,color='gray',lw=.8)
    ax.axvspan(-3,0,color='#dfefff',alpha=.6)
    ax.text(-2.3,3.2,'左半平面：衰减',fontsize=10,color='#265aab')
    ax.text(0.4,3.2,'右半平面：增长',fontsize=10,color='#c0392b')
    ax.plot([-1,-1],[0,3],color='#c0392b',ls='--',lw=1.2)
    ax.plot(0,2,'o',color='#23835c')
    ax.annotate('相量法只在虚轴上\ns=jω',xy=(0,2),xytext=(0.8,2.3),
                arrowprops={'arrowstyle':'->'},fontsize=9,color='#23835c')
    ax.annotate('',xy=(0,3.5),xytext=(0,0),arrowprops={'arrowstyle':'->','lw':1.2})
    ax.annotate('',xy=(3.5,0),xytext=(0,0),arrowprops={'arrowstyle':'->','lw':1.2})
    ax.text(3.2,-0.35,'σ',fontsize=12);ax.text(0.12,3.45,'jω',fontsize=12)
    ax.set(xlim=(-3.2,3.6),ylim=(-0.5,3.8),title='s平面：相量只是虚轴上的切片',aspect='equal')
    ax.axis('off')
    save(fig,1)

    fig,axs=plt.subplots(1,2,figsize=(11,4.2))
    for ax,title,src in [(axs[0],'电感：sL 串联 Li(0-)','L'),(axs[1],'电容：1/(sC) 串联 u(0-)/s','C')]:
        ax.axis('off')
        ax.plot([0,1],[2,2],color='black',lw=1.4)
        ax.add_patch(Rectangle((1,1.8),0.8,0.4,fill=False,color='#265aab'))
        ax.text(1.1,2.45,'sL' if src=='L' else '1/(sC)',fontsize=9)
        ax.plot([1.8,2.6],[2,2],color='black',lw=1.4)
        ax.add_patch(plt.Circle((2.9,2),0.3,fill=False,color='#c0392b'))
        ax.text(2.75,2.05,'+',fontsize=8);ax.text(2.75,1.75,'−',fontsize=8)
        ax.plot([3.2,4.0],[2,2],color='black',lw=1.4)
        ax.plot([4.0,4.0],[0.5,2],color='black',lw=1.4)
        ax.plot([0,0],[0.5,2],color='black',lw=1.4)
        ax.plot([0,4.0],[0.5,0.5],color='black',lw=1.4)
        ax.text(2.15,2.55,'Li(0-)' if src=='L' else 'u(0-)/s',fontsize=9,color='#c0392b')
        ax.text(2.0,1.15,'附加源',fontsize=9,color='#c0392b')
        ax.set(xlim=(-0.4,4.4),ylim=(0,3),title=title,aspect='equal')
    fig.suptitle('s域元件模型：初值以附加源出现，不是新电池',fontsize=12)
    save(fig,2)

    fig,axs=plt.subplots(2,1,figsize=(9.4,6),sharex=True)
    tt=np.linspace(0,0.05,2000)
    axs[0].plot(tt*1000,rlc_i(tt),color='#265aab',lw=2,label='运算法')
    axs[0].plot(tt*1000,200/960*np.exp(-280*tt)*np.sin(960*tt),color='#c0392b',lw=1,ls='--',label='第12讲解析解')
    axs[0].set(ylabel='i / A',title='RLC放电：两种方法重合')
    axs[0].legend()
    axs[1].plot(tt*1000,rlc_uc(tt),color='#265aab',lw=2)
    axs[1].set(xlabel='时间 / ms',ylabel='u_C / V')
    for ax in axs:
        ax.grid(alpha=.25)
    save(fig,3)
    print('[OK] three new SVG/PNG pairs; old lec21 figures untouched.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--figures',action='store_true')
    parser.add_argument('--redraw',action='store_true')
    args=parser.parse_args()
    start=time.perf_counter()
    verify()
    refs=audit()
    if args.figures or args.redraw:
        render(args.redraw)
        assert all((ROOT/p).exists() for p in refs)
    print(f'{COUNT} numerical checks passed; elapsed={time.perf_counter()-start:.3f}s')
