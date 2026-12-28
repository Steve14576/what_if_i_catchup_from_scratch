# lec07-01_verify_python.py
# 规模纪律：目标 < 1 秒。验证第 07 讲：变量、运算符、类型、货币转换、错误信息。
def convert_currency(amount, rate):
    return amount * rate

def main():
    print("=== EXP1 hello ===")
    print("Hello, Python")

    print("=== EXP2 variables and types ===")
    a = 3
    b = a
    a = 5
    print("after b=a; a=5 -> a =", a, "b =", b)
    print("type(3) =", type(3).__name__, "type(3.0) =", type(3.0).__name__, "type('3') =", type("3").__name__)

    print("=== EXP3 expressions ===")
    print("2 + 3 * 4 =", 2 + 3 * 4)
    print("7 / 2 =", 7 / 2, "7 // 2 =", 7 // 2, "7 % 2 =", 7 % 2, "2 ** 10 =", 2 ** 10)
    try:
        print("3" + "4")
    except TypeError as e:
        print("string + string =", "3" + "4")
    try:
        "3" + 4
    except TypeError as e:
        print("'3' + 4 ->", type(e).__name__, ":", e)
    print("int('3') + 4 =", int("3") + 4)

    print("=== EXP4 currency conversion ===")
    amount = 100.0
    rate = 7.12
    print(f"{amount} USD * {rate} = {convert_currency(amount, rate):.2f} CNY")

    print("=== EXP5 debugging: read the error ===")
    try:
        total = 10 + "5"
    except TypeError as e:
        print("TypeError message:", str(e).split(":")[0])

if __name__ == "__main__":
    main()
