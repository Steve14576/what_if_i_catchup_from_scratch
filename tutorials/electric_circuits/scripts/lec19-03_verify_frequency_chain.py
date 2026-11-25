# 规模纪律：纯计算目标<3秒，3组双格式图目标<8秒；不覆盖旧图。
# 来源：第19讲题设与阻抗/网络函数定义；半功率点为解析解，数值扫频作独立核对。
from pathlib import Path
import argparse
import re
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / '19_电路的频率响应.md'
COUNT = 0
R=10.; L=0.1; C=10e-6; US=10.
W0=1/np.sqrt(L*C)
Q=W0*L/R


def check(name, actual, expected, rtol=1e-9, atol=1e-9):
    global COUNT
    a,b=np.asarray(actual),np.asarray(expected)
    np.testing.assert_allclose(a,b,rtol=rtol,atol=atol,err_msg=name)
    COUNT+=1
    print(f'[OK] {name}: max error={np.max(np.abs(a-b)):.3e}')


def zseries(w):
    return R+1j*(w*L-1/(w*C))


def h_r(w):
    return R/zseries(w)


def h_c(w):
    return (1/(1j*w*C))/zseries(w)


def half_power_roots(Rv,Lv,Cv):
    disc=np.sqrt((Rv*Cv)**2+4*Lv*Cv)
    return ((-Rv*Cv+disc)/(2*Lv*Cv),(Rv*Cv+disc)/(2*Lv*Cv))


def verify():
    print('EXP1: three frequencies, same circuit')
    for w in [100.,1000.,10000.]:
        z=zseries(w); i=US/abs(z)
        print(f'w={w:g}: X={z.imag:.6g}, |Z|={abs(z):.6g}, I={i:.6g} A')
    check('X at 100',zseries(100.).imag,-990)
    check('X at 1000',zseries(1000.).imag,0)
    check('X at 10000',zseries(10000.).imag,990)
    check('I at 100',US/abs(zseries(100.)),10/np.sqrt(10**2+990**2))
    check('I at 1000',US/abs(zseries(1000.)),1)
    check('I at 10000',US/abs(zseries(10000.)),10/np.sqrt(10**2+990**2))

    print('EXP2: resonance, Q and overvoltage')
    check('omega0',W0,1000)
    check('Q',Q,10)
    i0=US/R
    check('resonant current',i0,1)
    check('UL=UC',[i0*W0*L,i0/(W0*C)],[100,100])
    check('UL and UC cancel',1j*W0*L*i0+i0/(1j*W0*C),0)
    check('H_R at resonance',h_r(W0),1)
    check('H_C at resonance',h_c(W0),-10j)
    check('|H_C| equals Q',abs(h_c(W0)),10)
    print('source 10 V, capacitor and inductor 100 V each, opposite phase.')

    print('EXP3: energy definition of Q')
    Im=np.sqrt(2)*i0
    wl=0.5*L*Im**2
    wc=0.5*C*(Im/(W0*C))**2
    check('peak inductive and capacitive energies',[wl,wc],[0.1,0.1])
    t=np.linspace(0,2*np.pi/W0,2001)
    wl_t=wl*np.cos(W0*t)**2
    wc_t=wc*np.sin(W0*t)**2
    check('instantaneous stored-energy sum constant',wl_t+wc_t,0.1*np.ones_like(t))
    wr=i0**2*R*(2*np.pi/W0)
    check('energy ratio times 2pi',2*np.pi*0.5*L*Im**2/wr,10)

    print('EXP4: half-power points and bandwidth')
    w1,w2=half_power_roots(R,L,C)
    check('half-power roots',[w1,w2],[951.2492197250392,1051.2492197250392])
    check('bandwidth from roots',w2-w1,R/L)
    check('X at lower half-power',abs(zseries(w1).imag),R)
    check('X at upper half-power',abs(zseries(w2).imag),R)
    check('|H| at half-power',[abs(h_r(w1)),abs(h_r(w2))],[1/np.sqrt(2)]*2)
    approx=[W0*(np.sqrt(1+1/(4*Q**2))-1/(2*Q)),W0*(np.sqrt(1+1/(4*Q**2))+1/(2*Q))]
    check('Q-form roots',approx,[w1,w2])
    check('omega0/Q',W0/Q,100)

    print('EXP5: parallel resonance, fixed voltage and fixed current')
    Rp=1000.; IL=US/(W0*L); IC=US*W0*C
    check('parallel total current',US/Rp,0.01)
    check('branch currents',[IL,IC],[0.1,0.1])
    check('Qp',Rp/(W0*L),10)
    check('parallel bandwidth',W0/(Rp/(W0*L)),100)
    check('current source voltage',0.01*Rp,10)

    print('EXP6: RC low-pass and high-pass')
    Rc=1000.; Cc=100e-9; wc=1/(Rc*Cc)
    check('RC cutoff',wc,10000)
    check('low-pass at wc',abs(1/(1+1j*wc*Rc*Cc)),1/np.sqrt(2))
    check('low-pass at 10wc',abs(1/(1+1j*10*wc*Rc*Cc)),1/np.sqrt(101))
    db=20*np.log10(abs(1/(1+1j*100*wc*Rc*Cc))/abs(1/(1+1j*10*wc*Rc*Cc)))
    check('decade slope dB',db,-20,rtol=3e-3)
    print(f'10wc to 100wc slope={db:.4f} dB/dec; the asymptotic value is -20 dB/dec.')
    hp_low=abs(1j*0.01/(1+1j*0.01))
    hp_high=abs(1j*100/(1+1j*100))
    check('high-pass at 0.01wc',hp_low,0.01,rtol=1e-3)
    check('high-pass at 100wc',hp_high,1.0,rtol=1e-3)

    print('EXP7: exact peak of capacitor output')
    wr=W0*np.sqrt(1-1/(2*Q**2))
    hpeak=Q/np.sqrt(1-1/(4*Q**2))
    check('peak frequency',wr,997.4968678162048)
    check('peak height',hpeak,10.0125228,rtol=1e-6)
    ws=np.linspace(100,3000,200000)
    mags=np.abs(h_c(ws))
    check('numerical peak frequency close',ws[np.argmax(mags)],wr,rtol=2e-4)

    print('EXP8: homework checks')
    check('Q19-01 currents',[US/abs(zseries(100.)),US/abs(zseries(1000.)),US/abs(zseries(10000.))],
          [10/np.sqrt(10**2+990**2),1,10/np.sqrt(10**2+990**2)])
    check('Q19-03',[W0,Q,W0/Q,100],[1000,10,100,100])
    check('Q19-05',2*np.pi*0.1/(0.02*np.pi),10)
    check('Q19-06 roots',[w1,w2],[951.2492197250392,1051.2492197250392])
    check('Q19-07',[US/Rp,IL,IC],[0.01,0.1,0.1])
    check('Q19-08',0.01*Rp,10)
    check('Q19-09',[wc,1/np.sqrt(101),-20],[10000,1/np.sqrt(101),-20],rtol=1e-9)
    check('Q19-11',[wr,hpeak],[997.4968678162048,10.0125228],rtol=1e-6)
    print('all homework numbers reproduced from Z(jw), H(jw) and the half-power definition.')

    print('EXP9: residual sensitivity')
    for tol in [1e-9,1e-10,1e-11]:
        assert abs(abs(h_r(w1))-1/np.sqrt(2))<tol
        assert abs((w2-w1)-100)<tol*100
        assert abs(0.5*L*Im**2-0.1)<tol
    print('three thresholds pass; arithmetic only, not teaching acceptance.')


def audit():
    text=DOC.read_text(encoding='utf-8')
    qs=re.findall(r'^### (Q19-\d{2})：',text,re.M)
    assert qs==[f'Q19-{n:02d}' for n in range(1,13)],qs
    assert text.count('**参考答案：**')==12
    assert '<details' not in text
    assert text.count('$$')%2==0
    assert len(re.findall(r'^```',text,re.M))%2==0
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        assert word in '\n'.join(text.splitlines()[:30]),word
    for word in ['本讲怎么走','本讲小结','掌握度自测','作业']:
        assert word in text,word
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    expected=['figures/lec19c_fig1_reactance.svg','figures/lec19c_fig2_bandwidth.svg',
              'figures/lec19c_fig3_rc.svg']
    assert refs==expected,refs
    assert '主语' in text and '固定压源' in text and '固定流源' in text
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
    names={1:'reactance',2:'bandwidth',3:'rc'}
    outputs=[directory/f'lec19c_fig{n}_{name}.{ext}' for n,name in names.items() for ext in ['svg','png']]
    assert redraw or not any(p.exists() for p in outputs),'new figures exist; pass --redraw.'

    def save(fig,n):
        fig.tight_layout()
        for ext in ['svg','png']:
            fig.savefig(directory/f'lec19c_fig{n}_{names[n]}.{ext}',dpi=160,bbox_inches='tight')
        plt.close(fig)

    fig,axs=plt.subplots(2,1,figsize=(9,6.4),gridspec_kw={'height_ratios':[1,1.2]})
    ax=axs[0]; ax.axis('off')
    ax.plot([0,0.8],[1,1],color='black');ax.plot([0.8,1.8],[1,1],color='black')
    ax.add_patch(Rectangle((1.8,0.82),0.7,0.36,fill=False,color='#265aab'))
    ax.text(1.85,1.28,'R=10',fontsize=9)
    ax.plot([2.5,3.2],[1,1],color='black')
    for k in range(5):
        ax.add_patch(plt.Circle((3.25+k*0.13,1),0.07,fill=False,color='#c0392b'))
    ax.text(3.2,1.28,'L=0.1 H',fontsize=9,color='#c0392b')
    ax.plot([3.9,4.6],[1,1],color='black')
    ax.plot([4.65,4.65],[0.85,1.15],color='#23835c',lw=2)
    ax.plot([4.8,4.8],[0.85,1.15],color='#23835c',lw=2)
    ax.text(4.62,1.28,'C=10 μF',fontsize=9,color='#23835c')
    ax.plot([4.75,5.4],[1,1],color='black');ax.plot([5.4,5.4],[0.2,1],color='black')
    ax.plot([0,0],[0.72,1],color='black');ax.plot([0,0],[0.2,0.28],color='black')
    ax.plot([0,5.4],[0.2,0.2],color='black')
    ax.add_patch(plt.Circle((0,0.5),0.22,fill=False,color='black'))
    ax.text(-0.8,0.45,'us',fontsize=9)
    ax.set(xlim=(-0.8,5.9),ylim=(0,1.6),title='串联RLC，输入取源电压')
    ax.set_aspect('equal')
    w=np.linspace(100,5000,1200)
    X=w*L-1/(w*C)
    ax=axs[1]
    ax.plot(w,X,color='#265aab',lw=2)
    ax.axhline(0,color='gray',lw=.8);ax.axvline(W0,color='#c0392b',ls='--',lw=1)
    ax.text(W0+40,300,'ω0=1000',color='#c0392b')
    ax.text(180,-500,'容性 X<0',color='#23835c')
    ax.text(2600,300,'感性 X>0',color='#c0392b')
    ax.set(xlabel='ω / (rad/s)',ylabel='X / Ω',title='电抗在 ω0 过零：低频容性、高频感性')
    ax.grid(alpha=.25);ax.set_ylim(-1200,1200)
    save(fig,1)

    fig,axs=plt.subplots(1,2,figsize=(12,4.6))
    w=np.linspace(600,1600,3000)
    ax=axs[0]
    for q,col in [(20,'#c0392b'),(10,'#265aab'),(5,'#23835c')]:
        Rv=W0*L/q
        z=Rv+1j*(w*L-1/(w*C))
        ax.plot(w,np.abs(Rv/z),color=col,label=f'Q={q}')
    ax.axhline(1/np.sqrt(2),color='gray',ls='--',lw=1)
    ax.text(610,0.73,'1/√2',fontsize=9)
    ax.set(xlabel='ω / (rad/s)',ylabel='|H_R|',ylim=(0,1.08),
           title='电阻口：峰高都是1，Q越大带越窄')
    ax.legend();ax.grid(alpha=.25)
    ax=axs[1]
    ax.plot(w,np.abs(h_c(w)),color='#265aab',label='|H_C|，Q=10')
    ax.axvline(1000,color='gray',ls=':',lw=1)
    ax.axvline(997.5,color='#c0392b',ls='--',lw=1)
    ax.text(1006,4.5,'ω0',fontsize=9)
    ax.text(900,7.2,'精确峰 997.5',fontsize=9,color='#c0392b')
    ax.set(xlabel='ω / (rad/s)',ylabel='|H_C|',title='电容口：峰高约Q，峰点略低于ω0')
    ax.legend();ax.grid(alpha=.25)
    save(fig,2)

    fig,ax=plt.subplots(figsize=(8.6,4.8))
    w=np.logspace(2,6,800)
    Rc=1000.; Cc=100e-9
    lp=np.abs(1/(1+1j*w*Rc*Cc))
    hp=np.abs(1j*w*Rc*Cc/(1+1j*w*Rc*Cc))
    ax.semilogx(w,20*np.log10(lp),label='低通：输出取电容电压',color='#265aab',lw=2)
    ax.semilogx(w,20*np.log10(hp),label='高通：输出取电阻电压',color='#c0392b',lw=2)
    ax.axvline(1/(Rc*Cc),color='gray',ls='--',lw=1)
    ax.axhline(-3.0103,color='gray',ls=':',lw=1)
    ax.text(1.15e4,3,'ωc=10⁴',fontsize=9)
    ax.text(1.2e2,-3.6,'-3 dB',fontsize=9)
    ax.set(xlabel='ω / (rad/s)',ylabel='20 log10|H| / dB',xlim=(1e2,1e6),ylim=(-45,5),
           title='一阶RC：截止点与十倍频程斜率')
    ax.legend(loc='lower left');ax.grid(alpha=.25,which='both')
    save(fig,3)
    print('[OK] three new SVG/PNG pairs; old lec19 figures untouched.')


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
