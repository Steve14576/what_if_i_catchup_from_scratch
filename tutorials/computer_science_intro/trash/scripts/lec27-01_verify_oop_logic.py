# lec25-01_verify_oop_logic.py
# 规模纪律：目标 < 1 秒。验证第 25 讲：类/对象/继承/多态/封装，以及简单逻辑规则推演（类 Prolog）。
class BankAccount:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self._balance = balance          # convention: internal/private by underscore

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self._balance += amount

    def withdraw(self, amount):
        if amount > self._balance:
            raise ValueError("insufficient funds")
        self._balance -= amount

    def balance(self):
        return self._balance

    def __str__(self):
        return f"Account({self.owner}, {self._balance})"

class SavingsAccount(BankAccount):
    def __init__(self, owner, balance=0, rate=0.02):
        super().__init__(owner, balance)
        self.rate = rate

    def add_interest(self):
        self.deposit(self._balance * self.rate)

def demo_oop():
    print("=== EXP1 class, object, encapsulation ===")
    acc = BankAccount("Alice", 100)
    acc.deposit(50)
    try:
        acc.withdraw(500)
    except ValueError as e:
        print("withdraw 500 ->", e)
    print(acc, "balance =", acc.balance())
    print("balance attribute is internal by convention:", hasattr(acc, "_balance"))

    print("=== EXP2 inheritance and polymorphism ===")
    accounts = [BankAccount("Bob", 200), SavingsAccount("Cara", 1000, 0.05)]
    for a in accounts:
        print(a)
    sav = accounts[1]
    sav.add_interest()
    print("after 5% interest:", sav)
    print("SavingsAccount is BankAccount ->", isinstance(sav, BankAccount))

def logic_demo():
    print("=== EXP3 logic rules (Prolog-like backward chaining) ===")
    facts = [("parent", "tom", "bob"), ("parent", "bob", "ann"),
             ("parent", "bob", "pat"), ("parent", "pat", "jim")]

    def parent(x, y):
        return ("parent", x, y) in facts

    def grandparent(x, z):
        # rule: grandparent(X,Z) :- parent(X,Y), parent(Y,Z)
        for y in ["tom", "bob", "ann", "pat", "jim"]:
            if parent(x, y) and parent(y, z):
                return True
        return False

    def grandchildren(x):
        return [z for z in ["tom", "bob", "ann", "pat", "jim"] if grandparent(x, z)]

    print("grandparent(tom, ann) ->", grandparent("tom", "ann"))
    print("grandparent(tom, pat) ->", grandparent("tom", "pat"))
    print("grandparent(tom, jim) ->", grandparent("tom", "jim"))
    print("grandchildren of tom:", grandchildren("tom"))
    print("grandchildren of bob:", grandchildren("bob"))

if __name__ == "__main__":
    demo_oop()
    logic_demo()
