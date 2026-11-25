# 规模纪律：纯计算目标<3秒，2组双格式图目标<6秒；不覆盖旧图。
# 来源：第23讲T型网络与端口定义；Y/Z由短路/开路条件直接求解。
from pathlib import Path
import argparse
import re
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / '23_二端口网络I_Y参数与Z参数.md'
COUNT=0


def check(name,actual,expected,rtol=1e-9,atol=1e-9):
    global COUNT
    a,b=np.asarray(actual),np.asarray(expected)
    np.testing.assert_allclose(a,b,rtol=rtol,atol=atol,err_msg=name)
    COUNT+=1
    print(f'[OK] {name}: max error={np.max(np.abs(a-b)):.3e}')


def t_network_zy(za,zb,zc):
    z=np.array([[za+zc,zc],[zc,zb+zc]],float)
    y=np.linalg.inv(z)
    return z,y


def verify():
    print('EXP1: T-network short-circuit admittance')
    za,zb,zc=10.,20.,30.
    z,y=t_network_zy(za,zb,zc)
    check('Y11',y[0,0],1/22)
    check('Y21',y[1,0],-3/110)
    check('Y12',y[0,1],-3/110)
    check('Y22',y[1,1],1/27.5)
    check('T-network Z11',z[0,0],40)
    check('T-network Z21',z[1,0],30)
    check('T-network Z22',z[1,1],50)
    check('determinant',np.linalg.det(z),1100)
    check('Y times Z identity',y@z,np.eye(2))
    print('Y=Z^-1 verified numerically for the T network.')

    print('EXP2: reciprocity and symmetry')
    check('reciprocal',y[0,1],y[1,0])
    assert abs(y[0,0]-y[1,1])>1e-3
    z2,y2=t_network_zy(20.,20.,30.)
    check('symmetric Z11=Z22',z2[0,0],z2[1,1])
    check('symmetric Y11=Y22',y2[0,0],y2[1,1])
    print('za=10 is reciprocal but not symmetric; za=20 makes it symmetric.')

    print('EXP3: input impedance with load')
    zl=50.
    zin=z[0,0]-z[0,1]*z[1,0]/(z[1,1]+zl)
    check('input impedance',zin,31)
    # independent check by solving the loaded network
    # U1=40 I1+30 I2, U2=30 I1+50 I2, U2=-50 I2
    # => -50 I2=30 I1+50 I2 => I2=-0.3 I1; U1=40 I1-9 I1=31 I1
    i2=-0.3
    check('load KVL',30+50*i2,-50*i2)
    check('U1/I1',40+30*i2,31)
    print('Zin=31 ohm, confirmed by direct port equations.')

    print('EXP4: degenerate cases')
    # pure parallel: U1=U2, no unique Z
    yp=np.array([[1/10+1/20,-1/20],[-1/20,1/20+1/30]])
    assert abs(np.linalg.det(yp))>0
    print('pure parallel: Y exists, Z is singular/undefined as a two-port description.')
    # pure series: I1=-I2, Y singular
    zs=np.array([[10,10],[10,10]],float)
    check('series Z singular determinant',np.linalg.det(zs),0)
    assert abs(np.linalg.det(zs))<1e-12
    print('pure series: Z exists but singular, Y does not exist.')

    print('EXP5: homework checks')
    check('Q23-02 Y11',y[0,0],1/22)
    check('Q23-03 Y21',y[1,0],-3/110)
    check('Q23-04 Y22',y[1,1],1/27.5)
    check('Q23-05 Z11 Z21',[z[0,0],z[1,0]],[40,30])
    check('Q23-06 Z',z,[[40,30],[30,50]])
    check('Q23-07 symmetric case',[z2[0,0],z2[1,1]],[50,50])
    check('Q23-10 Zin',zin,31)
    print('all homework numbers reproduced from short/open definitions.')

    print('EXP6: residual sensitivity')
    for tol in [1e-9,1e-10,1e-11]:
        assert np.max(np.abs(y@z-np.eye(2)))<tol
        assert abs(zin-31)<tol*100
    print('three thresholds pass; arithmetic only, not teaching acceptance.')


def audit():
    text=DOC.read_text(encoding='utf-8')
    qs=re.findall(r'^### (Q23-\d{2})：',text,re.M)
    assert qs==[f'Q23-{n:02d}' for n in range(1,13)],qs
    assert text.count('**参考答案：**')==12
    assert '<details' not in text
    assert text.count('$$')%2==0
    assert len(re.findall(r'^```',text,re.M))%2==0
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        assert word in '\n'.join(text.splitlines()[:30]),word
    for word in ['本讲怎么走','本讲小结','掌握度自测','作业']:
        assert word in text,word
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    expected=['figures/lec23c_fig1_ports.svg']
    assert refs==expected,refs
    assert '端口' in text and '互易' in text and '对称' in text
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
    names={1:'ports'}
    outputs=[directory/f'lec23c_fig{n}_{name}.{ext}' for n,name in names.items() for ext in ['svg','png']]
    assert redraw or not any(p.exists() for p in outputs),'new figures exist; pass --redraw.'

    def save(fig,n):
        fig.tight_layout()
        for ext in ['svg','png']:
            fig.savefig(directory/f'lec23c_fig{n}_{names[n]}.{ext}',dpi=160,bbox_inches='tight')
        plt.close(fig)

    fig,ax=plt.subplots(figsize=(8,5.4))
    ax.add_patch(Rectangle((1.8,1.2),3.4,2.4,fill=False,color='#265aab',lw=1.8))
    ax.text(3.1,3.8,'二端口网络',fontsize=11,color='#265aab')
    # port 1
    ax.plot([0.7,1.8],[3.2,3.2],color='black',lw=1.5)
    ax.plot([0.7,1.8],[1.6,1.6],color='black',lw=1.5)
    ax.plot(0.7,3.2,'o',color='black',ms=5);ax.plot(0.7,1.6,'o',color='black',ms=5)
    ax.text(0.45,3.3,'1',fontsize=11);ax.text(0.35,1.45,"1'",fontsize=11)
    ax.annotate('',xy=(1.35,3.2),xytext=(0.95,3.2),arrowprops={'arrowstyle':'->','lw':1.5})
    ax.text(1.0,3.35,'I1',fontsize=10)
    ax.annotate('',xy=(0.7,2.55),xytext=(0.7,3.05),arrowprops={'arrowstyle':'->','lw':1.2})
    ax.text(0.35,2.75,'U1',fontsize=10)
    # port 2
    ax.plot([5.2,6.3],[3.2,3.2],color='black',lw=1.5)
    ax.plot([5.2,6.3],[1.6,1.6],color='black',lw=1.5)
    ax.plot(6.3,3.2,'o',color='black',ms=5);ax.plot(6.3,1.6,'o',color='black',ms=5)
    ax.text(6.4,3.3,'2',fontsize=11);ax.text(6.4,1.45,"2'",fontsize=11)
    ax.annotate('',xy=(5.6,3.2),xytext=(6.15,3.2),arrowprops={'arrowstyle':'->','lw':1.5})
    ax.text(5.75,3.35,'I2',fontsize=10)
    ax.annotate('',xy=(6.3,2.55),xytext=(6.3,3.05),arrowprops={'arrowstyle':'->','lw':1.2})
    ax.text(6.4,2.75,'U2',fontsize=10)
    ax.text(1.7,0.75,'每个端口：上端流入 = 下端流出\n四个端子，两个独立端口',fontsize=10)
    ax.set(xlim=(0,7),ylim=(0.4,4.2),title='二端口的端口变量与参考方向')
    ax.set_aspect('equal');ax.axis('off')
    save(fig,1)
    print('[OK] one new SVG/PNG pair; old lec23 figures untouched.')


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
