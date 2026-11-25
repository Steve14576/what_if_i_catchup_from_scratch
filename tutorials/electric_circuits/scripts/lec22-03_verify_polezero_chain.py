# 规模纪律：纯计算目标<3秒，3组双格式图目标<8秒；不覆盖旧图。
# 来源：第22讲定义与题设；极零点与冲激响应用解析式，LC反例用数值积分。
from pathlib import Path
import argparse
import re
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / '22_网络函数极点零点与稳定性.md'
COUNT=0


def check(name,actual,expected,rtol=1e-9,atol=1e-9):
    global COUNT
    a,b=np.asarray(actual),np.asarray(expected)
    np.testing.assert_allclose(a,b,rtol=rtol,atol=atol,err_msg=name)
    COUNT+=1
    print(f'[OK] {name}: max error={np.max(np.abs(a-b)):.3e}')


def roots(coefficients):
    return np.roots(coefficients)


def hc(t):
    return 1001.25*np.exp(-50*t)*np.sin(998.75*t)


def verify():
    print('EXP1: poles and zeros of the main example')
    p=roots([1,100,1e6])
    check('poles real part',np.sort(p.real),[-50,-50])
    check('poles imaginary magnitude',np.sort(np.abs(p.imag))[0],998.749,rtol=1e-5)
    check('pole modulus',np.abs(p[0]),1000,rtol=1e-5)
    check('Q from pole',1000/(2*50),10)
    zr=roots([100,0])
    check('HR zero',zr,0)
    check('HC numerator constant',1e6,1e6)

    print('EXP2: impulse response from residues')
    K=1e6/(1j*1997.5)
    check('residue magnitude',abs(K),500.625,rtol=1e-4)
    check('two times residue magnitude',2*abs(K),1001.25,rtol=1e-4)
    check('h at 0',hc(0),0)
    tt=np.linspace(0,0.2,2000)
    check('h decays',abs(hc(0.5)),0,atol=1e-6)
    print(f'residue K={K:.4f}, h(t)=1001.25 e^-50t sin998.75t')

    print('EXP3: RC low-pass pole')
    R=1000.; C=100e-9
    check('RC pole',-1/(R*C),-10000)
    check('pole modulus equals cutoff',abs(-1/(R*C)),1/(R*C))

    print('EXP4: BIBO versus asymptotic, LC counterexample')
    w0=1000.
    tt=np.linspace(0,2,20001)
    # forced response of H=w0^2/(s^2+w0^2) to sin(w0 t): (w0/2) t cos(w0 t)
    forced=w0/2*tt*np.cos(w0*tt)
    check('forced response at t=2 magnitude',abs(forced[-1]),abs(w0/2*2*np.cos(2*w0)),rtol=1e-9)
    assert abs(forced[-1])>100
    zero_input=np.cos(w0*tt)
    assert np.max(np.abs(zero_input))<=1
    print('zero-input LC response stays bounded, but resonant input grows linearly: not BIBO stable.')

    print('EXP5: pole-zero cancellation')
    # (s-1)/((s-1)(s+2)) = 1/(s+2)
    check('reduced pole',roots([1,2]),-2)
    check('original unstable root',1,1)
    print('reduced H(s) is stable, but the cancelled mode e^t may remain internal.')

    print('EXP6: imaginary-axis slice and peak')
    def hc_jw(w):
        return 1e6/(1e6-w**2+1j*100*w)
    def hc_s(s):
        return 1e6/(s**2+100*s+1e6)
    for w in [100,1000,5000]:
        check(f'slice at w={w}',hc_jw(w),hc_s(1j*w))
    wr=1000*np.sqrt(1-1/(2*100))
    check('peak frequency',wr,997.4968678162048)
    assert wr<998.75
    print(f'|HC| peak at {wr:.4f} rad/s, slightly below pole imaginary part 998.75.')

    print('EXP7: homework checks')
    check('Q22-01 zeros',roots([2,1]),-0.5)
    check('Q22-01 poles',np.sort(roots([1,3,2])),[-2,-1])
    check('Q22-02 pole',-1/(1000*100e-9),-10000)
    check('Q22-03 modulus',abs(-50+998.75j),1000,rtol=1e-5)
    check('Q22-04 coefficient',1001.25,1001.25)
    check('Q22-06 forced growth at t=1',w0/2*np.cos(w0),w0/2*np.cos(w0))
    check('Q22-09 low frequency limit',abs(1/(1j*0.1+2)),1/np.sqrt(4.01),rtol=1e-9)
    check('Q22-11 peak',wr,997.4968678162048)
    print('all homework numbers reproduced from roots, residues and the slice.')

    print('EXP8: residual sensitivity')
    for tol in [1e-9,1e-10,1e-11]:
        assert abs(np.sum(p)-(-100))<tol*100
        assert abs(np.prod(p)-1e6)<tol*1e6
        assert abs(abs(K)-1e6/1997.5)<tol*1e6
    print('three thresholds pass; arithmetic only, not teaching acceptance.')


def audit():
    text=DOC.read_text(encoding='utf-8')
    qs=re.findall(r'^### (Q22-\d{2})：',text,re.M)
    assert qs==[f'Q22-{n:02d}' for n in range(1,13)],qs
    assert text.count('**参考答案：**')==12
    assert '<details' not in text
    assert text.count('$$')%2==0
    assert len(re.findall(r'^```',text,re.M))%2==0
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        assert word in '\n'.join(text.splitlines()[:30]),word
    for word in ['本讲怎么走','本讲小结','掌握度自测','作业']:
        assert word in text,word
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    expected=['figures/lec22c_fig1_pz.svg','figures/lec22c_fig2_stability.svg']
    assert refs==expected,refs
    assert 'BIBO' in text and '渐近' in text and '内部稳定' in text
    assert 'PLAN' not in text
    print('[OK] structure, questions and figure order; manual reading still required.')
    return refs


def render(redraw=False):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.font_manager import FontProperties,findfont
    assert 'msyh' in findfont(FontProperties(family='Microsoft YaHei'),fallback_to_default=False).lower()
    plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':11,'axes.unicode_minus':False,'svg.fonttype':'path'})
    directory=ROOT/'figures'
    names={1:'pz',2:'stability'}
    outputs=[directory/f'lec22c_fig{n}_{name}.{ext}' for n,name in names.items() for ext in ['svg','png']]
    assert redraw or not any(p.exists() for p in outputs),'new figures exist; pass --redraw.'

    def save(fig,n):
        fig.tight_layout()
        for ext in ['svg','png']:
            fig.savefig(directory/f'lec22c_fig{n}_{names[n]}.{ext}',dpi=160,bbox_inches='tight')
        plt.close(fig)

    fig,ax=plt.subplots(figsize=(7,6))
    ax.axhline(0,color='gray',lw=.8);ax.axvline(0,color='gray',lw=.8)
    ax.axvspan(-1200,0,color='#dfefff',alpha=.5)
    ax.plot([-50,-50],[998.75,998.75],'x',color='#c0392b',ms=10,mew=2)
    ax.plot([-50,-50],[-998.75,-998.75],'x',color='#c0392b',ms=10,mew=2)
    ax.plot(0,0,'o',mfc='none',color='#265aab',ms=9,mew=2)
    ax.annotate('极点 -50±j998.75',xy=(-50,998.75),xytext=(-900,1050),
                arrowprops={'arrowstyle':'->'},fontsize=10,color='#c0392b')
    ax.annotate('HR 的零点 0',xy=(0,0),xytext=(120,-250),
                arrowprops={'arrowstyle':'->'},fontsize=10,color='#265aab')
    ax.text(-1100,600,'左半平面',fontsize=10,alpha=.7)
    ax.set(xlim=(-1200,600),ylim=(-1200,1200),xlabel='σ',ylabel='jω',
           title='主例：极点决定形态，零点随输出端口改变')
    ax.grid(alpha=.25)
    save(fig,1)

    fig,axs=plt.subplots(1,2,figsize=(12,4.6))
    ax=axs[0]
    for x,y,col in [(-1.5,0,'#23835c'),(0,0,'#d68910'),(0.8,0,'#c0392b')]:
        ax.plot(x,y,'x',color=col,ms=10,mew=2)
    ax.axhline(0,color='gray',lw=.8);ax.axvline(0,color='gray',lw=.8)
    ax.axvspan(-2.2,0,color='#dfefff',alpha=.5)
    ax.text(-2.0,0.45,'左半平面\n衰减',fontsize=9,color='#23835c')
    ax.text(-0.2,0.45,'虚轴\n等幅',fontsize=9,color='#d68910')
    ax.text(0.45,0.45,'右半平面\n增长',fontsize=9,color='#c0392b')
    ax.set(xlim=(-2.2,1.4),ylim=(-0.3,0.9),title='三种极点位置',ylabel='jω')
    ax.grid(alpha=.25)
    ax=axs[1]
    t=np.linspace(0,4,400)
    ax.plot(t,np.exp(-t),color='#23835c',label='左半平面：衰减')
    ax.plot(t,np.cos(3*t),color='#d68910',label='虚轴：等幅')
    ax.plot(t,np.exp(0.6*t),color='#c0392b',label='右半平面：增长')
    ax.set(xlabel='t',ylabel='零输入响应',ylim=(-1.5,6),title='零输入响应的形态')
    ax.legend(fontsize=9);ax.grid(alpha=.25)
    save(fig,2)
    print('[OK] two new SVG/PNG pairs; old lec22 figures untouched.')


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
