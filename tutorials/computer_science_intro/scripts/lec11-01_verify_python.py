# 规模纪律：八组小实验，目标 < 2 秒。
# 第 11 讲（数据与程序设计：Python 入门）正文引用的全部行为断言。
#   EXP1 变量赋值与名字绑定
#   EXP2 基本类型与 type()
#   EXP3 整数是任意精度（不溢出）
#   EXP4 浮点是双精度（0.1+0.2 != 0.3）
#   EXP5 整除与取余（含负数）
#   EXP6 字符串与列表的索引、切片、长度
#   EXP7 字符串是 Unicode 序列
#   EXP8 可变默认参数陷阱
import time

T0 = time.perf_counter()

print("=== EXP1: 变量赋值与名字绑定 ===")
a = 5
b = a
a = 6
print(f"a=5; b=a; a=6 之后：a={a}，b={b}")
print("check -> " + str(a == 6 and b == 5))

print()
print("=== EXP2: 基本类型与 type() ===")
vals = [5, 5.0, True, "5", None]
for v in vals:
    print(f"{v!r:>8} 的类型是 {type(v).__name__}")
print("check -> " + str(type(True).__name__ == "bool" and True + 1 == 2))

print()
print("=== EXP3: 整数是任意精度 ===")
big = 2 ** 100
print(f"2**100 = {big}")
print(f"位数（十进制）= {len(str(big))}")
print("check -> " + str(big == 1267650600228229401496703205376))

print()
print("=== EXP4: 浮点是双精度 ===")
s = 0.1 + 0.2
print(f"0.1 + 0.2 = {s!r}")
print(f"与 0.3 相等吗：{s == 0.3}")
print(f"abs(0.1+0.2-0.3) = {abs(s - 0.3):.20f}")
print("check -> " + str(s != 0.3 and abs(s - 0.3) < 1e-9))

print()
print("=== EXP5: 整除与取余（含负数） ===")
for x, y in [(7, 2), (-7, 2), (7, -2), (-7, -2)]:
    print(f"{x} // {y} = {x // y}；{x} % {y} = {x % y}；"
          f"验证 {x // y}*{y}+{x % y} = {x // y * y + x % y}")
print("check -> " + str(-7 // 2 == -4 and -7 % 2 == 1))

print()
print("=== EXP6: 字符串与列表的索引、切片、长度 ===")
s = "abcdef"
lst = [10, 20, 30, 40, 50]
print(f"s={s!r}，len={len(s)}，s[0]={s[0]!r}，s[-1]={s[-1]!r}，s[1:4]={s[1:4]!r}")
print(f"lst={lst}，len={len(lst)}，lst[0]={lst[0]}，lst[-1]={lst[-1]}，lst[1:4]={lst[1:4]}")
print("check -> " + str(s[1:4] == "bcd" and lst[1:4] == [20, 30, 40]))

print()
print("=== EXP7: 字符串是 Unicode 序列 ===")
t = "中文ab"
print(f"{t!r} 的字符数 len = {len(t)}")
print(f"编码成 UTF-8 的字节数 = {len(t.encode('utf-8'))}")
print(f"逐字符：{[c for c in t]}")
print("check -> " + str(len(t) == 4 and len(t.encode("utf-8")) == 8))

print()
print("=== EXP8: 可变默认参数陷阱 ===")
def bad(item, box=[]):
    box.append(item)
    return box


r1 = bad(1)
r2 = bad(2)
print("第一次调用 bad(1) ->", r1)
print("第二次调用 bad(2) ->", r2)
print(f"两次返回的是同一个列表吗：{r1 is r2}")
print("check -> " + str(r1 is r2 and r2 == [1, 2]))

print()
print(f"runtime={time.perf_counter() - T0:.3f}s")
