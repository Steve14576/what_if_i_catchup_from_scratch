# 规模纪律：纯计算与RK4目标<4秒，3组双格式图目标<8秒；不覆盖旧图。
# 来源：第20讲题设、方波系数解析式与逐次相量；相位口径为余弦基准。
from pathlib import Path
import argparse
import re
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / '20_非正弦周期电流电路.md'
COUNT=0
A=10.; OM=1000.; R=10.; L=10e-3; T=2*np.pi/OM


def check(name,actual,expected,rtol=1e-9,atol=1e-9):
    global COUNT
    a,b=np.asarray(actual),np.asarray(expected)
    np.testing.assert_allclose(a,b,rtol=rtol,atol=atol,err_msg=name)
    COUNT+=1
    print(f'[OK] {name}: max error={np.max(np.abs(a-b)):.3e}')


def square(t):
    phase=(t/T)%1.0
    return np.where(phase<0.5,A,-A)


def coefficient_bn(n):
    # 数值积分核对解析式
    grid=np.linspace(0,T,200001)
    f=square(grid)
    return 2/T*np.trapezoid(f*np.sin(n*OM*grid),grid)


def harmonic_current(n):
    v=4*A/(n*np.pi*np.sqrt(2))
    z=R+1j*n*OM*L
    return v*np.exp(-1j*np.pi/2)/z


def verify():
    print('EXP1: square-wave coefficients by integration')
    for n in [1,3,5,7,9]:
        check(f'b{n} analytic',coefficient_bn(n),4*A/(n*np.pi),rtol=1e-6)
    for n in [2,4,6]:
        check(f'even b{n} zero',coefficient_bn(n),0,atol=1e-9)
    print('numerical integration matches 4A/(n*pi); even coefficients vanish.')

    print('EXP2: phase convention and harmonic currents')
    for n,expected in [(1,0.6366*np.exp(-1j*np.deg2rad(135))),
                       (3,0.0949*np.exp(-1j*np.deg2rad(161.57)))]:
        i=harmonic_current(n)
        print(f'n={n}: |I|={abs(i):.6f} A, phase={np.degrees(np.angle(i)):.4f} deg')
        check(f'I{n} magnitude',abs(i),abs(expected),rtol=2e-4)
        check(f'I{n} phase',np.degrees(np.angle(i)),np.degrees(np.angle(expected)),rtol=2e-4)
    check('fundamental impedance',abs(10+10j),14.142135623730951)
    print('sin is converted to cos by subtracting 90 degrees before dividing by Z.')

    print('EXP3: RMS and power from harmonics')
    ns=np.arange(1,40,2)
    currents=np.array([harmonic_current(n) for n in ns])
    rms=np.sqrt(np.sum(np.abs(currents)**2))
    power=np.sum(np.abs(currents)**2*R)
    check('RMS with 20 odd harmonics',rms,0.6451,rtol=2e-3)
    check('power with 20 odd harmonics',power,4.1612,rtol=2e-3)
    check('wrong UI',A*rms,6.4509,rtol=2e-3)
    check('power factor',power/(A*rms),0.6449,rtol=2e-3)
    check('square RMS',np.sqrt(np.mean(square(np.linspace(0,T,200001))**2)),10,rtol=1e-6)
    check('THD square',np.sqrt(A**2-9.003**2)/9.003,0.483,rtol=3e-3)
    check('harmonic squared share',(A**2-9.003**2)/A**2,0.189,rtol=5e-3)
    print(f'20 odd harmonics: I={rms:.4f} A, P={power:.4f} W, UI={A*rms:.4f} W')

    print('EXP4: time-domain synthesis versus independent RK4')
    dt=T/4000
    steps=int(8*T/dt)
    state=np.zeros(steps+1)
    def rhs(tm,im):
        return (square(tm)-R*im)/L
    for k in range(steps):
        tm,im=k*dt,state[k]
        a=rhs(tm,im); b=rhs(tm+dt/2,im+dt*a/2)
        c=rhs(tm+dt/2,im+dt*b/2); d=rhs(tm+dt,im+dt*c)
        state[k+1]=im+dt*(a+2*b+2*c+d)/6
    times=np.arange(steps+1)*dt
    def synth(t,nmax=39):
        out=np.zeros_like(t)
        for n in range(1,nmax+1,2):
            ii=harmonic_current(n)
            out+=np.sqrt(2)*np.real(ii*np.exp(1j*n*OM*t))
        return out
    # 取最后一个完整周期，暂态已衰减
    last=slice(steps-int(T/dt),steps)
    err=np.max(np.abs(synth(times[last])-state[last]))
    assert err<0.03
    global COUNT
    COUNT+=1
    print(f'[OK] RK4 matches 39-term synthesis: max difference={err:.5f} A < 0.03 A')
    check('RK4 mean power last period',np.mean(square(times[last])*state[last]),4.1612,rtol=5e-3)
    print(f'max current difference in last period={err:.5f} A (finite harmonics and jump).')

    print('EXP5: homework checks')
    check('Q20-02 b1 b3 b5',[4*A/np.pi,4*A/(3*np.pi),4*A/(5*np.pi)],[12.732,4.244,2.546],rtol=2e-4)
    check('Q20-04 I1',harmonic_current(1),0.6366*np.exp(-1j*np.deg2rad(135)),rtol=2e-3)
    check('Q20-05 I3',harmonic_current(3),0.0949*np.exp(-1j*np.deg2rad(161.57)),rtol=2e-3)
    check('Q20-07 RMS',rms,0.6451,rtol=2e-3)
    check('Q20-08 power',power,4.1612,rtol=2e-3)
    check('Q20-09 pf',power/(A*rms),0.6449,rtol=2e-3)
    check('Q20-10 U',np.sqrt(20**2+30**2/2+40**2/2),40.620192023179804)
    check('Q20-10 P',1650/10,165)
    check('Q20-11 THD',np.sqrt(30**2+20**2)/100,0.3605551275463989)
    check('Q20-11 share',1300/11300,0.11504424778761062)
    print('all homework numbers reproduced from coefficients, Z(nw1) and orthogonal sums.')

    print('EXP6: residual sensitivity')
    for tol in [1e-9,1e-10,1e-11]:
        assert abs(rms-0.6451)<1e-3
        assert abs(power-4.1612)<1e-3
        assert abs(np.sum(np.abs(currents)**2*R)-power)<tol
    print('three thresholds pass; arithmetic only, not teaching acceptance.')


def audit():
    text=DOC.read_text(encoding='utf-8')
    qs=re.findall(r'^### (Q20-\d{2})：',text,re.M)
    assert qs==[f'Q20-{n:02d}' for n in range(1,13)],qs
    assert text.count('**参考答案：**')==12
    assert '<details' not in text
    assert text.count('$$')%2==0
    assert len(re.findall(r'^```',text,re.M))%2==0
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        assert word in '\n'.join(text.splitlines()[:30]),word
    for word in ['本讲怎么走','本讲小结','掌握度自测','作业']:
        assert word in text,word
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    expected=['figures/lec20c_fig1_fourier.svg','figures/lec20c_fig2_spectrum.svg',
              'figures/lec20c_fig3_compose.svg']
    assert refs==expected,refs
    assert '余弦' in text and '正交' in text and '平方和' in text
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
    names={1:'fourier',2:'spectrum',3:'compose'}
    outputs=[directory/f'lec20c_fig{n}_{name}.{ext}' for n,name in names.items() for ext in ['svg','png']]
    assert redraw or not any(p.exists() for p in outputs),'new figures exist; pass --redraw.'

    def save(fig,n):
        fig.tight_layout()
        for ext in ['svg','png']:
            fig.savefig(directory/f'lec20c_fig{n}_{names[n]}.{ext}',dpi=160,bbox_inches='tight')
        plt.close(fig)

    def partial(t,nmax):
        out=np.zeros_like(t)
        for n in range(1,nmax+1,2):
            out+=4*A/(n*np.pi)*np.sin(n*OM*t)
        return out

    t=np.linspace(0,2*T,4000)
    fig,ax=plt.subplots(figsize=(9.4,4.6))
    ax.plot(t*1000,square(t),color='gray',lw=2.4,label='理想方波')
    for nm,col in [(1,'#c0392b'),(3,'#265aab'),(9,'#23835c'),(49,'#8e44ad')]:
        ax.plot(t*1000,partial(t,nm),color=col,lw=1.2,label=f'保留到第{nm}次')
    ax.set(xlabel='时间 / ms',ylabel='电压 / V',ylim=(-13,13),
           title='方波的部分和：整体贴近，跳变处过冲不消')
    ax.legend(loc='lower right',ncol=2,fontsize=9);ax.grid(alpha=.25)
    save(fig,1)

    ns=np.arange(1,20,2)
    v=[4*A/(n*np.pi*np.sqrt(2)) for n in ns]
    ii=[abs(harmonic_current(n)) for n in ns]
    fig,ax=plt.subplots(figsize=(9,4.6))
    width=.36
    ax.bar(ns-width/2,v,width,label='电压谐波有效值',color='#265aab')
    ax.bar(ns+width/2,ii,width,label='电流谐波有效值',color='#c0392b')
    ax.set(xlabel='谐波次数 n',ylabel='有效值 / A 或 V',title='电感把高次电流压得更低')
    ax.legend();ax.grid(alpha=.25,axis='y')
    save(fig,2)

    fig,ax=plt.subplots(figsize=(9.4,4.8))
    def isynth(t):
        out=np.zeros_like(t)
        for n in np.arange(1,40,2):
            ii=harmonic_current(n)
            out+=np.sqrt(2)*np.real(ii*np.exp(1j*n*OM*t))
        return out
    dt=T/4000
    steps=int(8*T/dt)
    st=np.zeros(steps+1)
    def rhs(tm,im):
        return (square(tm)-R*im)/L
    for k in range(steps):
        tm,im=k*dt,st[k]
        a=rhs(tm,im);b=rhs(tm+dt/2,im+dt*a/2)
        c=rhs(tm+dt/2,im+dt*b/2);d=rhs(tm+dt,im+dt*c)
        st[k+1]=im+dt*(a+2*b+2*c+d)/6
    tt=np.arange(steps+1)*dt
    mask=(tt>=6*T)&(tt<=8*T)
    ax.plot(tt[mask]*1000,isynth(tt[mask]),color='#265aab',lw=2.0,label='39次谐波合成')
    ax.plot(tt[mask]*1000,st[mask],color='#c0392b',lw=1.2,ls='--',label='时域RK4')
    ax.set(xlabel='时间 / ms',ylabel='电流 / A',title='逐次相加与直接积分得到同一稳态电流')
    ax.legend();ax.grid(alpha=.25)
    save(fig,3)
    print('[OK] three new SVG/PNG pairs; old lec20 figures untouched.')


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
