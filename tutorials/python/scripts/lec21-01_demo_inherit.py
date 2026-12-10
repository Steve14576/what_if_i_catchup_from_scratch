"""第 21 讲验证脚本：继承 / super / MRO / 多态 / 魔术方法 / property / dataclass。

规模纪律：纯内存操作，< 1 秒。
运行：uv run python tutorials/python/scripts/lec21-01_demo_inherit.py

讲义里引用的每一条输出都来自本脚本。
"""

import dataclasses
import sys
from dataclasses import dataclass, field

WIDTH = 70


def section(title: str) -> None:
    print("=" * WIDTH)
    print(title)
    print("=" * WIDTH)


class Account:
    """父类：与第 20 讲同款，略去流水。"""

    bank = "校园银行"

    def __init__(self, owner: str, balance: int = 0) -> None:
        self.owner = owner
        self.balance = balance

    def withdraw(self, amount: int) -> None:
        if amount > self.balance:
            raise ValueError(f"余额不足: {self.balance} < {amount}")
        self.balance -= amount

    def info(self) -> str:
        return f"{self.bank} | {self.owner} | {self.balance}"


class SavingsAccount(Account):
    """子类：多了利率；覆盖 info 展示继承与扩展。"""

    def __init__(self, owner: str, balance: int = 0, rate: float = 0.02) -> None:
        super().__init__(owner, balance)
        self.rate = rate


class NoSuperAccount(Account):
    """反面：重写 __init__ 只做自己的事，忘了调 super。"""

    def __init__(self, owner: str, balance: int = 0) -> None:
        self.rate = 0.01


class FeeAccount(Account):
    """子类：取款收手续费，用于多态演示。"""

    FEE = 2

    def withdraw(self, amount: int) -> None:
        super().withdraw(amount + self.FEE)


class Diamond:
    def who(self) -> str:
        return "Diamond"


@dataclasses.dataclass
class Point:
    x: int
    y: int


@dataclass(frozen=True)
class Config:
    host: str = "localhost"
    port: int = 8000


def main() -> None:
    section("1. 继承到底继承了什么")
    s = SavingsAccount("张三", 100, rate=0.03)
    print(f"  issubclass(SavingsAccount, Account) = {issubclass(SavingsAccount, Account)}")
    print(f"  isinstance(s, Account)              = {isinstance(s, Account)}")
    print(f"  子类 __dict__（新东西）             = {list(SavingsAccount.__dict__)}")
    print(f"  s.info()（继承来的方法）            = {s.info()}")
    print(f"  s.bank（继承来的类属性）            = {s.bank}")
    print(f"  s.__dict__                          = {s.__dict__}")
    print("  预期: 类属性与方法都在父类上，子类 __dict__ 只列新增；实例 __dict__ 只装实例属性。")

    section("2. 重写 __init__ 忘了调 super：错不在构造，在第一次使用")
    bad = NoSuperAccount("李四", 100)
    print(f"  构造没有报错：bad.__dict__ = {bad.__dict__}")
    try:
        bad.info()
    except AttributeError as exc:
        print(f"  第一次调用继承方法才抛   = AttributeError: {exc}")
    ok = SavingsAccount("王五", 100)
    print(f"  调了 super 的版本 ok.info() = {ok.info()}")
    print("  预期: 子类重写 __init__ 后必须 super().__init__(...)；漏调则父类负责的字段永远没建，")
    print("        错误不在创建时出现，而延迟到第一次用到那个字段。")

    section("3. super 是 MRO 的下一个，不只是“父类”")
    s2 = SavingsAccount("赵六")
    print(f"  SavingsAccount.__mro__ = {[c.__name__ for c in SavingsAccount.__mro__]}")
    print(f"  s2.info()（super 调好了父类字段） = {s2.info()}")
    print("  预期: MRO 是 SavingsAccount → Account → object；多继承时 super 按这个顺序走。")

    section("4. 多重继承：菱形与 C3 线性化")
    class A:
        def who(self) -> str:
            return "A"

    class B(A):
        pass

    class C(A):
        pass

    class D(B, C):
        pass

    print(f"  D.__mro__ = {[c.__name__ for c in D.__mro__]}")
    print(f"  D().who() = {D().who()}")
    print(f"  who 在 A 的 __dict__ 里被引用几次（应只存一份）: "
          f"{sum('who' in c.__dict__ for c in D.__mro__)}")
    print("  预期: 菱形继承下 D 先查 B 再查 C 再查 A，A 只在链条末尾出现一次。")

    section("5. 多态：同一个调用，不同行为")
    accounts = [Account("张三", 100), FeeAccount("李四", 100)]
    for acc in accounts:
        before = acc.balance
        acc.withdraw(10)
        print(f"  {type(acc).__name__}: 取 10 实际扣 {before - acc.balance}，余额 {acc.balance}")
    print("  预期: FeeAccount 覆盖了 withdraw（多扣手续费），外层代码不写 if isinstance。")

    section("6. 魔术方法：repr / eq / hash / len")
    p = Point(3, 4)
    print(f"  无 __repr__ 的默认打印   = {repr(object())[:38]}...")
    print(f"  dataclass 自动 __repr__  = {p}")
    q = Point(3, 4)
    print(f"  p == q（按值）           = {p == q}；p is q = {p is q}")
    print(f"  len([1,2,3]) 走 __len__  = {len([1, 2, 3])}")

    class HandEq:
        def __init__(self, x: int) -> None:
            self.x = x

        def __eq__(self, other: object) -> bool:
            return isinstance(other, HandEq) and self.x == other.x

    a, b = HandEq(1), HandEq(1)
    print(f"  手写 __eq__ 后 a == b    = {a == b}")
    try:
        {a: 1}
    except TypeError as exc:
        print(f"  放进字典当键             = TypeError: {exc}")
    print("  预期: 定义 __eq__ 而不定义 __hash__ 后，实例不可哈希（默认 hash 被置 None）。")

    section("7. @property：读起来是属性，赋值有检查")
    class Temp:
        def __init__(self) -> None:
            self._c = 0.0

        @property
        def celsius(self) -> float:
            return self._c

        @celsius.setter
        def celsius(self, value: float) -> None:
            if value < -273.15:
                raise ValueError("低于绝对零度")
            self._c = value

    t = Temp()
    t.celsius = 25.0
    print(f"  t.celsius = {t.celsius}（读时走 getter）")
    try:
        t.celsius = -300.0
    except ValueError as exc:
        print(f"  非法赋值抛               = ValueError: {exc}")
    print(f"  失败后 _c 仍为           = {t._c}")

    section("8. dataclass：把数据类压到十几行")
    cfg = Config("localhost", 8000)
    cfg2 = Config("localhost", 8000)
    print(f"  {cfg}")
    print(f"  cfg == cfg2 = {cfg == cfg2}")
    print(f"  frozen 不可变: ", end="")
    try:
        cfg.port = 9000
    except dataclasses.FrozenInstanceError as exc:
        print(f"FrozenInstanceError: {exc}")

    @dataclass
    class Bag:
        items: list = field(default_factory=list)

    b1, b2 = Bag(), Bag()
    b1.items.append("x")
    print(f"  default_factory 后 b2.items = {b2.items}  ← 不再共享")
    print("  预期: dataclass 自动生成 __init__/__repr__/__eq__；可变默认值要用 default_factory。")


if __name__ == "__main__":
    main()
