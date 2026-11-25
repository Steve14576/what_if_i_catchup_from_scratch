# 规模纪律：纯计算目标<3秒，3组新双格式图目标<8秒；只读复用旧图，不重跑旧绘图。
# 来源：第15讲题设和元件/KCL方程；数值离散和残差阈值为脚本选取，并作三规模检验。
from pathlib import Path
import argparse
import re
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / '15_正弦稳态功率.md'
U, R, L, OMEGA = 50., 3., .004, 1000.
T = 2*np.pi/OMEGA
PHI = np.arctan2(4.,3.)
COUNT = 0


def check(name, actual, expected, rtol=1e-10, atol=1e-10):
    global COUNT
    a,b = np.asarray(actual),np.asarray(expected)
    np.testing.assert_allclose(a,b,rtol=rtol,atol=atol,err_msg=name)
    COUNT += 1
    print(f'[OK] {name}: max error={np.max(np.abs(a-b)):.3e}')


def wave(z,t,omega=OMEGA):
    return np.sqrt(2)*np.real(z*np.exp(1j*omega*t))


def cp(v,i):
    return v*np.conj(i)


def verify():
    print('EXP1: one physical RL loop, not three unrelated power examples')
    current=U/(R+1j*OMEGA*L)
    grid=np.arange(4096)*T/4096
    v,i=wave(U,grid),wave(current,grid)
    di=wave(1j*OMEGA*current,grid)
    p=v*i
    pr=R*i*i
    pl=L*i*di
    check('RL current',current,6-8j)
    check('original KVL',R*i+L*di,v)
    check('total power equals R loss plus energy rate',p,pr+pl)
    check('instantaneous formula',p,300+500*np.cos(2*OMEGA*grid-PHI))
    check('mean and energy',[p.mean(),p.mean()*T],[300,.6*np.pi])
    check('mean R and L powers',[pr.mean(),pl.mean()],[300,0])
    samples=np.array([0,np.pi/4,3*np.pi/4,np.pi])/OMEGA
    check('four instantaneous powers',wave(U,samples)*wave(current,samples),[600,700,-100,600])
    tm=3*T/8
    im,vm=wave(current,tm),wave(U,tm)
    check('negative interval physical values',[vm,im,vm*im,R*im**2,(vm-R*im)*im],[-50,2,-100,12,-112])
    check('source receives returned energy',-vm*im,100)
    print('at theta=3*pi/4: resistor absorbs 12 W; inductor releases 112 W; source absorbs 100 W.')
    print('mean power=300 W; each-period energy=',p.mean()*T,'J')

    print('EXP2: the missing current information and two different decompositions')
    ip=np.sqrt(2)*6*np.cos(OMEGA*grid)
    iq=np.sqrt(2)*8*np.sin(OMEGA*grid)
    check('one current decomposed into two waves',i,ip+iq)
    check('orthogonal current cross term',np.mean(ip*iq),0)
    check('component RMS and total RMS',[np.sqrt(np.mean(ip**2)),np.sqrt(np.mean(iq**2)),np.sqrt(np.mean(i**2))],[6,8,10])
    check('component mean powers',[np.mean(v*ip),np.mean(v*iq)],[300,0])
    assert np.max(np.abs(pr-v*ip))>100
    assert np.max(np.abs(pl-v*iq))>100
    print('wave-component powers are not the individual R/L physical powers, although their sums agree.')
    rp=U**2/300
    pure_current=U/rp
    check('same average power with a pure resistor',[rp,pure_current,pure_current**2*rp],[25/3,6,300])
    check('line heating at equal P/U',[.2*6**2,.2*10**2],[7.2,20])
    check('P Q S power factor',[cp(U,current).real,cp(U,current).imag,abs(cp(U,current)),cp(U,current).real/abs(cp(U,current))],[300,400,500,.6])
    print('same 300 W and 50 V: pure-R current 6 A versus RL current 10 A; quadrature coefficient 8 A.')

    print('EXP3: arbitrary phases, time-domain averages, and conjugate formula')
    for k,(psiu,phi) in enumerate([(0,0),(.4,PHI),(-1.2,-PHI),(.7,np.pi/2),(.2,-np.pi/2),(1.4,np.pi)]):
        vv=17*np.exp(1j*psiu)
        ii=2.3*np.exp(1j*(psiu-phi))
        vt,it=wave(vv,grid),wave(ii,grid)
        theta=OMEGA*grid+psiu
        ipcoef=np.mean(it*np.sqrt(2)*np.cos(theta))
        iqcoef=np.mean(it*np.sqrt(2)*np.sin(theta))
        s=cp(vv,ii)
        check(f'phase {k} mean P',np.mean(vt*it),s.real)
        check(f'phase {k} quadrature Q',17*iqcoef,s.imag)
        check(f'phase {k} in-phase coefficient',17*ipcoef,s.real)
        check(f'phase {k} power triangle',s.real**2+s.imag**2,abs(s)**2)
    z=3+4j
    check('three power algorithms',[cp(U,current),abs(current)**2*z,U**2/np.conj(z)],[300+400j]*3)
    ci=1j*1000*100e-6*10
    check('pure capacitor complex power',cp(10,ci),-10j)
    cg=grid
    cv,cir=wave(10,cg),wave(ci,cg)
    check('capacitor energy rate equals ui',cv*cir,-10*np.sin(2000*cg))
    currents=np.array([50/(3+4j),50/(3-4j)])
    sp=cp(50,currents)
    check('parallel KCL',currents.sum(),12)
    check('absorbed source and loads sum',sp.sum()+cp(50,-currents.sum()),0)
    check('apparent power order',[abs(sp.sum()),np.abs(sp).sum()],[600,1000])
    print('complex power keeps phase difference, not phase sum; it is not a rotating phasor.')

    print('EXP4: fixed load voltage compensation and finite-line counterexample')
    for c,expected in [(0,6-8j),(70e-6,6-4.5j),(160e-6,6+0j),(320e-6,6+8j)]:
        isource=current+1j*OMEGA*c*U
        check(f'C={c:g} KCL source current',isource,expected)
        check(f'C={c:g} load unchanged',cp(U,current),300+400j)
        check(f'C={c:g} capacitor signed Q',cp(U,1j*OMEGA*c*U),-1j*OMEGA*c*U**2)
        print(f'C={c*1e6:g} uF: source current={isource}, magnitude={abs(isource):.9f} A')
    check('target capacitance .8',300*(4/3-.75)/(1000*2500),70e-6)
    y=1/(3+4j)
    before=50/(1+.2*y)
    after=50/(1+.2*(y+1j*.16))
    check('finite-line KVL before',before+.2*before*y,50)
    check('finite-line KVL after',after+.2*after*(y+1j*.16),50)
    check('fixed-source after voltage/current',[after,after*(y+1j*.16)],[48.828125,5.859375])
    assert abs(before-after)>1
    pb,pa=abs(before*y)**2*3,abs(after*y)**2*3
    assert abs(pb-pa)>.01
    print('fixed source 50 V: load voltage before=',before,'after=',after)
    print('load average powers before/after=',pb,pa,'W; not an exactly fixed-load-voltage comparison.')

    print('EXP5: allowed-load range determines matching')
    def lp(zload):
        ii=8/(4+4j+zload)
        return abs(ii)**2*np.real(zload)
    check('conjugate vs same impedance',[lp(4-4j),lp(4+4j)],[4,2])
    check('pure R optimum',[np.sqrt(32),lp(np.sqrt(32))],[5.656854249492381,3.313708498984762])
    for rstar,xload in [(4,-4),(np.sqrt(32),0)]:
        assert lp(rstar+1j*xload)>lp(.95*rstar+1j*xload)
        assert lp(rstar+1j*xload)>lp(1.05*rstar+1j*xload)
    check('matched load voltage',1*(4-4j),4-4j)
    check('equivalent efficiency',4/(4+4),.5)

    print('EXP6: numerical checks for all homework answers')
    check('Q15-01 mean and energy',[p.mean(),p.mean()*T],[300,.6*np.pi])
    check('Q15-02 physical power balance',12-112+100,0)
    check('Q15-03 P components/current',[np.mean(v*ip),np.mean(v*iq),np.sqrt(np.mean(i*i))],[300,0,10])
    q4=cp(20/np.sqrt(2),(4/np.sqrt(2))*np.exp(-1j*np.pi/3))
    check('Q15-04 peak-value conversion',q4,20+1j*20*np.sqrt(3))
    check('Q15-05 leading load',cp(30,30/(8-6j)),72-54j)
    check('Q15-06 pure C',cp(10,ci),-10j)
    q7=np.array([100+75j,200-75j])
    qi=np.conj(q7/100)
    check('Q15-07 currents/power',[qi[0],qi[1],qi.sum(),q7.sum()],[1-.75j,2+.75j,3,300])
    check('Q15-07 apparent sum',np.abs(q7).sum(),338.6000936329383)
    check('Q15-08 source/load distinction',[current+3.5j,current],[6-4.5j,6-8j])
    check('Q15-09 losses',[.2*abs(current)**2,.2*6**2,.2*abs(6+8j)**2],[20,7.2,20])
    check('Q15-10 match powers',[lp(4-4j),lp(np.sqrt(32))],[4,3.313708498984762])
    v0,i0=10+0j,-2j
    rotated_v,rotated_i=v0*np.exp(1j*np.pi/6),i0*np.exp(1j*np.pi/6)
    check('Q15-11 time-origin invariance',[cp(v0,i0),cp(rotated_v,rotated_i)],[20j,20j])
    check('Q15-11 wrong product',rotated_v*rotated_i,10*np.sqrt(3)-10j)
    check('Q15-12 fixed-source voltage',after,48.828125)

    print('EXP7: independent RL ODE integration at three step sizes')
    errors=[]
    for n in [200,400,800]:
        dt=T/n
        state=np.zeros(8*n+1)
        def rhs(tm,im):
            return (np.sqrt(2)*50*np.cos(1000*tm)-3*im)/.004
        for k in range(8*n):
            tm,im=k*dt,state[k]
            a=rhs(tm,im)
            b=rhs(tm+dt/2,im+dt*a/2)
            c=rhs(tm+dt/2,im+dt*b/2)
            d=rhs(tm+dt,im+dt*c)
            state[k+1]=im+dt*(a+2*b+2*c+d)/6
        times=np.arange(8*n+1)*dt
        truth=wave(6-8j,times[-n-1:-1])
        err=np.max(np.abs(state[-n-1:-1]-truth))
        errors.append(err)
        power=np.mean(wave(50,times[-n-1:-1])*state[-n-1:-1])
        check(f'RK4 mean {n}',power,300,rtol=1e-6,atol=1e-6)
        print(f'n={n}: max current error={err:.6e} A, mean power={power:.9f} W')
    assert errors[0]>errors[1]>errors[2]
    for tol in [1e-9,1e-10,1e-11]:
        assert np.max(np.abs(p-pr-pl))<tol*max(np.max(np.abs(p)),1)
    print('three refinements agree; numerical convergence checks physics, not the lecture explanation quality.')


def audit():
    text=DOC.read_text(encoding='utf-8')
    qs=re.findall(r'^### (Q15-\d{2})：',text,re.M)
    assert qs==[f'Q15-{n:02d}' for n in range(1,13)],qs
    assert text.count('**参考答案：**')==12
    assert '<details' not in text
    assert text.count('$$')%2==0
    assert len(re.findall(r'^```',text,re.M))%2==0
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        assert word in '\n'.join(text.splitlines()[:30]),word
    assert 'PLAN' not in text
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    expected=['figures/lec15r_fig1_rl.svg','figures/lec15c_fig2_energy_balance.svg','figures/lec15c_fig3_current_power.svg','figures/lec15r_fig4_compensation.svg','figures/lec15c_fig5_matching.svg']
    assert refs==expected,refs
    assert '电阻与电感都流过同一个10 A' in text
    assert r'p_{\text{同相}}' in text and r'p_{\text{正交}}' in text and 'Ri^2' in text
    print('[OK] text delimiters/questions/figure order; manually inspect continuity and explanatory positions.')
    return refs


def render():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import schemdraw
    import schemdraw.elements as elm
    from matplotlib.font_manager import FontProperties,findfont
    assert 'msyh' in findfont(FontProperties(family='Microsoft YaHei'),fallback_to_default=False).lower()
    plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':11,'axes.unicode_minus':False,'svg.fonttype':'path'})
    directory=ROOT/'figures'
    names={2:'energy_balance',3:'current_power',5:'matching'}
    outputs=[directory/f'lec15c_fig{n}_{name}.{ext}' for n,name in names.items() for ext in ['svg','png']]
    assert not any(path.exists() for path in outputs),'This script does not overwrite archived figures.'
    def save(fig,n):
        fig.tight_layout()
        for ext in ['svg','png']:
            fig.savefig(directory/f'lec15c_fig{n}_{names[n]}.{ext}',dpi=160,bbox_inches='tight')
        plt.close(fig)
    times=np.linspace(0,2*T,1400)
    v=wave(50,times);i=wave(6-8j,times);di=wave(1j*OMEGA*(6-8j),times)
    fig,axs=plt.subplots(2,1,figsize=(11,7),sharex=True)
    for data,label,col in [(v*i,'整个RL端口 p=u i','#265aab'),(3*i*i,'电阻发热 3 i²','#c35822'),(.004*i*di,'电感吸收 = 储能变化率','#23835c')]:
        axs[0].plot(times*1000,data,label=label,color=col)
    tm=3*T/8
    axs[0].scatter([tm*1000]*3,[-100,12,-112],s=28,color='black',zorder=5)
    axs[0].axhline(0,color='gray',lw=.8)
    axs[0].set(ylabel='吸收功率 / W',title='同一RL回路：端口可以返能，电阻仍在发热')
    axs[0].legend(loc='upper right')
    axs[1].plot(times*1000,.5*.004*i*i,color='#23835c',label='电感储能 wL=Li²/2')
    axs[1].set(xlabel='时间 / ms',ylabel='储能 / J',title='储能下降时电感功率为负；周期末回到同一状态')
    axs[1].legend()
    for ax in axs:ax.axvline(tm*1000,color='gray',ls=':',lw=.8);ax.grid(alpha=.25)
    save(fig,2)

    fig,axs=plt.subplots(1,2,figsize=(11,4.8))
    def arrow(ax,start,end,col):
        ax.annotate('',xy=end,xytext=start,arrowprops={'arrowstyle':'->','lw':2,'color':col})
    ax=axs[0]
    arrow(ax,(0,0),(6,0),'#c35822');arrow(ax,(6,0),(6,-8),'#23835c');arrow(ax,(0,0),(6,-8),'#265aab')
    ax.text(2,.6,'同相 6 A',color='#c35822')
    ax.text(6.3,-4,'正交 −j8 A',color='#23835c')
    ax.text(1,-5,'总电流模 10 A',color='#265aab')
    ax.set(xlim=(-1,10),ylim=(-9,2),xlabel='电流相量实部 / A',ylabel='电流相量虚部 / A',title='6 A和8 A正交合成，不是6+8')
    ax=axs[1]
    arrow(ax,(0,0),(300,0),'#c35822');arrow(ax,(300,0),(300,400),'#23835c');arrow(ax,(0,0),(300,400),'#265aab')
    ax.text(65,-65,'P = 300 W',color='#c35822')
    ax.text(310,180,'Q = +400 var',color='#23835c')
    ax.text(20,210,'S = 500 VA',color='#265aab')
    ax.set(xlim=(-50,600),ylim=(-100,450),xlabel='有功 P / W',ylabel='无功 Q / var',title='Q的约定：电流滞后为正')
    for ax in axs:ax.axhline(0,color='gray',lw=.8);ax.axvline(0,color='gray',lw=.8);ax.grid(alpha=.25);ax.set_aspect('equal')
    save(fig,3)

    fig,axs=plt.subplots(1,2,figsize=(12,4.8))
    d=schemdraw.Drawing(show=False)
    d.config(font='Microsoft YaHei',fontsize=11)
    elm.style(elm.STYLE_IEC)
    d+=elm.SourceSin().at((0,0)).up().length(3)
    d+=elm.Resistor().right().length(3).label('Z_eq = 4+j4 Ω')
    d+=elm.Resistor().down().length(3)
    d+=elm.Line().left().length(3)
    for xy,label in [((-.5,2.7),'+'),((-.5,.3),'−'),((-1.4,1.5),'U_oc=8 V'),((4.1,1.5),'Z_L')]:
        d+=elm.Label().at(xy).label(label)
    d+=elm.Arrow().at((.8,3.8)).right().length(1.3).label('I')
    d.draw(show=False,canvas=axs[0])
    axs[0].set_axis_off();axs[0].set_xlim(-2,5);axs[0].set_ylim(-.5,4.6)
    axs[0].set_title('指定频率下的源与负载阻抗模型',pad=12)
    rr=np.linspace(.05,18,1600)
    ax=axs[1]
    ax.plot(rr,64*rr/(4+rr)**2,label='XL可取−4 Ω，峰在RL=4 Ω')
    ax.plot(rr,64*rr/((4+rr)**2+16),label='只接纯R，峰在RL=4√2 Ω')
    ax.scatter([4,np.sqrt(32)],[4,3.313708498984762],zorder=5)
    ax.set(xlabel='负载实部 RL / Ω',ylabel='负载平均功率 / W',title='不同候选范围，不同最优负载',ylim=(0,4.5))
    ax.legend(loc='lower right');ax.grid(alpha=.25)
    save(fig,5)
    print('[OK] three new SVG/PNG pairs; existing lec15r figures were not modified.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--figures',action='store_true')
    args=parser.parse_args()
    start=time.perf_counter()
    verify()
    refs=audit()
    if args.figures:
        render()
        assert all((ROOT/p).exists() for p in refs)
    print(f'{COUNT} numerical checks passed; elapsed={time.perf_counter()-start:.3f}s')
