# 全课实质回查的数值验证。正文04–26及PLAN本轮记录引用本脚本。
# 规模纪律：默认纯numpy例题 < 5秒；--legacy只读执行旧归档，禁止保存图/文件。
# 新结论从元件/KCL/KVL/微分方程独立验算；旧print不能代替断言。
import argparse
import ast
import contextlib
import io
from pathlib import Path
import re
import runpy
from time import perf_counter
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
COUNT = 0


def check(name, actual, expected, rtol=1e-9, atol=1e-11):
    global COUNT
    np.testing.assert_allclose(actual, expected, rtol=rtol, atol=atol, err_msg=name)
    COUNT += 1
    print('[OK]', name)


def solve(name, matrix, rhs, expected):
    a, b = np.asarray(matrix, float), np.asarray(rhs, float)
    x = np.linalg.solve(a, b)
    check(name, x, expected)
    check(name + ' residual', a @ x - b, np.zeros_like(b))
    return x


def algebra():
    print('=== 04-08 independent examples ===')
    solve('04 mesh', [[4, -2], [-2, 3]], [12, -10], [2, -2])
    solve('04 supermesh', [[2, 1], [1, -1]], [2, 4], [2, -2])
    solve('04 CCVS nonsymmetric', [[4, -2], [-1, 2]], [12, 0], [4, 2])
    solve('04 homework mesh', [[6, -3], [-3, 4]], [12, -11], [1, -2])
    solve('04 charging source', [[4, -2], [-2, 4]], [18, -6], [5, 1])
    solve('04 homework control', [[6, -3], [-2, 3]], [12, 0], [3, 2])
    check('04 control power', 48 - (32 + 8 + 4 + 4), 0)
    solve('05 ladder mS/mA', [[3, -1], [-1, 3]], [16, 0], [6, 2])
    solve('05 nonsymmetric VCCS', [[2, 2], [-1, 3]], [16, 0], [6, 2])
    solve('05 pure voltage source current', [[2, 0, 1], [0, 2, -1], [1, -1, 0]],
          [16, 0, 4], [6, 2, 4])
    solve('05 all integer design', [[1.5, -.5], [-.5, 1.5]], [8, 0], [6, 2])
    check('05 integer design absorbed mW', [50 + 18 + 8 + 4, 16 * 5], [80, 80])
    # 06 contributions computed using KCL, all inactive source resistances retained.
    conductance = 1 / 2 + 1 / 1 + 1 / 2
    u12, u10 = (12 / 2) / conductance, (10 / 1) / conductance
    check('06 voltages and cross power', [u12, u10, (u12 + u10)**2 / 2,
                                         u12**2 / 2 + u10**2 / 2], [3, 5, 32, 17])
    check('06 three source load', (u12 + u10 + 2 / conductance)**2 / 2, 40.5)
    check('06 source conversion', 12 / 2, 6)
    uoc, req = (12 / 2 + 10 / 1) / (1 / 2 + 1), 1 / (1 / 2 + 1)
    check('07 port parameters', [uoc, req, uoc / req], [32 / 3, 2 / 3, 16])
    check('07 max power', uoc**2 / (4 * req), 128 / 3)
    for rl in [2, 2 / 3]:
        u = uoc * rl / (req + rl)
        il = u / rl
        source_power = 12 * (12 - u) / 2 + 10 * (10 - u)
        efficiency = u * il / source_power
        expect = 8 / 11 if rl == 2 else 32 / 65
        check('07 actual efficiency RL=%s' % rl, efficiency, expect)
    check('07 reciprocal transfer', np.linalg.inv(np.array([[2, -1], [-1, 2]], float)),
          np.array([[2, 1], [1, 2]]) / 3)
    for a in [100, 1000, 10000, 100000, 1000000]:
        un, uo = solve('08 finite gain A=%d' % a, [[1 / 1000 + 1 / 10000, -1 / 10000],
                                                [a, 1]], [.5 / 1000, 0],
                       [.5 * 10000 / (10000 + 1000 * (1 + a)),
                        -a * .5 * 10000 / (10000 + 1000 * (1 + a))])
        check('08 error formula A=%d' % a, abs(uo + 5) / 5, 11 / (a + 11))
    ratio, ui = 2, 1.1
    u1 = .3
    check('08 subtract matched', (1 + ratio) * 2 / 3 * ui - ratio * u1, 1.6)
    check('08 subtract mismatched', (1 + ratio) * 1 / 3 * ui - ratio * u1, .5)
    check('08 follower divider load', [10 * (5000 * 5000 / 10000) / 7500, 5], [10 / 3, 5])


def dynamic():
    print('=== 09-12 initial states and independent differential equations ===')
    check('09 C slope current A', 2e-6 * 10 / .005, .004)
    check('09 L slope voltage V', .005 * 2 / .004, 2.5)
    check('09 storage J', [.5 * 100e-6 * 100, .5 * .004 * 4], [.005, .008])
    check('09 initial nonzero charging energies J', [1e-6 * 5 * (5 - 2),
          .5 * 1e-6 * (25 - 4), .5 * 1e-6 * (5 - 2)**2], [15e-6, 10.5e-6, 4.5e-6])
    tau = .002
    t = np.linspace(0, .01, 1001)
    uc = 6 * np.exp(-t / tau)
    check('10 differential equation', tau * (-uc / tau) + uc, np.zeros_like(t))
    check('10 initial RC', [uc[0], -uc[0] / 2000, uc[0] / 2], [6, -.003, 3])
    check('10 RL', [.012 / 12, -12 * 4], [.001, -48])
    uc = 6 - 2 * np.exp(-t / tau)
    ua = (6 + uc) / 2
    ic = (ua - uc) / 1000
    check('11 state equation', 1e-6 * 2 / tau * np.exp(-t / tau), ic)
    check('11 KCL', (ua - 12) / 2000 + ua / 2000 + ic, np.zeros_like(t))
    check('11 correct decomposition', 4 * np.exp(-t / tau) + 6 * (1 - np.exp(-t / tau)), uc)
    # 矩形电流脉冲给并联RC，解析峰值用于独立核对极限。
    c, r, q = 1e-6, 2000, 1e-6
    for width in [4e-6, 2e-6, 1e-6, .5e-6]:
        peak = q / width * r * (-np.expm1(-width / (r * c)))
        assert 0 < peak < q / c
        print('11 pulse_width_s=%g peak_V=%.9f' % (width, peak))
    check('11 impulse jump', q / c, 1)
    l, c, u0 = .05, 20e-6, 10
    omega = 1 / np.sqrt(l * c)
    for r in [28, 100, 125]:
        alpha = r / (2 * l)
        roots = np.roots([1, 2 * alpha, omega**2])
        check('12 roots R=%g' % r, [sum(roots), np.prod(roots)], [-2 * alpha, omega**2])
    check('12 discriminant', 280**2 - 1000**2, -921600)
    wd = 960
    u = np.exp(-280 * t) * (10 * np.cos(wd * t) + 35 / 12 * np.sin(wd * t))
    du = -125000 / 12 * np.exp(-280 * t) * np.sin(wd * t)
    ddu = -125000 / 12 * np.exp(-280 * t) * (wd * np.cos(wd * t) - 280 * np.sin(wd * t))
    check('12 original second order residual', l * c * ddu + 28 * c * du + u, np.zeros_like(t))
    check('12 initial slope with nonzero current', -.1 / c, -5000)
    print('12 exact first_min_V=%.9f second_max_V=%.9f' %
          (-10 * np.exp(-280 * np.pi / wd), 10 * np.exp(-280 * 2 * np.pi / wd)))


def frequency():
    pass  # 阅读后续各讲后在此补独立验证，不用旧打印当证明。


def text_check():
    issues = []
    for n in range(1, 27):
        path, = ROOT.glob('%02d_*.md' % n)
        s = path.read_text(encoding='utf-8')
        head = '\n'.join(s.splitlines()[:50])
        for slot in ['**前置**', '**预计时间**', '**一句话定位**', '**本讲回答什么**',
                     '**本讲目标', '**怎么学这一讲**', '**这一讲有真实验证**', '目标达成']:
            if slot not in head:
                issues.append('%02d缺开头:%s' % (n, slot))
        for slot in ['## 本讲怎么走', '## 本讲小结', '## 掌握度自测', '## 作业']:
            if slot not in s:
                issues.append('%02d缺:%s' % (n, slot))
        assert '<details' not in s, path
        assert s.count('$$') % 2 == 0 and s.count('```') % 2 == 0, path
        images = re.findall(r'!\[[^\]]*\]\(([^)]+)\)', s)
        for image in images:
            assert (path.parent / image).is_file(), (path.name, image)
        # 按题目容器检查自足，不把正当参考文献或正文呼应误报成例题。
        for line in s.splitlines():
            if re.match(r'\*\*Q\d+\.', line) and re.search('同上|同Q|同 Q|承接 Q|对 Q|在 Q|把 Q|同参数', line):
                issues.append('%02d题头:%s' % (n, line))
    for issue in issues:
        print('[TODO]', issue)
    print('结构/题头待改项=', len(issues))
    return issues


def readonly_legacy(lectures):
    # 补跑已归档数字；绘图保存屏蔽，绝不改归档脚本和图。
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.figure
    import matplotlib.pyplot as plt
    import schemdraw
    scripts = sorted(ROOT.joinpath('scripts').glob('lec[0-9][0-9]-*.py'))
    for path in scripts:
        n = int(path.name[3:5])
        if n not in lectures or n == 26 or 'reconstruction' in path.name:
            continue
        source = path.read_text(encoding='utf-8')
        # 防止旧脚本里隐藏其他持久写入，不执行有非绘图写接口的脚本。
        tree = ast.parse(source)
        unsafe = {'write_text', 'write_bytes', 'to_csv', 'savefig', 'dump', 'savetxt'}
        other_writes = [x for x in ast.walk(tree) if isinstance(x, ast.Call)
                        and isinstance(x.func, ast.Attribute) and x.func.attr in unsafe - {'savefig'}]
        if other_writes:
            print('[SKIP] 非绘图写接口:', path.name)
            continue
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer), patch.object(schemdraw.Drawing, 'save', lambda *a, **k: None), \
                patch.object(matplotlib.figure.Figure, 'savefig', lambda *a, **k: None):
            runpy.run_path(str(path), run_name='__verified_legacy__')
        plt.close('all')
        print('[LEGACY numeric executed, image saving disabled]', path.name)
        print(buffer.getvalue()[-600:])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--legacy', action='store_true')
    parser.add_argument('--strict-text', action='store_true')
    args = parser.parse_args()
    started = perf_counter()
    algebra()
    dynamic()
    frequency()
    problems = text_check()
    if args.strict_text:
        assert not problems
    if args.legacy:
        readonly_legacy(set(range(1, 26)))
    print('独立检查通过=%d; 耗时=%.3fs' % (COUNT, perf_counter() - started))
