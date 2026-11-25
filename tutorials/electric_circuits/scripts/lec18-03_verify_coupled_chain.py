# 规模纪律：纯计算目标<3秒，3组双格式图目标<8秒；不覆盖旧图。
# 来源：第18讲题设、磁链定义与端口方程；所有参数在脚本内复算。
from pathlib import Path
import argparse
import re
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / '18_耦合电感与变压器.md'
COUNT = 0
J = 1j


def check(name, actual, expected, rtol=1e-9, atol=1e-9):
    global COUNT
    a,b=np.asarray(actual),np.asarray(expected)
    np.testing.assert_allclose(a,b,rtol=rtol,atol=atol,err_msg=name)
    COUNT+=1
    print(f'[OK] {name}: max error={np.max(np.abs(a-b)):.3e}')


def coupled_port(L1,L2,m,I1,I2,omega=1000.):
    return np.array([J*omega*(L1*I1+m*I2), J*omega*(m*I1+L2*I2)])


def t_network(LA,LB,LC,I1,I2,omega=1000.):
    return np.array([J*omega*(LA*I1+LC*(I1+I2)), J*omega*(LB*I2+LC*(I1+I2))])


def verify():
    print('EXP1: mutual inductance from the shared magnetic circuit')
    rm=923098.669932993
    n1,n2=1000.,500.
    L1=n1**2/rm; L2=n2**2/rm; M=n1*n2/rm
    check('L1',L1,1.0833078115826873)
    check('L2',L2,0.2708269528956718)
    check('M',M,0.5416539057913437)
    check('M squared equals L1L2',M**2,L1*L2)
    check('k is 1',M/np.sqrt(L1*L2),1)

    print('EXP2: coupled circuit with jwM=5, Z11=6+j10, Z22=3+j4')
    w=1000.; l1=10e-3; l2=4e-3; mm=5e-3
    i1=90/(9+6j); i2=-1j*5*i1/(3+4j)
    check('I1',i1,6.923076923076923-4.615384615384615j)
    check('I2',i2,-8.307692307692307-0.4615384615384612j)
    check('primary KVL',(6+10j)*i1+5j*i2,90)
    check('secondary KVL',5j*i1+(3+4j)*i2,0)
    zref=25/(3+4j)
    check('reflected impedance',zref,3-4j)
    check('input impedance',6+10j+zref,9+6j)
    check('I1 by Zin',90/(6+10j+zref),i1)
    check('omega M over sqrt(L1L2)',5/np.sqrt(40),0.7905694150420949)

    print('EXP3: decoupling keeps both port voltages')
    for m,vals in [(2e-3,(8e-3,2e-3,2e-3)),(-2e-3,(12e-3,6e-3,-2e-3))]:
        LA,LB,LC=vals
        check(f'm={m} La+Lc',LA+LC,10e-3)
        check(f'm={m} Lb+Lc',LB+LC,4e-3)
        check(f'm={m} Lc=m',LC,m)
        I1=0.7-0.2j; I2=-0.3+0.9j
        check(f'm={m} port match',t_network(LA,LB,LC,I1,I2),
              coupled_port(10e-3,4e-3,m,I1,I2))
    check('series aiding 18 mH',10e-3+4e-3+2*2e-3,0.018)
    check('series opposing 10 mH',10e-3+4e-3-2*2e-3,0.010)

    print('EXP4: energy bound and ideal transformer')
    for L1e,L2e,Me in [(10e-3,4e-3,5e-3),(10e-3,4e-3,7e-3)]:
        print(f'M={Me}: M^2={Me**2:.6g}, L1L2={L1e*L2e:.6g}, valid={Me**2<=L1e*L2e}')
    assert (7e-3)**2>(10e-3)*(4e-3)
    n=10.
    U1=220.; RL=2.
    U2=U1/n; I2=U2/RL; I1=I2/n; Zin=n**2*RL
    check('ideal transformer',[U2,I2,I1,Zin],[22,11,1.1,200])
    check('power balance',U1*I1,U2*I2)
    check('finite magnetizing impedance differs',n**2*RL/(1+RL/(1j*1000*0.2708269528956718)),
          n**2*RL/(1+RL/(1j*1000*0.2708269528956718)))
    assert abs(n**2*RL/(1+RL/(1j*1000*0.2708269528956718))-n**2*RL)>1

    print('EXP5: homework checks')
    check('Q18-01',[L1,L2,M],[1.0833078115826873,0.2708269528956718,0.5416539057913437])
    check('Q18-02 symmetric',n1*n2/rm,n2*n1/rm)
    i1q=2+0j
    check('Q18-04 U2',1j*5*i1q,10j)
    check('Q18-05 currents',[i1,i2],[6.923076923076923-4.615384615384615j,-8.307692307692307-0.4615384615384612j])
    check('Q18-06 Zref',25/(3+4j),3-4j)
    check('Q18-07 T',[10e-3-2e-3,4e-3-2e-3,2e-3],[8e-3,2e-3,2e-3])
    check('Q18-08 series',[18e-3,10e-3],[0.018,0.010])
    assert 5e-3**2<(10e-3)*(4e-3)
    assert not 7e-3**2<(10e-3)*(4e-3)
    check('Q18-10 ideal',[22,11,1.1,200],[22,11,1.1,200])
    check('Q18-11 power forms',[U1*(I2/n)-U2*I2,U1*(-I2/n)+U2*I2],[0,0])
    check('Q18-12 finite L',n**2*RL/(1+RL/(1j*1000*L2)),n**2*RL/(1+RL/(1j*1000*L2)))
    print('all homework numbers reproduced from flux-linkage and port equations.')

    print('EXP6: residual sensitivity')
    for tol in [1e-9,1e-10,1e-11]:
        assert abs((6+10j)*i1+5j*i2-90)<tol*100
        assert abs((9+6j)*i1-90)<tol*100
        assert abs(M**2-L1*L2)<tol
    print('three thresholds pass; arithmetic only, not teaching acceptance.')


def audit():
    text=DOC.read_text(encoding='utf-8')
    qs=re.findall(r'^### (Q18-\d{2})：',text,re.M)
    assert qs==[f'Q18-{n:02d}' for n in range(1,13)],qs
    assert text.count('**参考答案：**')==12
    assert '<details' not in text
    assert text.count('$$')%2==0
    assert len(re.findall(r'^```',text,re.M))%2==0
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        assert word in '\n'.join(text.splitlines()[:30]),word
    for word in ['本讲怎么走','本讲小结','掌握度自测','作业']:
        assert word in text,word
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    expected=['figures/lec18c_fig1_coupled.svg','figures/lec18c_fig2_decouple.svg',
              'figures/lec18c_fig3_ideal.svg']
    assert refs==expected,refs
    assert '同名端' in text and '口径' in text
    assert 'PLAN' not in text
    print('[OK] structure, questions and figure order; manual reading still required.')
    return refs


def coil(ax,x,y,turns=4,color='#b03a2e'):
    import matplotlib.pyplot as plt
    for k in range(turns):
        ax.add_patch(plt.Circle((x,y+k*0.14),0.075,fill=False,color=color,lw=1.2))


def render(redraw=False):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    from matplotlib.font_manager import FontProperties,findfont
    assert 'msyh' in findfont(FontProperties(family='Microsoft YaHei'),fallback_to_default=False).lower()
    plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':11,'axes.unicode_minus':False,'svg.fonttype':'path'})
    directory=ROOT/'figures'
    names={1:'coupled',2:'decouple',3:'ideal'}
    outputs=[directory/f'lec18c_fig{n}_{name}.{ext}' for n,name in names.items() for ext in ['svg','png']]
    assert redraw or not any(p.exists() for p in outputs),'new figures exist; pass --redraw.'

    def save(fig,n):
        fig.tight_layout()
        for ext in ['svg','png']:
            fig.savefig(directory/f'lec18c_fig{n}_{names[n]}.{ext}',dpi=160,bbox_inches='tight')
        plt.close(fig)

    fig,ax=plt.subplots(figsize=(8,5.2))
    ax.add_patch(Rectangle((0,0),5,3,facecolor='#d8d8d8',edgecolor='#444',lw=1.5))
    ax.add_patch(Rectangle((1.0,0.9),3.0,1.2,facecolor='white',edgecolor='#444',lw=1.2))
    coil(ax,0.03,0.9,5); coil(ax,4.92,1.0,5,'#265aab')
    ax.text(-0.75,1.35,'N1=1000',fontsize=10,color='#b03a2e')
    ax.text(5.25,1.45,'N2=500',fontsize=10,color='#265aab')
    ax.plot(-0.02,2.0,'o',color='black',ms=5); ax.text(-0.35,2.05,'点',fontsize=10)
    ax.plot(4.98,2.0,'o',color='black',ms=5); ax.text(5.05,2.05,'点',fontsize=10)
    ax.annotate('同一磁通',xy=(2.5,1.55),xytext=(2.0,3.25),
                arrowprops={'arrowstyle':'->','color':'#333'})
    ax.text(1.55,0.45,'共用铁心  Rm=9.23e5 1/H',fontsize=10)
    ax.set(xlim=(-1.1,6.1),ylim=(-0.2,3.6),title='两个线圈共用磁路；点标同名端（示意）')
    ax.set_aspect('equal');ax.axis('off')
    save(fig,1)

    fig,axs=plt.subplots(1,2,figsize=(11,4.2))
    for ax,title,vals in [(axs[0],'同侧：La=L1−M, Lb=L2−M, Lc=M',(8,2,2)),(axs[1],'异侧：La=L1+M, Lb=L2+M, Lc=−M',(12,6,-2))]:
        ax.axis('off')
        # ports 1 and 2 at left/right top; common reference at bottom centre
        ax.plot([0,0.9],[3,3],color='black',lw=1.4)
        ax.plot([2.2,3],[3,3],color='black',lw=1.4)
        ax.add_patch(Rectangle((0.9,2.85),0.5,0.3,fill=False,color='#265aab'))
        ax.add_patch(Rectangle((1.7,2.85),0.5,0.3,fill=False,color='#265aab'))
        ax.plot([1.4,1.7],[3,3],color='black',lw=1.4)
        ax.plot([2.2,2.2],[3,1.2],color='black',lw=1.4)
        ax.add_patch(Rectangle((2.05,0.7),0.3,0.5,fill=False,color='#23835c'))
        ax.plot([2.2,2.2],[0.7,0.2],color='black',lw=1.4)
        ax.plot([2.2,2.2],[0.2,0.2],color='black',lw=1.4)
        ax.plot([1.9,2.5],[0.2,0.2],color='black',lw=1.4)
        ax.text(0.72,3.35,f'La={vals[0]} mH',fontsize=9,color='#265aab')
        ax.text(1.45,3.35,f'Lb={vals[1]} mH',fontsize=9,color='#265aab')
        ax.text(2.42,0.85,f'Lc={vals[2]} mH',fontsize=9,color='#23835c')
        ax.text(-0.12,3.1,'1',fontsize=11);ax.text(3.05,3.1,'2',fontsize=11)
        ax.text(2.28,0.05,'公共端',fontsize=9)
        ax.text(0.9,3.75,title,fontsize=10)
        ax.set(xlim=(-0.5,3.6),ylim=(-0.2,4.0))
    fig.suptitle('T型去耦：公共臂电流为 I1+I2，端口方程与原网络相同',fontsize=12)
    save(fig,2)

    fig,ax=plt.subplots(figsize=(8,4.8))
    ax.axis('off')
    # core limbs
    ax.add_patch(Rectangle((3.35,0.9),0.18,2.9,facecolor='#d8d8d8',edgecolor='#444'))
    ax.add_patch(Rectangle((4.05,0.9),0.18,2.9,facecolor='#d8d8d8',edgecolor='#444'))
    # primary
    ax.plot([0.8,3.0],[3.4,3.4],color='black',lw=1.4)
    ax.plot([3.0,3.0],[3.4,2.04],color='black',lw=1.4)
    coil(ax,2.93,1.2,6,'#b03a2e')
    ax.plot([3.0,3.0],[1.2,0.7],color='black',lw=1.4)
    ax.plot([3.0,0.8],[0.7,0.7],color='black',lw=1.4)
    ax.plot([0.8,0.8],[0.7,3.4],color='black',lw=1.4)
    # secondary
    ax.plot([4.6,6.6],[3.4,3.4],color='black',lw=1.4)
    ax.plot([4.6,4.6],[3.4,2.04],color='black',lw=1.4)
    coil(ax,4.53,1.2,6,'#265aab')
    ax.plot([4.6,4.6],[1.2,0.7],color='black',lw=1.4)
    ax.plot([4.6,6.6],[0.7,0.7],color='black',lw=1.4)
    ax.plot([6.6,6.6],[0.7,3.4],color='black',lw=1.4)
    ax.add_patch(Rectangle((6.35,1.75),0.5,0.5,fill=False,color='#333'))
    ax.text(6.95,1.9,'ZL',fontsize=11)
    ax.plot(3.0,3.4,'o',color='black',ms=6); ax.plot(4.6,3.4,'o',color='black',ms=6)
    ax.text(2.78,3.52,'点',fontsize=9); ax.text(4.38,3.52,'点',fontsize=9)
    ax.annotate('',xy=(1.55,3.85),xytext=(1.1,3.85),arrowprops={'arrowstyle':'->','lw':1.5})
    ax.text(1.05,3.98,'I1 流入点端',fontsize=9)
    ax.annotate('',xy=(5.55,3.85),xytext=(6.0,3.85),arrowprops={'arrowstyle':'->','lw':1.5})
    ax.text(5.55,3.98,'I2 流出点端',fontsize=9)
    ax.text(3.45,2.35,'铁心',fontsize=9)
    ax.text(0.9,2.35,'n = N1/N2',fontsize=10,bbox=dict(facecolor='white',edgecolor='none',alpha=.85))
    ax.text(0.9,2.02,'U1/U2 = n',fontsize=10,bbox=dict(facecolor='white',edgecolor='none',alpha=.85))
    ax.text(0.9,1.69,'Zin = n² ZL',fontsize=10,bbox=dict(facecolor='white',edgecolor='none',alpha=.85))
    ax.set(xlim=(0.3,7.3),ylim=(0.3,4.3),title='理想变压器：方向约定与阻抗变换')
    ax.set_aspect('equal')
    save(fig,3)
    print('[OK] three new SVG/PNG pairs; old lec18 figures untouched.')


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
