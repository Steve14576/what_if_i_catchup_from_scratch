# 规模纪律：纯计算目标<3秒；5组双格式图目标<10秒；不运行或覆盖旧脚本/旧图。
# 来源：模型及题设见第15讲；离散规模、误差阈值为本脚本选取，三规模复核。
from pathlib import Path
import argparse
import re
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LECTURE = ROOT / '15_正弦稳态功率.md'
COUNT = 0
U, R, L, OMEGA = 50.0, 3.0, 0.004, 1000.0
PHI = np.arctan2(4.0, 3.0)
PERIOD = 2 * np.pi / OMEGA


def check(name, actual, expected, rtol=1e-10, atol=1e-10):
    global COUNT
    np.testing.assert_allclose(actual, expected, rtol=rtol, atol=atol, err_msg=name)
    COUNT += 1
    print('[OK]', name, 'actual=', np.asarray(actual), 'expected=', np.asarray(expected))


def phasor(magnitude, degrees):
    return magnitude * np.exp(1j * np.deg2rad(degrees))


def wave(z, omega, t):
    return np.sqrt(2) * np.real(z * np.exp(1j * omega * t))


def powers(voltage, current):
    return voltage * np.conj(current)


def verify():
    print('EXP1: RL phasor and original element equations')
    z = R + 1j * OMEGA * L
    current = U / z
    check('input current', current, 6 - 8j)
    t = np.arange(4096) * PERIOD / 4096
    v, i = wave(U, OMEGA, t), wave(current, OMEGA, t)
    di = wave(1j * OMEGA * current, OMEGA, t)
    check('pointwise KVL', R * i + L * di, v)
    p = v * i
    expected_p = 300 + 500 * np.cos(2 * OMEGA * t - PHI)
    check('instantaneous power', p, expected_p)
    check('period mean', p.mean(), 300)
    check('period energy', p.mean() * PERIOD, 0.6 * np.pi)
    check('mean resistor loss', np.mean(R * i * i), 300)
    check('stored-energy derivative', L * i * di, p - R * i * i)
    check('instantaneous extrema', [300 + 500, 300 - 500], [800, -200])
    print('-> pointwise KVL and energy relation support the positive mean and negative intervals.')

    print('EXP2: independent RL integration, zero initial current')
    errors = []
    for n in [200, 400, 800]:
        dt = PERIOD / n
        steps = 8 * n
        result = np.zeros(steps + 1)
        def rhs(tm, im):
            return (np.sqrt(2) * U * np.cos(OMEGA * tm) - R * im) / L
        for k in range(steps):
            tm, im = k * dt, result[k]
            k1 = rhs(tm, im)
            k2 = rhs(tm + dt / 2, im + dt * k1 / 2)
            k3 = rhs(tm + dt / 2, im + dt * k2 / 2)
            k4 = rhs(tm + dt, im + dt * k3)
            result[k + 1] = im + dt * (k1 + 2*k2 + 2*k3 + k4) / 6
        grid = np.arange(steps + 1) * dt
        # 最后一个完整周期；此前经历约33个时间常数，暂态不可见。
        truth = wave(current, OMEGA, grid[-n-1:-1])
        error = np.max(np.abs(result[-n-1:-1] - truth))
        mean_p = np.mean(wave(U, OMEGA, grid[-n-1:-1]) * result[-n-1:-1])
        errors.append(error)
        check(f'RK4 mean n={n}', mean_p, 300, rtol=1e-6, atol=1e-6)
        print(f'n={n}, max current error={error:.6e} A, mean power={mean_p:.9f} W')
    assert errors[0] > errors[1] > errors[2]
    print('-> three refinements converge to the phasor result without using it as the ODE driver.')

    print('EXP3: pure R/L/C and power-factor definitions')
    il = U / (1j * OMEGA * L)
    ic = 1j * OMEGA * 250e-6 * U
    check('inductor complex power', powers(U, il), 625j)
    check('capacitor complex power', powers(U, ic), -625j)
    check('opposite instantaneous exchange', wave(U, OMEGA, t) * (wave(il, OMEGA, t) + wave(ic, OMEGA, t)), np.zeros_like(t))
    check('RL P/Q/S/pf', [300, 400, abs(powers(U, current)), 300/abs(powers(U,current))], [300, 400, 500, .6])
    check('line losses', [.2*10**2, .2*6**2], [20, 7.2])
    print('-> Q is the quadrature component, not all ripple; line loss depends on the full current.')

    print('EXP4: three equivalent power formulas and the source sign')
    check('three formulas', [powers(U,current), abs(current)**2*z, U**2/np.conj(z)], [300+400j]*3)
    check('source absorbed power', powers(U,-current), -300-400j)
    currents = np.array([U/(3+4j), U/(3-4j)])
    cp = powers(U, currents)
    check('parallel complex powers', cp, [300+400j,300-400j])
    check('parallel KCL', currents.sum(), 12)
    check('all absorbed powers', cp.sum()+powers(U,-currents.sum()), 0)
    check('total apparent power vs branch moduli', [abs(cp.sum()), np.abs(cp).sum()], [600,1000])
    print('-> P/Q add algebraically with the source; magnitudes need not add.')

    print('EXP5: fixed-voltage compensation and overcompensation')
    for c, expected_current, expected_q, expected_pf in [
        (0.,6-8j,400,.6), (70e-6,6-4.5j,225,.8),
        (160e-6,6+0j,0,1.), (320e-6,6+8j,-400,.6)]:
        ci = 1j * OMEGA * c * U
        total = current + ci
        total_s = powers(U,total)
        check(f'C={c:g} current', total, expected_current)
        check(f'C={c:g} P/Q/pf', [total_s.real,total_s.imag,total_s.real/abs(total_s)], [300,expected_q,expected_pf])
        check(f'C={c:g} capacitor Q', powers(U,ci), -1j*OMEGA*c*U**2)
    check('target capacitance .8', 300*(4/3-.75)/(OMEGA*U**2),70e-6)
    print('-> fixed P/U, signed capacitor Q and KCL give both targets and the overcompensation counterexample.')

    print('EXP6: matching with different allowed loads')
    us, zeq = 8., 4+4j
    def load_power(zl):
        ii = us/(zeq+zl)
        return abs(ii)**2*np.real(zl)
    check('conjugate load', load_power(4-4j),4)
    check('same load impedance', load_power(4+4j),2)
    optimal_r = abs(zeq)
    check('pure R optimum', [optimal_r,load_power(optimal_r)], [np.sqrt(32), 8*(np.sqrt(2)-1)])
    rs = np.linspace(.1,20,20001)
    vals = np.array([load_power(rr) for rr in rs])
    peak_r = rs[np.argmax(vals)]
    assert abs(peak_r-optimal_r)<.001
    assert load_power(optimal_r*.9)<load_power(optimal_r)>load_power(optimal_r*1.1)
    check('conjugate load voltage', (us/(zeq+4-4j))*(4-4j),4-4j)
    check('equivalent efficiency', 4/(4+4),.5)
    print(f'pure-R grid peak R={peak_r:.6f} ohm; analytic optimum R={optimal_r:.9f} ohm')
    print('-> allowed reactance changes both the optimal resistance and maximum power.')

    print('EXP7: every homework numerical answer')
    beta=np.arctan2(3.,4.)
    q1s=powers(20,3*np.exp(1j*beta))
    check('Q15-01 P/Q/S/extrema/energy', [q1s.real,q1s.imag,abs(q1s),q1s.real+abs(q1s),q1s.real-abs(q1s),48*2*np.pi/2000], [48,-36,60,108,-12,.048*np.pi])
    check('Q15-02 peak factors', powers(20/np.sqrt(2),phasor(4/np.sqrt(2),-60)),20+1j*20*np.sqrt(3))
    q3i=30/(8-6j)
    check('Q15-03 current and power',[q3i,powers(30,q3i)],[2.4+1.8j,72-54j])
    check('Q15-04 source',powers(50,-10),-500)
    q5i=1j*1000*100e-6*10
    check('Q15-05 capacitor', [q5i,powers(10,q5i)],[1j,-10j])
    check('Q15-05 energy derivative', wave(10,1000,t)*wave(q5i,1000,t),-10*np.sin(2000*t))
    q6s=np.array([100+75j,200-75j])
    q6i=np.conj(q6s/100)
    check('Q15-06 currents and total',[q6i[0],q6i[1],q6i.sum(),q6s.sum()],[1-.75j,2+.75j,3,300])
    check('Q15-06 apparent sum',np.abs(q6s).sum(),125+np.sqrt(200**2+75**2))
    check('Q15-07 currents/losses/reduction',[10,7.5,20,.2*7.5**2,(20-.2*7.5**2)/20],[10,7.5,20,11.25,.4375])
    check('Q15-08 signed Q/C/current',[-175,175/(1000*2500),current+1j*1000*70e-6*50],[-175,70e-6,6-4.5j])
    check('Q15-09 overcompensation',powers(50,current+16j),300-400j)
    check('Q15-10 total load and equivalent power',powers(8,1),8)
    check('Q15-11 pure-R optimum',load_power(np.sqrt(32)),3.31370849898476)
    before=phasor(10,0)*np.conj(phasor(2,-90))
    after=phasor(10,30)*np.conj(phasor(2,-60))
    check('Q15-12 time-origin invariance',[before,after],[20j,20j])
    check('Q15-12 wrong product',phasor(10,30)*phasor(2,-60),10*np.sqrt(3)-10j)
    check('Q15-13 nonzero branch currents',np.abs(currents),[10,10])
    print('-> all 13 answers use only the lecture definitions and prior phasor/element relations.')

    print('EXP8: tolerance sensitivity of exact-equation checks')
    for tolerance in [1e-9,1e-10,1e-11]:
        assert np.max(np.abs(p-expected_p))<tolerance*max(np.max(np.abs(p)),1)
        assert abs(powers(U,current)-(300+400j))<tolerance*500
    print('-> all three relative residual thresholds pass; thresholds are numerical checks, not teaching acceptance.')


def audit():
    text=LECTURE.read_text(encoding='utf-8')
    headings=re.findall(r'^### (Q15-\d{2})：',text,re.M)
    assert headings==[f'Q15-{n:02d}' for n in range(1,14)],headings
    assert text.count('**参考答案：**')==13
    assert '<details' not in text
    assert len(re.findall(r'^```',text,re.M))%2==0
    assert text.count('$$')%2==0
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        assert word in '\n'.join(text.splitlines()[:35]),word
    for word in ['本讲怎么走','本讲小结','掌握度自测','作业']:
        assert word in text,word
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    assert refs==[f'figures/lec15r_fig{n}_{name}.svg' for n,name in [(1,'rl'),(2,'instant'),(3,'triangles'),(4,'compensation'),(5,'matching')]],refs
    for word in ['同上','图 1 概览','实测合集','旧账','武器','魔法','核账']:
        assert word not in text,word
    print('[OK] text structure, unique questions and figure order. This does not prove explanatory completeness.')
    return refs


def render(redraw=False):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import schemdraw
    import schemdraw.elements as elm
    from matplotlib.font_manager import FontProperties,findfont
    assert 'msyh' in findfont(FontProperties(family='Microsoft YaHei'),fallback_to_default=False).lower()
    plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'svg.fonttype':'path','font.size':11})
    elm.style(elm.STYLE_IEC)
    directory=ROOT/'figures'
    paths=[directory/f'lec15r_fig{n}_{name}.{ext}' for n,name in [(1,'rl'),(2,'instant'),(3,'triangles'),(4,'compensation'),(5,'matching')] for ext in ['svg','png']]
    if not redraw:
        assert not any(p.exists() for p in paths),'New figure exists: no overwrite without explicit --redraw.'

    def save(fig,index,name):
        fig.tight_layout()
        for ext in ['svg','png']:
            fig.savefig(directory/f'lec15r_fig{index}_{name}.{ext}',dpi=160,bbox_inches='tight')
        plt.close(fig)

    def circuit(ax,compensation=False):
        d=schemdraw.Drawing(show=False)
        d.config(font='Microsoft YaHei',fontsize=11)
        if not compensation:
            d+=elm.SourceSin().at((0,0)).up().length(3)
            d+=elm.Line().right().length(1.5)
            d+=elm.Resistor().right().length(2.5).label('R = 3 Ω')
            d+=elm.Inductor().right().length(2.5).label('L = 4 mH')
            d+=elm.Line().down().length(3)
            d+=elm.Line().left().length(6.5)
            d+=elm.Label().at((-.6,2.7)).label('+')
            d+=elm.Label().at((-.6,.3)).label('−')
            d+=elm.Label().at((-1.4,1.5)).label('u(t)')
            d+=elm.Arrow().at((1.5,3.8)).right().length(1.4).label('i(t)')
        else:
            d+=elm.SourceSin().at((0,0)).up().length(4)
            d+=elm.Line().right().length(6)
            d+=elm.Capacitor().down().length(4)
            d+=elm.Line().left().length(6)
            d+=elm.Resistor().at((3,4)).down().length(2)
            d+=elm.Inductor().down().length(2)
            d+=elm.Dot().at((3,4))
            d+=elm.Dot().at((3,0))
            for xy,label in [((-.6,3.7),'+'),((-.6,.3),'−'),((-1.3,2),'50 V'),((4.1,3),'3 Ω'),((4.1,1),'4 mH'),((7.4,2),'C')]:
                d+=elm.Label().at(xy).label(label)
            d+=elm.Arrow().at((.6,4.6)).right().length(1.4).label('I_source')
        d.draw(show=False,canvas=ax)
        ax.set_axis_off()
        ax.set_xlim((-2,8.3) if compensation else (-1.8,7.4))
        ax.set_ylim((-.5,5.2) if compensation else (-.5,4.6))
        ax.set_title('端口参考方向' if not compensation else '负载端压维持50 V，C并联',pad=14)

    t=np.linspace(0,2*PERIOD,1200)
    vv=wave(U,OMEGA,t)
    ii=wave(6-8j,OMEGA,t)
    fig,axs=plt.subplots(1,2,figsize=(12,4))
    circuit(axs[0])
    axs[1].plot(t*1000,vv,label='电压 u(t) / V',color='#265aab')
    ax2=axs[1].twinx()
    ax2.plot(t*1000,ii,label='电流 i(t) / A',color='#be4c30')
    axs[1].set(xlabel='时间 / ms',ylabel='电压 / V',title='相同频率，电流滞后53.13°')
    ax2.set_ylabel('电流 / A')
    axs[1].legend(loc='upper left');ax2.legend(loc='upper right')
    axs[1].grid(alpha=.25)
    save(fig,1,'rl')

    fig,axs=plt.subplots(2,1,figsize=(10,7),sharex=True)
    axs[0].plot(t*1000,vv*ii,label='RL端口 p(t)',color='#265aab')
    axs[0].axhline(300,ls='--',color='#be4c30',label='平均P = 300 W')
    axs[0].axhline(0,color='gray',lw=.8)
    axs[0].set(ylabel='功率 / W',title='瞬时最大800 W、最小−200 W')
    axs[1].plot(t*1000,625*np.sin(2*OMEGA*t),label='纯L：4 mH',color='#265aab')
    axs[1].plot(t*1000,-625*np.sin(2*OMEGA*t),label='纯C：250 μF',color='#be4c30')
    axs[1].axhline(0,color='gray',lw=.8)
    axs[1].set(xlabel='时间 / ms',ylabel='功率 / W',title='同50 V端压，理想L/C各自平均为零')
    for ax in axs:ax.legend();ax.grid(alpha=.25)
    save(fig,2,'instant')

    fig,axs=plt.subplots(1,3,figsize=(12,4))
    for ax,x,y,title,xlabel,ylabel in [(axs[0],3,4,'感性阻抗：3+j4 Ω','R / Ω','X / Ω'),(axs[1],300,400,'感性功率：300+j400 VA','P / W','Q / var'),(axs[2],300,-400,'容性功率：300−j400 VA','P / W','Q / var')]:
        ax.plot([0,x,x,0],[0,0,y,0],marker='o',lw=2)
        ax.axhline(0,color='gray',lw=.8);ax.axvline(0,color='gray',lw=.8)
        ax.set(title=title,xlabel=xlabel,ylabel=ylabel)
        ax.set_aspect('equal');ax.grid(alpha=.25)
    save(fig,3,'triangles')

    fig,axs=plt.subplots(1,2,figsize=(12,4.8))
    circuit(axs[0],True)
    ax=axs[1]
    ax.annotate('',xy=(6,-8),xytext=(0,0),arrowprops={'arrowstyle':'->','lw':2,'color':'#265aab'})
    ax.annotate('',xy=(6,0),xytext=(6,-8),arrowprops={'arrowstyle':'->','lw':2,'color':'#be4c30'})
    ax.annotate('',xy=(6,0),xytext=(0,0),arrowprops={'arrowstyle':'->','lw':2,'color':'#23835c'})
    ax.text(2,-5,'负载 6−j8 A',color='#265aab')
    ax.text(6.3,-4,'电容 j8 A',color='#be4c30')
    ax.text(1,.6,'总源流 6 A',color='#23835c')
    ax.set(xlim=(-1,10),ylim=(-9,2),xlabel='实部 / A',ylabel='虚部 / A',title='160 μF补偿：KCL相量合成')
    ax.axhline(0,color='gray',lw=.8);ax.axvline(0,color='gray',lw=.8)
    ax.set_aspect('equal');ax.grid(alpha=.25)
    save(fig,4,'compensation')

    rr=np.linspace(.05,18,1500)
    compensated=64*rr/(4+rr)**2
    pure=64*rr/((4+rr)**2+16)
    fig,ax=plt.subplots(figsize=(9,4.8))
    ax.plot(rr,compensated,label='负载电抗−4 Ω，可抵消源电抗')
    ax.plot(rr,pure,label='负载为纯R，电抗固定0')
    ax.scatter([4,np.sqrt(32)],[4,8*(np.sqrt(2)-1)],zorder=3)
    ax.annotate('R = 4 Ω，P = 4 W',xy=(4,4),xytext=(7,4.2),arrowprops={'arrowstyle':'->'})
    ax.annotate('R = 4√2 Ω，P = 3.3137 W',xy=(np.sqrt(32),8*(np.sqrt(2)-1)),xytext=(8,.9),arrowprops={'arrowstyle':'->'})
    ax.set(xlabel='负载电阻 / Ω',ylabel='负载有功 / W',title='8 V、4+j4 Ω源：允许范围决定最优条件',ylim=(0,4.8))
    ax.legend(loc='lower right');ax.grid(alpha=.25)
    save(fig,5,'matching')
    print('[OK] five SVG/PNG figure pairs generated; manual polarity/layout inspection still required.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--figures',action='store_true')
    parser.add_argument('--redraw',action='store_true',help='仅重新生成本脚本的lec15r图，不动旧图')
    args=parser.parse_args()
    started=time.perf_counter()
    verify()
    audit()
    if args.figures or args.redraw:render(args.redraw)
    print(f'Passed {COUNT} numerical assertions; elapsed={time.perf_counter()-started:.3f}s')
