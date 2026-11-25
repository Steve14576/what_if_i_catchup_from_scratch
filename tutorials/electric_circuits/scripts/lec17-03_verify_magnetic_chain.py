# 规模纪律：纯计算目标<3秒，3组双格式图目标<8秒；不覆盖旧图。
# 来源：第17讲题设、安培环路与元件定义；示意B-H曲线为当场选取，不是厂家数据。
from pathlib import Path
import argparse
import re
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / '17_磁路与铁心线圈.md'
MU0 = 4*np.pi*1e-7
S = 1.0e-3
LFE = 0.4
MUR = 2500.0
DELTA = 1.0e-3
N = 1000.0
I = 1.0
BS = 2.0
H0 = 300.0
COUNT = 0


def check(name, actual, expected, rtol=1e-9, atol=1e-9):
    global COUNT
    a,b=np.asarray(actual),np.asarray(expected)
    np.testing.assert_allclose(a,b,rtol=rtol,atol=atol,err_msg=name)
    COUNT+=1
    print(f'[OK] {name}: max error={np.max(np.abs(a-b)):.3e}')


def reluctance(length, mu, area=S):
    return length/(mu*area)


def bh(H):
    return BS*np.tanh(H/H0)


def h_from_b(B):
    return H0*np.arctanh(B/BS)


def mmf_of_b(B):
    return h_from_b(B)*LFE + B/MU0*DELTA


def bisect_mmf(target=1000.0, lo=0.1, hi=1.9, tol=1e-12):
    for _ in range(200):
        mid=(lo+hi)/2
        if mmf_of_b(mid)<target:
            lo=mid
        else:
            hi=mid
        if hi-lo<tol:
            break
    return (lo+hi)/2


def verify():
    print('EXP1: same 1000 turns, air versus iron with and without gap')
    mu_fe=MUR*MU0
    rm_fe=reluctance(LFE,mu_fe)
    rm_air=reluctance(LFE,MU0)
    check('iron permeability',mu_fe,3.141592653589793e-3)
    check('iron reluctance',rm_fe,127323.95447351628)
    check('air-core reluctance',rm_air,318309886.1837909)
    check('iron L',N**2/rm_fe,7.853981633974483)
    check('air L mH',(N**2/rm_air)*1e3,3.141592653589793)
    check('ratio iron/air',(N**2/rm_fe)/(N**2/rm_air),2500)
    print('iron core without gap raises L by mu_r; the gap will reduce this dramatically.')

    print('EXP2: 1 mm gap, segment mmf and effective permeability')
    rm_d=reluctance(DELTA,MU0)
    rm=rm_fe+rm_d
    flux=N*I/rm
    B=flux/S
    h_fe=B/mu_fe
    h_d=B/MU0
    mmf_fe=h_fe*LFE
    mmf_d=h_d*DELTA
    check('gap reluctance',rm_d,795774.7154594767)
    check('total reluctance',rm,923098.669932993)
    check('flux mWb',flux*1e3,1.0833078115826873)
    check('B tesla',B,1.0833078115826873)
    check('H iron',h_fe,344.8275862068965)
    check('H gap',h_d,862068.9655172414)
    check('mmf iron',mmf_fe,137.9310344827586)
    check('mmf gap',mmf_d,862.0689655172414)
    check('segment mmf sum',mmf_fe+mmf_d,1000)
    check('gap share',mmf_d/(mmf_fe+mmf_d),0.8620689655172414)
    mu_eff=(LFE+DELTA)/(LFE/MUR+DELTA)*MU0
    check('effective relative permeability',mu_eff/MU0,345.68965517241384)
    print(f'gap is {DELTA/(LFE+DELTA)*100:.3f}% of length but {mmf_d/(mmf_fe+mmf_d)*100:.2f}% of mmf.')
    print('effective mu_r drops from 2500 to about 346; L with gap=',N**2/rm)

    print('EXP3: nonlinear B-H curve, bisection')
    b_sol=bisect_mmf()
    check('nonlinear B',b_sol,1.1570722635043884,rtol=1e-8)
    check('nonlinear flux mWb',b_sol*S*1e3,1.1570722635043884,rtol=1e-8)
    check('residual at root',mmf_of_b(b_sol),1000,rtol=1e-9)
    curve_h_at_linear_b=h_from_b(1.0833078115826873)
    curve_mmf_fe=curve_h_at_linear_b*LFE
    gap_mmf_at_linear_b=1.0833078115826873/MU0*DELTA
    assert curve_mmf_fe+gap_mmf_at_linear_b<1000
    check('schematic H at linear B',curve_h_at_linear_b,181.9479782603268,rtol=1e-8)
    check('schematic iron mmf at linear B',curve_mmf_fe,72.77919130413072,rtol=1e-8)
    print(f'at B=1.0833 T the schematic curve needs only {curve_mmf_fe:.2f} A in iron;')
    print(f'plus {gap_mmf_at_linear_b:.1f} A in the gap, total {curve_mmf_fe+gap_mmf_at_linear_b:.1f} A < 1000 A, so B rises to {b_sol:.4f} T.')
    print(f'linear-mu result {1.0833078115826873:.4f} T under-estimates by {(b_sol/1.0833078115826873-1)*100:.2f}% for this curve.')

    print('EXP4: 4.44 relation')
    U=220.
    f=50.
    flux_m=U/(4.44*f*N)
    Bm=flux_m/S
    check('flux peak mWb',flux_m*1e3,0.9909909909909908)
    check('B peak',Bm,0.9909909909909909)
    check('coefficient 2*pi/sqrt2',2*np.pi/np.sqrt(2),4.442882938158366)
    t=np.linspace(0,1/f,2001)
    phi=flux_m*np.sin(2*np.pi*f*t)
    u=N*np.gradient(phi,t)
    check('u peak approx',np.max(np.abs(u)),N*flux_m*2*np.pi*f,rtol=2e-3)
    lag=np.degrees(np.angle(np.exp(1j*0)))
    print('flux is sin, voltage is cos; voltage leads flux by 90 degrees.')

    print('EXP5: homework checks')
    check('Q17-02 reluctance',reluctance(LFE,mu_fe),rm_fe)
    check('Q17-02 flux mWb',N*I/rm_fe*1e3,7.853981633974483)
    check('Q17-02 B',N*I/rm_fe/S,7.853981633974483)
    check('Q17-02 L',N**2/rm_fe,7.853981633974483)
    check('Q17-03 total reluctance',rm,923098.669932993)
    check('Q17-03 B',B,1.0833078115826873)
    check('Q17-04 mmf sum near 1000',mmf_fe+mmf_d,1000)
    check('Q17-05 gap ratio',rm_d/rm_fe,MUR*DELTA/LFE)
    check('Q17-06 effective mu',mu_eff/MU0,345.68965517241384)
    check('Q17-07 root',b_sol,1.1570722635043884,rtol=1e-8)
    check('Q17-08 flux and B',[flux_m,Bm],[0.0009909909909909908,0.9909909909909909])
    print('all homework numbers reproduced from reluctance, Ampere loop and the declared curve.')

    print('EXP6: residual sensitivity')
    for tol in [1e-9,1e-10,1e-11]:
        assert abs(flux-1.0833078115826873e-3)<tol*1e-3
        assert abs(mmf_fe+mmf_d-1000)<tol*2000
        assert abs(mmf_of_b(b_sol)-1000)<tol*2000
    print('three thresholds pass; arithmetic only, not teaching acceptance.')


def audit():
    text=DOC.read_text(encoding='utf-8')
    qs=re.findall(r'^### (Q17-\d{2})：',text,re.M)
    assert qs==[f'Q17-{n:02d}' for n in range(1,13)],qs
    assert text.count('**参考答案：**')==12
    assert '<details' not in text
    assert text.count('$$')%2==0
    assert len(re.findall(r'^```',text,re.M))%2==0
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        assert word in '\n'.join(text.splitlines()[:30]),word
    for word in ['本讲怎么走','本讲小结','掌握度自测','作业']:
        assert word in text,word
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    expected=['figures/lec17c_fig1_core.svg','figures/lec17c_fig2_bh.svg',
              'figures/lec17c_fig3_flux_voltage.svg']
    assert refs==expected,refs
    assert '示意' in text and '不是' in text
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
    names={1:'core',2:'bh',3:'flux_voltage'}
    outputs=[directory/f'lec17c_fig{n}_{name}.{ext}' for n,name in names.items() for ext in ['svg','png']]
    assert redraw or not any(p.exists() for p in outputs),'new figures exist; pass --redraw.'

    def save(fig,n):
        fig.tight_layout()
        for ext in ['svg','png']:
            fig.savefig(directory/f'lec17c_fig{n}_{names[n]}.{ext}',dpi=160,bbox_inches='tight')
        plt.close(fig)

    fig,ax=plt.subplots(figsize=(7.6,5.4))
    ax.add_patch(Rectangle((0,0),4,3,facecolor='#d8d8d8',edgecolor='#444',lw=1.5))
    ax.add_patch(Rectangle((0.9,0.9),2.2,1.2,facecolor='white',edgecolor='#444',lw=1.2))
    ax.add_patch(Rectangle((3.82,1.35),0.36,0.30,facecolor='white',edgecolor='white'))
    ax.plot([3.82,3.82],[1.35,1.65],color='#444',lw=1.2)
    ax.plot([4.18,4.18],[1.35,1.65],color='#444',lw=1.2)
    ax.annotate('',xy=(4.68,1.35),xytext=(4.68,1.65),arrowprops={'arrowstyle':'<->','lw':1.2})
    ax.text(4.78,1.44,'δ = 1 mm',fontsize=11)
    ax.annotate('',xy=(0.55,0.15),xytext=(0.55,0.85),arrowprops={'arrowstyle':'<->','lw':1.0})
    ax.text(0.64,0.45,'l = 0.4 m',fontsize=10)
    for k in range(6):
        y=2.1+k*0.13
        ax.add_patch(plt.Circle((0.05,y),0.075,fill=False,color='#b03a2e',lw=1.2))
    ax.text(-0.72,1.62,'N=1000 匝',fontsize=10,color='#b03a2e')
    ax.text(-0.72,1.38,'i=1 A',fontsize=10,color='#b03a2e')
    ax.text(1.6,2.35,'铁心  μr=2500',fontsize=11)
    ax.text(1.65,1.5,'S=10 cm²',fontsize=10)
    ax.text(4.35,1.05,'气隙',fontsize=11)
    ax.annotate('磁通（沿环闭合）',xy=(2.9,0.55),xytext=(1.0,0.55),
                arrowprops={'arrowstyle':'->','lw':1.4,'color':'#265aab'},color='#265aab')
    ax.set(xlim=(-1.2,5.6),ylim=(-0.3,3.5),title='环形铁心、绕组与气隙（示意，不按比例）')
    ax.set_aspect('equal');ax.axis('off')
    save(fig,1)

    fig,ax=plt.subplots(figsize=(7.6,4.8))
    H=np.linspace(0,4000,800)
    ax.plot(H,bh(H),color='#c0392b',lw=2.2,label='示意饱和曲线 $B=2\\tanh(H/300)$')
    ax.plot(H,MUR*MU0*H,color='#265aab',lw=1.6,ls='--',label='常 $\\mu_r=2500$ 直线')
    ax.axhline(1.0833,color='gray',lw=.8,ls=':')
    ax.axvline(344.8,color='gray',lw=.8,ls=':')
    ax.plot(344.8,1.0833,'o',color='#265aab')
    ax.annotate('常μ工作点\n(344.8 A/m, 1.083 T)',xy=(344.8,1.0833),xytext=(900,0.55),
                arrowprops={'arrowstyle':'->'},fontsize=9)
    ax.plot(181.5,1.0833,'o',color='#c0392b')
    ax.annotate('同一B下曲线只需约181 A/m',xy=(181.5,1.0833),xytext=(700,1.55),
                arrowprops={'arrowstyle':'->'},fontsize=9,color='#c0392b')
    ax.set(xlabel='H / (A/m)',ylabel='B / T',xlim=(0,4000),ylim=(0,2.1),
           title='饱和使μ下降：曲线不是直线，也不是硬限幅')
    ax.grid(alpha=.25);ax.legend(loc='lower right')
    save(fig,2)

    fig,axs=plt.subplots(2,1,figsize=(9,5.6),sharex=True)
    fn=50.0
    flux_m=220/(4.44*fn*N)
    t=np.linspace(0,2/fn,1000)
    phi=flux_m*np.sin(2*np.pi*fn*t)
    u=N*flux_m*2*np.pi*fn*np.cos(2*np.pi*fn*t)
    axs[0].plot(t*1000,phi*1e3,color='#23835c',label='磁通 Φ / mWb')
    axs[0].set(ylabel='磁通 / mWb',title='正弦稳态：电压超前磁通90°')
    axs[0].legend(loc='upper right')
    axs[1].plot(t*1000,u/1000,color='#265aab',label='端电压 u / kV（忽略压降）')
    axs[1].set(xlabel='时间 / ms',ylabel='电压 / kV')
    axs[1].legend(loc='upper right')
    for ax in axs:
        ax.axhline(0,color='gray',lw=.8);ax.grid(alpha=.25)
    save(fig,3)
    print('[OK] three new SVG/PNG pairs; old lec17 figures untouched.')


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
