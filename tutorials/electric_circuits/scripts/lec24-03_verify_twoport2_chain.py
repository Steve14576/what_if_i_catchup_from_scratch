# 规模纪律：纯计算目标<3秒，2组双格式图目标<6秒；不覆盖旧图。
# 来源：第24讲T/H定义、级联与T/Π等效；所有矩阵由定义直接构造。
from pathlib import Path
import argparse
import re
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / '24_二端口网络II_传输参数混合参数与连接.md'
COUNT=0


def check(name,actual,expected,rtol=1e-9,atol=1e-9):
    global COUNT
    a,b=np.asarray(actual),np.asarray(expected)
    np.testing.assert_allclose(a,b,rtol=rtol,atol=atol,err_msg=name)
    COUNT+=1
    print(f'[OK] {name}: max error={np.max(np.abs(a-b)):.3e}')


def z_to_t(z):
    return np.array([[z[0,0]/z[1,0],np.linalg.det(z)/z[1,0]],
                     [1/z[1,0],z[1,1]/z[1,0]]])


def y_to_t(y):
    return np.array([[-y[1,1]/y[1,0],-1/y[1,0]],
                     [(y[0,1]*y[1,0]-y[0,0]*y[1,1])/y[1,0],-y[0,0]/y[1,0]]])


def verify():
    print('EXP1: T parameters from Z')
    z=np.array([[40.,30.],[30.,50.]])
    t=z_to_t(z)
    check('A',t[0,0],4/3)
    check('B',t[0,1],110/3)
    check('C',t[1,0],1/30)
    check('D',t[1,1],5/3)
    check('det T',np.linalg.det(t),1)
    y=np.linalg.inv(z)
    t2=y_to_t(y)
    check('Y to T agrees',t2,t)
    print('both Z->T and Y->T give the same transmission matrix.')

    print('EXP2: cascade')
    tc=t@t
    check('cascade T',tc,[[3,110],[0.1,4]])
    check('cascade det',np.linalg.det(tc),1)
    zc=np.array([[tc[0,0]/tc[1,0],(tc[0,0]*tc[1,1]-tc[0,1]*tc[1,0])/tc[1,0]],
                 [1/tc[1,0],tc[1,1]/tc[1,0]]])
    check('cascade Z',zc,[[30,10],[10,40]])
    print('T=T1*T2; order matters.')

    print('EXP3: elementary networks')
    check('series Z det',np.linalg.det([[1,5],[0,1]]),1)
    check('shunt Y det',np.linalg.det([[1,0],[0.2,1]]),1)
    check('transformer det',np.linalg.det([[2,0],[0,0.5]]),1)
    check('transformer cascade',np.array([[2,0],[0,.5]])@np.array([[2,0],[0,.5]]),[[4,0],[0,.25]])

    print('EXP4: hybrid parameters')
    h=np.array([[1000.,1e-4],[50.,1e-5]])
    assert abs(h[0,1]+h[1,0])>1
    print('H entries have different units: ohm, dimensionless, dimensionless, siemens.')
    zt=np.array([[50.,20.],[20.,40.]])
    za=zt[0,0]-zt[0,1]
    zb=zt[1,1]-zt[1,0]
    zc_arm=zt[0,1]
    check('T equivalent arms',[za,zb,zc_arm],[30,20,20])
    yp=np.array([[0.05,-0.02],[-0.02,0.04]])
    ya=yp[0,0]+yp[0,1]; yb=yp[1,1]+yp[0,1]; yc=-yp[0,1]
    check('Pi equivalent admittances',[ya,yb,yc],[0.03,0.02,0.02])

    print('EXP5: homework checks')
    check('Q24-04 T',t,[[4/3,110/3],[1/30,5/3]])
    check('Q24-05 cascade',tc,[[3,110],[0.1,4]])
    check('Q24-06 Z',zc,[[30,10],[10,40]])
    check('Q24-09 arms',[za,zb,zc_arm],[30,20,20])
    check('Q24-10 Pi',[ya,yb,yc],[0.03,0.02,0.02])
    print('all homework numbers reproduced from T/H definitions and connections.')

    print('EXP6: residual sensitivity')
    for tol in [1e-9,1e-10,1e-11]:
        assert abs(np.linalg.det(t)-1)<tol
        assert abs(np.linalg.det(tc)-1)<tol
        assert np.max(np.abs(t2-t))<tol
    print('three thresholds pass; arithmetic only, not teaching acceptance.')


def audit():
    text=DOC.read_text(encoding='utf-8')
    qs=re.findall(r'^### (Q24-\d{2})：',text,re.M)
    assert qs==[f'Q24-{n:02d}' for n in range(1,13)],qs
    assert text.count('**参考答案：**')==12
    assert '<details' not in text
    assert text.count('$$')%2==0
    assert len(re.findall(r'^```',text,re.M))%2==0
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        assert word in '\n'.join(text.splitlines()[:30]),word
    for word in ['本讲怎么走','本讲小结','掌握度自测','作业']:
        assert word in text,word
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    expected=['figures/lec24c_fig1_cascade.svg','figures/lec24c_fig2_equiv.svg']
    assert refs==expected,refs
    assert '级联' in text and '有效连接' in text and 'h_{12}' in text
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
    names={1:'cascade',2:'equiv'}
    outputs=[directory/f'lec24c_fig{n}_{name}.{ext}' for n,name in names.items() for ext in ['svg','png']]
    assert redraw or not any(p.exists() for p in outputs),'new figures exist; pass --redraw.'

    def save(fig,n):
        fig.tight_layout()
        for ext in ['svg','png']:
            fig.savefig(directory/f'lec24c_fig{n}_{names[n]}.{ext}',dpi=160,bbox_inches='tight')
        plt.close(fig)

    fig,ax=plt.subplots(figsize=(9,4.2))
    ax.axis('off')
    for x,label in [(0.5,'T1'),(3.3,'T2')]:
        ax.add_patch(Rectangle((x,1.2),1.8,1.6,fill=False,color='#265aab',lw=1.6))
        ax.text(x+0.75,1.9,label,fontsize=12,color='#265aab')
    ax.plot([0,0.5],[2.4,2.4],color='black');ax.plot([0,0.5],[1.6,1.6],color='black')
    ax.plot([2.3,3.3],[2.4,2.4],color='black');ax.plot([2.3,3.3],[1.6,1.6],color='black')
    ax.plot([5.1,5.6],[2.4,2.4],color='black');ax.plot([5.1,5.6],[1.6,1.6],color='black')
    ax.annotate('',xy=(0.25,2.55),xytext=(0.05,2.55),arrowprops={'arrowstyle':'->'})
    ax.annotate('',xy=(5.4,2.55),xytext=(5.2,2.55),arrowprops={'arrowstyle':'->'})
    ax.text(0.05,2.7,'I1',fontsize=9);ax.text(5.15,2.7,'I3',fontsize=9)
    ax.text(2.45,2.55,'中间端口：电压相等、电流对接',fontsize=9)
    ax.text(0.2,0.7,'级联后的传输矩阵：T = T1 · T2（顺序不可交换）',fontsize=10)
    ax.set(xlim=(-0.2,6.0),ylim=(0.3,3.2),title='两个二端口的级联')
    save(fig,1)

    fig,axs=plt.subplots(1,2,figsize=(11,4.4))
    # T network: ZA and ZB series on top, ZC from mid node to bottom
    ax=axs[0]; ax.axis('off')
    ax.plot([0,0.8],[2.4,2.4],color='black');ax.plot([2.4,3.2],[2.4,2.4],color='black')
    ax.add_patch(Rectangle((0.8,2.25),0.5,0.3,fill=False,color='#265aab'))
    ax.text(0.85,2.65,'ZA',fontsize=10,color='#265aab')
    ax.add_patch(Rectangle((1.9,2.25),0.5,0.3,fill=False,color='#265aab'))
    ax.text(1.95,2.65,'ZB',fontsize=10,color='#265aab')
    ax.plot([1.6,1.9],[2.4,2.4],color='black')
    ax.plot([1.75,1.75],[2.4,1.2],color='black')
    ax.add_patch(Rectangle((1.6,0.75),0.3,0.45,fill=False,color='#23835c'))
    ax.text(1.95,0.9,'ZC',fontsize=10,color='#23835c')
    ax.plot([1.75,1.75],[1.2,0.75],color='black')
    ax.plot([1.75,1.75],[0.75,0.3],color='black')
    ax.plot([0,3.2],[0.3,0.3],color='black')
    ax.plot([0,0],[0.3,2.4],color='black');ax.plot([3.2,3.2],[0.3,2.4],color='black')
    ax.text(-0.15,2.3,'1',fontsize=9);ax.text(3.25,2.3,'2',fontsize=9)
    ax.set(xlim=(-0.4,3.6),ylim=(0,3.1),title='T型等效：ZA, ZB, ZC',aspect='equal')
    # Pi network: YC series on top, YA and YB shunt at the two ports
    ax=axs[1]; ax.axis('off')
    ax.plot([0,1.9],[2.4,2.4],color='black')
    ax.plot([2.7,3.2],[2.4,2.4],color='black')
    ax.plot([0,0],[0.3,2.4],color='black');ax.plot([3.2,3.2],[0.3,2.4],color='black')
    ax.plot([0,3.2],[0.3,0.3],color='black')
    ax.add_patch(Rectangle((1.9,2.25),0.8,0.3,fill=False,color='#c0392b'))
    ax.text(2.05,2.65,'YC 串联臂',fontsize=9,color='#c0392b')
    ax.plot([0,0],[2.4,1.6],color='black')
    ax.add_patch(Rectangle((-0.15,1.0),0.3,0.5,fill=False,color='#23835c'))
    ax.text(0.22,1.15,'YA',fontsize=10,color='#23835c')
    ax.plot([0,0],[0.3,1.0],color='black')
    ax.plot([3.2,3.2],[2.4,1.6],color='black')
    ax.add_patch(Rectangle((3.05,1.0),0.3,0.5,fill=False,color='#23835c'))
    ax.text(3.35,1.15,'YB',fontsize=10,color='#23835c')
    ax.plot([3.2,3.2],[0.3,1.0],color='black')
    ax.text(-0.15,2.3,'1',fontsize=9);ax.text(3.25,2.3,'2',fontsize=9)
    ax.set(xlim=(-0.4,3.7),ylim=(0,3.1),title='Π型等效：YA, YB, YC',aspect='equal')
    fig.suptitle('互易二端口可以画回三个元件的等效电路',fontsize=12)
    save(fig,2)
    print('[OK] two new SVG/PNG pairs; old lec24 figures untouched.')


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
