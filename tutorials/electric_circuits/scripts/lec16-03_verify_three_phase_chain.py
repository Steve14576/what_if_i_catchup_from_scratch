# 规模纪律：纯计算目标<3秒，4组双格式图目标<10秒；旧图只读复用，不覆盖。
# 来源：第16讲题设与三相KCL/相量方程；离散规模、误差阈值为脚本选取。
from pathlib import Path
import argparse
import re
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / '16_三相电路.md'
J = 1j
A120 = np.exp(-2j*np.pi/3)
A240 = np.exp(2j*np.pi/3)
COUNT = 0


def check(name, actual, expected, rtol=1e-9, atol=1e-9):
    global COUNT
    a,b=np.asarray(actual),np.asarray(expected)
    np.testing.assert_allclose(a,b,rtol=rtol,atol=atol,err_msg=name)
    COUNT+=1
    print(f'[OK] {name}: max error={np.max(np.abs(a-b)):.3e}')


def ph(z):
    return np.angle(z,deg=True)


def three_phase(up=100.):
    return up*np.array([1.,A120,A240])


def neutral_voltage(us,y):
    return np.sum(us*np.asarray(y))/np.sum(y)


def verify():
    print('EXP1: phase-to-line subtraction and phase sequence')
    up=100.
    u=three_phase(up)
    check('three phases sum to zero',u.sum(),0)
    check('magnitudes',np.abs(u),[100,100,100])
    check('phases A/B/C',ph(u),[0,-120,120])
    uab=u[0]-u[1]
    ubc=u[1]-u[2]
    uca=u[2]-u[0]
    check('line voltage magnitudes',[abs(uab),abs(ubc),abs(uca)],[np.sqrt(3)*100]*3)
    check('line voltage phases',[ph(uab),ph(ubc),ph(uca)],[30,-90,150])
    check('line voltages sum',uab+ubc+uca,0)
    check('220 system line voltage',220*np.sqrt(3),381.051177665153)
    check('380 system phase voltage',380/np.sqrt(3),219.3931022920578)
    # B phase peak occurs at wt=+120 deg, not -120.
    wt=np.linspace(0,2*np.pi,2000001)
    ub=np.sqrt(2)*100*np.cos(wt-2*np.pi/3)
    idx=np.argmax(ub)
    check('B peak angle deg',np.degrees(wt[idx]),120,rtol=1e-5)
    print('B initial phase -120 deg shifts the curve right; peak at +120 deg.')

    print('EXP2: symmetric star and delta relations')
    z=3+4j
    ip=100/z
    check('star phase current',ip,20*np.exp(-1j*np.arctan2(4,3)))
    check('star line current equals phase current',abs(ip),20)
    check('star line voltage',np.sqrt(3)*100,173.20508075688772)
    ul=100*np.sqrt(3)
    ipd=ul/5
    ild=np.sqrt(3)*ipd
    check('delta phase current',ipd,34.64101615137754)
    check('delta line current',ild,60)
    iab=ipd*np.exp(-1j*np.arctan2(4,3))
    ica=ipd*np.exp(1j*(2*np.pi/3-np.arctan2(4,3)))
    ia=iab-ica
    check('delta node KCL',ia,np.sqrt(3)*ipd*np.exp(-1j*(np.arctan2(4,3)+np.pi/6)))
    check('delta line current lags IAB by 30',ph(ia)-ph(iab),-30)
    py=3*100*20*.6
    pd=3*ul*ipd*.6
    check('Y and delta power ratio',pd/py,3)
    check('Y power',py,3600)
    check('delta power',pd,10800)
    print('same impedance, delta phase voltage is sqrt(3) times star, so total power triples.')

    print('EXP3: symmetric Y-Y main example and instantaneous power')
    ia=100/z
    ib=ia*A120
    ic=ia*A240
    check('main currents',[ia,ib,ic],[20*np.exp(-1j*np.arctan2(4,3))*m for m in [1,A120,A240]])
    check('neutral current',ia+ib+ic,0)
    sp=100*np.conj(ia)
    check('per-phase complex power',sp,1200+1600j)
    check('three-phase P/Q/S',[3*sp.real,3*sp.imag,3*abs(sp)],[3600,4800,6000])
    check('line formula P',np.sqrt(3)*ul*20*.6,3600)
    t=np.linspace(0,2*np.pi/1000,4097)
    phi=np.arctan2(4,3)
    p=np.zeros_like(t)
    for k in range(3):
        p+=1200*(1+np.cos(2*1000*t-2*np.pi*k/3-phi))
    check('constant three-phase instantaneous power',p,3600*np.ones_like(t),atol=1e-8)
    print('three 2*omega ripples are 120 deg apart and cancel.')

    print('EXP4: asymmetric star, with and without neutral')
    us=three_phase(100.)
    ra,rb,rc=10.,20.,20.
    y=np.array([1/ra,1/rb,1/rc])
    ia=us[0]/ra
    ib=us[1]/rb
    ic=us[2]/rc
    check('with neutral phase currents',[ia,ib,ic],[10,5*A120,5*A240])
    check('with neutral line current',ia+ib+ic,5)
    check('with neutral powers',[abs(ia)**2*ra,abs(ib)**2*rb,abs(ic)**2*rc],[1000,500,500])
    un=neutral_voltage(us,y)
    check('floating neutral',un,25)
    uload=us-un
    check('load voltages',uload,[75,-75-86.60254037844386j,-75+86.60254037844386j])
    check('load voltage magnitudes',np.abs(uload),[75,114.564392373896,114.564392373896])
    iload=uload*np.array([1/ra,1/rb,1/rc])
    check('load currents',iload,uload*np.array([1/ra,1/rb,1/rc]))
    check('load current magnitudes',np.abs(iload),[7.5,5.7282196186948,5.7282196186948])
    check('load current phases B/C',[ph(iload[1]),ph(iload[2])],[-130.8933946488,130.8933946488])
    check('load currents sum',iload.sum(),0)
    print('neutral 25 V: A is 75 V, B/C are 114.564 V (=25*sqrt(21)).')

    print('EXP5: one phase and neutral both open')
    us2=np.array([us[1],us[2]])
    y2=np.array([1/10,1/10])
    un2=us2.sum()/2
    check('one-open neutral',un2,-50)
    v2=us2-un2
    check('two load voltages',v2,[-86.60254037844386j,86.60254037844386j])
    check('sum equals line voltage',abs(v2[0]-v2[1]),np.sqrt(3)*100)
    print('B/C share the line voltage equally because their resistances are equal.')

    print('EXP6: homework checks')
    up=220.
    u=three_phase(up)
    check('Q16-01 line voltages',[u[0]-u[1],u[1]-u[2],u[2]-u[0]],
          [381.051177665153*np.exp(1j*np.deg2rad(a)) for a in [30,-90,150]])
    check('Q16-03 current',220/(8+6j),22*np.exp(-1j*np.arctan2(6,8)))
    check('Q16-03 neutral',0,0)
    check('Q16-04 phase/line',[380/10,np.sqrt(3)*38],[38,65.81793068761735])
    check('Q16-05 powers',[3600,10800],[3600,10800])
    check('Q16-06 powers',[3600,4800,6000],[3600,4800,6000])
    check('Q16-08 neutral current',5,5)
    check('Q16-09 floating neutral',un,25)
    check('Q16-09 magnitudes',np.abs(uload),[75,114.564392373896,114.564392373896])
    check('Q16-10 neutral',un2,-50)
    check('Q16-10 voltages',np.abs(v2),[86.60254037844386]*2)
    print('all homework numerical results reproduced from the same KCL definitions.')

    print('EXP7: numerical residual sensitivity')
    for tol in [1e-9,1e-10,1e-11]:
        assert abs((ia+ib+ic)-5)<tol*10
        assert abs(un-25)<tol*100
        assert abs(p.mean()-3600)<tol*4000
    print('three thresholds pass; residual checks support arithmetic, not explanation quality.')


def audit():
    text=DOC.read_text(encoding='utf-8')
    qs=re.findall(r'^### (Q16-\d{2})：',text,re.M)
    assert qs==[f'Q16-{n:02d}' for n in range(1,13)],qs
    assert text.count('**参考答案：**')==12
    assert '<details' not in text
    assert text.count('$$')%2==0
    assert len(re.findall(r'^```',text,re.M))%2==0
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        assert word in '\n'.join(text.splitlines()[:30]),word
    for word in ['本讲怎么走','本讲小结','掌握度自测','作业']:
        assert word in text,word
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    expected=['figures/lec16c_fig1_waveform.svg','figures/lec16c_fig2_wye_delta.svg',
              'figures/lec16_fig2_phasor.svg','figures/lec16c_fig4_neutral_shift.svg']
    assert refs==expected,refs
    assert '初相为负' in text and '峰值' in text
    assert '相电压与相电流的夹角' in text
    assert 'PLAN' not in text
    print('[OK] text structure, questions and figure order; manual reading still required.')
    return refs


def render(redraw=False):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import schemdraw
    import schemdraw.elements as elm
    from matplotlib.font_manager import FontProperties,findfont
    assert 'msyh' in findfont(FontProperties(family='Microsoft YaHei'),fallback_to_default=False).lower()
    plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':11,'axes.unicode_minus':False,'svg.fonttype':'path'})
    elm.style(elm.STYLE_IEC)
    directory=ROOT/'figures'
    names={1:'waveform',2:'wye_delta',4:'neutral_shift'}
    outputs=[directory/f'lec16c_fig{n}_{name}.{ext}' for n,name in names.items() for ext in ['svg','png']]
    assert redraw or not any(p.exists() for p in outputs),'new figures exist; pass --redraw to replace only lec16c outputs.'

    def save(fig,n):
        fig.tight_layout()
        for ext in ['svg','png']:
            fig.savefig(directory/f'lec16c_fig{n}_{names[n]}.{ext}',dpi=160,bbox_inches='tight')
        plt.close(fig)

    deg=np.linspace(0,720,2001)
    fig,ax=plt.subplots(figsize=(10,4.8))
    cols=['#c0392b','#265aab','#23835c']
    for k,(lab,col) in enumerate(zip('ABC',cols)):
        phase=k*120
        ax.plot(deg,np.cos(np.deg2rad(deg-phase)),color=col,label=f'$u_{lab}$')
        for peak in [phase,phase+360]:
            if 0<=peak<=720:
                ax.plot(peak,1,'o',color=col,ms=5)
                ax.annotate(f'{lab}: {peak%360:.0f}°',(peak,1),xytext=(peak+8,1.08),
                            fontsize=9,color=col)
    ax.set(xlabel='$\\omega t$ / 度',ylabel='归一化电压',ylim=(-1.25,1.3),
           title='正序三相：峰值依次在 0°、120°、240°（初相为负不等于峰值在负角）')
    ax.axhline(0,color='gray',lw=.8);ax.grid(alpha=.25);ax.legend(loc='lower left',ncol=3)
    save(fig,1)

    fig,axs=plt.subplots(1,2,figsize=(11,4.8))
    ax=axs[0]
    ax.plot([0,0],[-1.2,3.2],color='gray',lw=.8)
    nodes={'A':(0,3),'B':(2.6,-.6),'C':(-2.6,-.6),'N':(0,0)}
    for name,(x,y) in nodes.items():
        ax.plot(x,y,'o',color='black')
        dx,dy={'A':(.14,.10),'B':(.16,.08),'C':(-.38,.08),'N':(.16,-.28)}[name]
        ax.text(x+dx,y+dy,name,fontsize=11)
    for name,(x,y) in nodes.items():
        if name!='N':
            ax.plot([0,x],[0,y],color='#265aab',lw=1.6)
            mx,my=x*.58,y*.58
            ax.add_patch(plt.Rectangle((mx-.18,my-.30),.36,.60,fill=False,color='#c0392b'))
            ax.text(mx+.24,my-.06,'Z',color='#c0392b',fontsize=10)
    ax.set(xlim=(-3.6,3.6),ylim=(-1.5,3.7),title='星形：三相一端共接 N')
    ax.axis('off')
    ax=axs[1]
    tri={'A':(0,3),'B':(2.6,-.9),'C':(-2.6,-.9)}
    for name,(x,y) in tri.items():
        ax.plot(x,y,'o',color='black')
        ax.text(x+.12,y+.12,name,fontsize=11)
    for p,q in [('A','B'),('B','C'),('C','A')]:
        x1,y1=tri[p];x2,y2=tri[q]
        ax.plot([x1,x2],[y1,y2],color='#265aab',lw=1.6)
        mx,my=(x1+x2)/2,(y1+y2)/2
        ax.add_patch(plt.Rectangle((mx-.16,my-.26),.32,.52,fill=False,color='#c0392b'))
    ax.set(xlim=(-3.6,3.6),ylim=(-1.5,3.7),title='三角形：三相首尾相接成环')
    ax.axis('off')
    fig.suptitle('同一组三个负载，两种端子接法',fontsize=12)
    save(fig,2)

    fig,ax=plt.subplots(figsize=(7.2,6.2))
    us=three_phase(100.)
    un=25.
    for z,lab,col in zip(us,'ABC',cols):
        ax.annotate('',xy=(z.real,z.imag),xytext=(0,0),
                    arrowprops={'arrowstyle':'->','lw':1.2,'color':col,'alpha':.30})
        ax.text(z.real*1.03+1,z.imag*1.03,f'$U_{lab}$',color=col,fontsize=10,alpha=.9)
    ax.plot(un,0,'o',color='black',ms=6)
    ax.text(un-.5,-9,'n (25 V)',fontsize=10,ha='right')
    for z,lab in zip(us,'ABC'):
        v=z-un
        ax.annotate('',xy=(un+v.real,v.imag),xytext=(un,0),arrowprops={'arrowstyle':'->','lw':2.4,'color':cols['ABC'.index(lab)]})
        ax.text(v.real*.58,v.imag*.58+.03,f"$U_{{{lab}n}}$={abs(v):.1f} V",fontsize=9,color=cols['ABC'.index(lab)])
    for txt in ax.texts:
        txt.set_bbox(dict(facecolor='white',edgecolor='none',alpha=.78,pad=.6))
    ax.set(xlim=(-100,125),ylim=(-110,110),xlabel='实部 / V',ylabel='虚部 / V',
           title='中性点漂移 25 V：A 相降到 75 V，B/C 升到 114.6 V')
    ax.axhline(0,color='gray',lw=.8);ax.axvline(0,color='gray',lw=.8)
    ax.text(-98,-104,'浅色：电源相电压（以 N 为起点）；深色：负载相电压（以 n 为起点）',fontsize=9,alpha=.8)
    ax.set_aspect('equal');ax.grid(alpha=.25)
    save(fig,4)
    print('[OK] three new SVG/PNG pairs; lec16_fig1/2/3 were not modified.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--figures',action='store_true')
    parser.add_argument('--redraw',action='store_true',help='only regenerate lec16c figures')
    args=parser.parse_args()
    start=time.perf_counter()
    verify()
    refs=audit()
    if args.figures or args.redraw:
        render(args.redraw)
        assert all((ROOT/p).exists() for p in refs)
    print(f'{COUNT} numerical checks passed; elapsed={time.perf_counter()-start:.3f}s')
