# 规模纪律：纯计算目标<3秒，3组双格式图目标<8秒；不覆盖旧图。
# 来源：第25讲图论与状态方程定义；矩阵由A列符号与支路导纳构造。
from pathlib import Path
import argparse
import re
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / '25_电路方程的矩阵形式.md'
COUNT=0


def check(name,actual,expected,rtol=1e-9,atol=1e-9):
    global COUNT
    a,b=np.asarray(actual),np.asarray(expected)
    np.testing.assert_allclose(a,b,rtol=rtol,atol=atol,err_msg=name)
    COUNT+=1
    print(f'[OK] {name}: max error={np.max(np.abs(a-b)):.3e}')


def verify():
    print('EXP1: incidence matrix and branch voltages')
    A=np.array([[1.,0.,1.],[-1.,1.,0.]])
    check('A shape',A.shape,(2,3))
    U=np.array([5.,2.])
    check('branch voltages',A.T@U,[3.,2.,5.])
    i=np.array([1.,1.,-1.])
    check('KCL at node1',(A@i)[0],0)
    check('KCL at node2',(A@i)[1],0)

    print('EXP2: assemble nodal matrix')
    G=np.diag([0.5,1/3,1/6])
    Y=A@G@A.T
    check('A Yb A^T',Y,[[2/3,-0.5],[-0.5,5/6]])
    check('symmetric',Y,Y.T)
    hand=np.array([[2/3,-1/2],[-1/2,5/6]])
    check('matches inspection',Y,hand)
    print('self terms positive, mutual terms negative, both from A signs.')

    print('EXP3: state equation and eigenvalues')
    R=28.; L=0.05; C=20e-6
    As=np.array([[0,1/C],[-1/L,-R/L]])
    B=np.array([[0],[1/L]])
    check('As',As,[[0,50000],[-20,-560]])
    check('B',B,[[0],[20]])
    ev=np.linalg.eigvals(As)
    check('eigenvalues real',np.sort(ev.real),[-280,-280])
    check('eigenvalues imag magnitude',np.sort(np.abs(ev.imag))[0],960,rtol=1e-9)
    poly=np.poly(As)
    check('characteristic polynomial',poly,[1,560,1e6])
    print(f'eigenvalues: {ev[0]:.4f}, {ev[1]:.4f}')

    print('EXP4: state variables and count')
    # two parallel capacitors share one voltage; one independent state
    C1,C2=10e-6,20e-6
    Ceq=C1+C2
    check('parallel capacitance',Ceq,30e-6)
    print('two parallel capacitors contribute one state; plus one inductor gives two states.')

    print('EXP5: homework checks')
    check('Q25-01 counts',[4-1,6-4+1,4-1,6-4+1],[3,3,3,3])
    check('Q25-04 voltages',A.T@U,[3,2,5])
    check('Q25-05 Yb diagonal',np.diag(G),[0.5,1/3,1/6])
    check('Q25-05 G',Y,[[2/3,-0.5],[-0.5,5/6]])
    check('Q25-09 As',As,[[0,50000],[-20,-560]])
    check('Q25-10 roots',np.sort(ev.real),[-280,-280])
    print('all homework numbers reproduced from A, Yb and state equations.')

    print('EXP6: residual sensitivity')
    for tol in [1e-9,1e-10,1e-11]:
        assert abs((A@i)[0])<tol
        assert np.max(np.abs(Y-hand))<tol
        assert abs(np.trace(As)+560)<tol
    print('three thresholds pass; arithmetic only, not teaching acceptance.')


def audit():
    text=DOC.read_text(encoding='utf-8')
    qs=re.findall(r'^### (Q25-\d{2})：',text,re.M)
    assert qs==[f'Q25-{n:02d}' for n in range(1,13)],qs
    assert text.count('**参考答案：**')==12
    assert '<details' not in text
    assert text.count('$$')%2==0
    assert len(re.findall(r'^```',text,re.M))%2==0
    for word in ['前置','预计时间','一句话定位','本讲回答什么','本讲目标','目标达成','怎么学这一讲','这一讲有真实验证']:
        assert word in '\n'.join(text.splitlines()[:30]),word
    for word in ['本讲怎么走','本讲小结','掌握度自测','作业']:
        assert word in text,word
    refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
    expected=['figures/lec25c_fig1_tree.svg','figures/lec25c_fig2_assembly.svg',
              'figures/lec25c_fig3_state.svg']
    assert refs==expected,refs
    assert '关联矩阵' in text and '状态方程' in text
    assert 'PLAN' not in text
    print('[OK] structure, questions and figure order; manual reading still required.')
    return refs


def render(redraw=False):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, Rectangle
    from matplotlib.font_manager import FontProperties,findfont
    assert 'msyh' in findfont(FontProperties(family='Microsoft YaHei'),fallback_to_default=False).lower()
    plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':11,'axes.unicode_minus':False,'svg.fonttype':'path'})
    directory=ROOT/'figures'
    names={1:'tree',2:'assembly',3:'state'}
    outputs=[directory/f'lec25c_fig{n}_{name}.{ext}' for n,name in names.items() for ext in ['svg','png']]
    assert redraw or not any(p.exists() for p in outputs),'new figures exist; pass --redraw.'

    def save(fig,n):
        fig.tight_layout()
        for ext in ['svg','png']:
            fig.savefig(directory/f'lec25c_fig{n}_{names[n]}.{ext}',dpi=160,bbox_inches='tight')
        plt.close(fig)

    fig,ax=plt.subplots(figsize=(7,5))
    pts={'1':(0,3),'2':(3,3),'3':(3,0),'0':(0,0)}
    tree=[('1','2'),('2','3'),('3','0')]
    links=[('1','3'),('1','0')]
    for a,b in tree:
        ax.plot([pts[a][0],pts[b][0]],[pts[a][1],pts[b][1]],color='#265aab',lw=2.4)
    for a,b in links:
        ax.plot([pts[a][0],pts[b][0]],[pts[a][1],pts[b][1]],color='#c0392b',lw=1.6,ls='--')
    for k,(x,y) in pts.items():
        ax.plot(x,y,'o',color='black',ms=6)
        ax.text(x-.25,y+.12,k,fontsize=11)
    ax.text(1.3,3.15,'树支',color='#265aab')
    ax.text(1.1,0.55,'连支（虚线）',color='#c0392b')
    ax.text(1.2,1.4,'每条连支加树路径\n围成一个基本回路',fontsize=9)
    ax.set(xlim=(-0.8,3.8),ylim=(-0.5,3.8),title='连通图：树支与连支',aspect='equal')
    ax.axis('off')
    save(fig,1)

    fig,ax=plt.subplots(figsize=(9,4.2))
    ax.axis('off')
    boxes=[(0.2,'A\n(拓扑)'),(2.5,'Yb\n(元件)'),(4.8,'A Yb A^T\n(结点矩阵)')]
    for x,label in boxes:
        ax.add_patch(Rectangle((x,1.2),1.7,1.2,fill=False,color='#265aab',lw=1.5))
        ax.text(x+.85,1.8,label,ha='center',va='center',fontsize=11,color='#265aab')
    for x in [1.9,4.2]:
        ax.annotate('',xy=(x+.6,1.8),xytext=(x,1.8),arrowprops={'arrowstyle':'->','lw':1.5})
    ax.text(0.3,0.7,'KCL: A i = 0        KVL: u = A^T U',fontsize=10)
    ax.text(0.3,0.35,'i = Yb u + is  =>  A Yb A^T U = Is - A is',fontsize=10)
    ax.set(xlim=(0,7),ylim=(0,2.8),title='从连接关系与元件关系组装结点方程')
    save(fig,2)

    fig,ax=plt.subplots(figsize=(9,3.8))
    ax.axis('off')
    ax.add_patch(Rectangle((0.2,1.2),2.0,1.2,fill=False,color='#265aab'))
    ax.text(1.2,1.8,'状态方程\ndx/dt = A_s x + B v',ha='center',va='center',fontsize=10)
    ax.add_patch(Rectangle((3.2,1.2),2.0,1.2,fill=False,color='#c0392b'))
    ax.text(4.2,1.8,'特征值\nλ = eig(A_s)',ha='center',va='center',fontsize=10)
    ax.add_patch(Rectangle((6.2,1.2),2.0,1.2,fill=False,color='#23835c'))
    ax.text(7.2,1.8,'自然频率/极点\n-280 ± j960',ha='center',va='center',fontsize=10)
    for x in [2.2,5.2]:
        ax.annotate('',xy=(x+1.0,1.8),xytext=(x,1.8),arrowprops={'arrowstyle':'->','lw':1.5})
    ax.text(0.3,0.55,'无零极对消时，传递函数极点与特征值相同；对消后部分模态隐藏。',fontsize=9)
    ax.set(xlim=(0,8.6),ylim=(0,2.9),title='状态矩阵把动态电路的“性格”装进一个矩阵')
    save(fig,3)
    print('[OK] three new SVG/PNG pairs; old lec25 figures untouched.')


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
