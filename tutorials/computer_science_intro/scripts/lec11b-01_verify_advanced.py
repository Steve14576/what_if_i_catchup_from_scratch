# 规模纪律：八组小实验，目标 < 5 秒。
# 第 11 讲延伸模块（11b，Python 进阶与底层原理）正文引用的全部行为断言。
#   EXP1 四种内置容器的基本行为
#   EXP2 id() 与别名
#   EXP3 浅拷贝与深拷贝
#   EXP4 try/except 捕获异常
#   EXP5 模块与 import（标准库）
#   EXP6 class 与 __init__
#   EXP7 底层：小整数缓存与 id()
#   EXP8 底层：字节码与性能量级
import dis
import io
import sys
import time

T0 = time.perf_counter()

print("=== EXP1: 四种内置容器的基本行为 ===")
lst = [3, 1, 2]
tup = (3, 1, 2)
dic = {"a": 1, "b": 2}
st = {3, 1, 2, 2, 1}
print(f"列表 {lst} 可变；元组 {tup} 不可变")
print(f"字典 {dic}；集合 {st}（自动去重且无序）")
print(f"集合运算：{ {1,2,3} | {3,4} } 并集，{ {1,2,3} & {3,4} } 交集")
print("check -> " + str(len(st) == 3 and (1, 2)[0] == 1))

print()
print("=== EXP2: id() 与别名 ===")
a = [1, 2, 3]
b = a
c = [1, 2, 3]
print(f"id(a)={id(a)}，id(b)={id(b)}，id(c)={id(c)}")
print(f"a is b -> {a is b}；a is c -> {a is c}；a == c -> {a == c}")
b.append(4)
print(f"b.append(4) 之后 a = {a}，c = {c}")
print("check -> " + str(a is b and a is not c and a == [1, 2, 3, 4] and c == [1, 2, 3]))

print()
print("=== EXP3: 浅拷贝与深拷贝 ===")
import copy

orig = [[1, 2], [3, 4]]
shallow = copy.copy(orig)
deep = copy.deepcopy(orig)
orig[0].append(99)
print(f"原对象 {orig}")
print(f"浅拷贝 {shallow}（内层跟着变）")
print(f"深拷贝 {deep}（内层不变）")
print("check -> " + str(shallow[0] == [1, 2, 99] and deep[0] == [1, 2]))

print()
print("=== EXP4: try/except 捕获异常 ===")
def safe_div(x, y):
    try:
        return x / y
    except ZeroDivisionError:
        return "除数不能为 0"


print(f"safe_div(6, 3) = {safe_div(6, 3)}")
print(f"safe_div(6, 0) = {safe_div(6, 0)}")
print("check -> " + str(safe_div(6, 3) == 2.0 and safe_div(6, 0) == "除数不能为 0"))

print()
print("=== EXP5: 模块与 import（标准库） ===")
import math
import statistics

print(f"math.sqrt(16) = {math.sqrt(16)}")
print(f"statistics.mean([1,2,3,4]) = {statistics.mean([1, 2, 3, 4])}")
print(f"sys.version 开头 = {sys.version.split()[0]}")
print("check -> " + str(math.sqrt(16) == 4.0 and statistics.mean([1, 2, 3, 4]) == 2.5))

print()
print("=== EXP6: class 与 __init__ ===")
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def dist(self):
        return (self.x ** 2 + self.y ** 2) ** 0.5


p = Point(3, 4)
print(f"p.x={p.x}，p.y={p.y}，p.dist()={p.dist()}")
print("check -> " + str(p.dist() == 5.0))

print()
print("=== EXP7: 对象标识与整数缓存 ===")
x, y = 100, 100
p, q = int("1000"), int("1000")
print(f"x=100, y=100 -> x is y：{x is y}（小整数被缓存）")
print(f"p=int('1000'), q=int('1000') -> p is q：{p is q}（运行时构造的两个对象）")
print(f"但 p == q：{p == q}")
print("结论：比较整数必须用 ==，is 判断的是“是不是同一个对象”，不可靠")
print("check -> " + str(x is y and p == q and p is not q))

print()
print("=== EXP8: 字节码与性能量级 ===")
buf = io.StringIO()
dis.dis("x = 1 + 2", file=buf)
lines = [ln for ln in buf.getvalue().splitlines() if ln.strip()]
print(f"x = 1 + 2 编译出的字节码指令数：{len(lines)}")
print("前几行：")
for ln in lines[:4]:
    print("   " + ln)

n = 200_000
t1 = time.perf_counter()
s1 = ""
for i in range(n):
    s1 += "a"
t2 = time.perf_counter()
s2 = "".join(["a"] * n)
t3 = time.perf_counter()
print(f"循环拼接 {t2 - t1:.4f}s；join 一次性拼接 {t3 - t2:.4f}s")
print("check -> " + str(len(s1) == n and len(s2) == n and (t3 - t2) < (t2 - t1)))

print()
print("=== EXP9: 就地修改 vs 返回新对象 ===")
lst = [3, 1, 2]
r = lst.sort()                       # 就地排序，返回 None
print(f"lst.sort() 的返回值 = {r!r}；调用后 lst = {lst}")
new = sorted([3, 1, 2])              # 返回新列表
print(f"sorted() 的返回值 = {new}；原列表不变")
s = "abc"
print(f"'abc'.upper() 返回 {s.upper()!r}；原字符串 {s!r} 不变（不可变）")
print("check -> " + str(r is None and lst == [1, 2, 3] and new == [1, 2, 3] and s == "abc"))

print()
print("=== EXP10: 三种浅拷贝写法 ===")
import copy as _copy

orig = [[1, 2], [3, 4]]
a1, a2, a3 = orig[:], list(orig), _copy.copy(orig)
print(f"切片 orig[:] 与原对象同一吗：{a1 is orig}")
print(f"list(orig) 与 orig[:] 同一吗：{a2 is a1}")
print(f"copy.copy(orig) 与 orig[:] 同一吗：{a3 is a1}")
orig[0].append(99)
print(f"改内层后：切片 {a1}，list() {a2}，copy.copy {a3}")
print("check -> " + str(a1 is not orig and a2 is not a1 and a3 is not a1
                          and a1[0] == [1, 2, 99]))

print()
print("=== EXP11: 作用域 LEGB ===")
x = "全局"

def outer():
    x = "外层"

    def inner():
        x = "内层"
        return x

    return inner() + "/" + x


print(f"inner 里的 x = 内层；outer 里的 x = 外层；模块里的 x = 全局")
print(f"outer() 返回 = {outer()}；模块级 x = {x}")
print("check -> " + str(outer() == "内层/外层" and x == "全局"))

print()
print("=== EXP12: 函数、绑定方法与万物皆对象 ===")
class P2:
    def __init__(self, v):
        self.v = v

    def show(self):
        return f"v={self.v}"


p2 = P2(7)
print(f"P2.show 是普通函数：{P2.show}")
print(f"p2.show 是绑定方法：{p2.show}")
print(f"P2.show(p2) 与 p2.show() 结果一致：{P2.show(p2) == p2.show()}")
print(f"type(3) = {type(3)}；type(int) = {type(int)}；type(type) = {type(type)}")
print("check -> " + str(P2.show(p2) == p2.show() == "v=7" and type(3) is int
                          and type(int) is type))

print()
print("=== EXP13: 显式优于隐式——self 与实例属性 ===")
import contextlib
import io as _io

# import this 会把整首诗打印出来，这里静音导入；它的 s 是 ROT13 编码的原文
_buf = _io.StringIO()
with contextlib.redirect_stdout(_buf):
    import this as _zen

_rot = {}
for _c in (65, 97):
    for _i in range(26):
        _rot[chr(_i + _c)] = chr((_i + 13) % 26 + _c)
_decoded = "".join(_rot.get(ch, ch) for ch in _zen.s)
zen_lines = [ln for ln in _decoded.splitlines() if "xplicit" in ln]
print("The Zen of Python 里相关的两行：")
for ln in zen_lines:
    print("   " + ln)


class Demo:
    kind = "类属性"            # 类体里直接赋值 -> 类属性，所有实例共享

    def __init__(self, x):
        self.x = x             # 只有对实例赋值才创建实例属性


d1, d2 = Demo(1), Demo(2)
print(f"Demo.kind = {Demo.kind!r}；d1.kind = {d1.kind!r}（取到类属性）")
print(f"d1.x = {d1.x}，d2.x = {d2.x}（各自独立的实例属性）")
d1.kind = "改了"
print(f"d1.kind 改成 {d1.kind!r} 后，d2.kind 仍是 {d2.kind!r}，Demo.kind 仍是 {Demo.kind!r}")


class Rect:
    def __init__(self, user_id, w, h):
        self.id = user_id       # 参数名与属性名不同
        self.area = w * h       # 属性是算出来的，参数里根本没有这个值


r = Rect("u_7", 3, 4)
print(f"Rect：id={r.id!r}（参数叫 user_id），area={r.area}（由 w*h 算出）")
print("check -> " + str(any("Explicit is better than implicit" in ln for ln in zen_lines)
                          and d1.kind == "改了" and d2.kind == "类属性"
                          and r.id == "u_7" and r.area == 12))

print()
print("=== EXP14: raise、异常传播、__name__、推导式、哈希、迭代器、闭包 ===")


def check_age(age):
    if age < 0:
        raise ValueError("年龄不能为负")
    return age


def outer_call(age):
    return check_age(age)          # 这里不接异常，让它往上传


try:
    outer_call(-1)
except ValueError as e:
    print(f"外层接住了深层抛出的异常：{e}")

print(f"本模块的 __name__ = {__name__!r}")

nums = [1, 2, 3, 4, 5]
print(f"列表推导 {[x * 2 for x in nums if x > 2]}")
print(f"字典推导 {{x: x * x for x in nums}}")
print(f"集合推导 {{x % 2 for x in nums}}")

print(f"hash('abc') = {hash('abc')}；hash(5) = {hash(5)}")
try:
    hash([1, 2])
except TypeError as e:
    print(f"列表不可哈希：{e}")

it = iter(nums)
print(f"iter(nums) 得到 {type(it).__name__}；next() 依次取 {next(it)} {next(it)}")


def gen():
    yield 1
    yield 2
    return


g = gen()
print(f"生成器 {type(g).__name__}；next 两次得 {next(g)}、{next(g)}")


def make_counter():
    n = 0

    def inc():
        nonlocal n
        n += 1
        return n

    return inc


c = make_counter()
vals = [c(), c(), c()]
print(f"闭包计数器：{vals[0]} {vals[1]} {vals[2]}")
print("check -> " + str([x * 2 for x in nums if x > 2] == [6, 8, 10]
                          and __name__ == "__main__" and vals == [1, 2, 3]))

print()
print(f"runtime={time.perf_counter() - T0:.3f}s")
