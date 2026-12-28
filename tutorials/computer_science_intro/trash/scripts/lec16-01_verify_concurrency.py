# lec14-01_verify_concurrency.py
# 规模纪律：目标 < 3 秒。验证第 14 讲：竞态条件、互斥锁、信号量/死锁最小模拟。
import threading
import time

def race_trial(use_lock, n=200000):
    shared = [0]
    lock = threading.Lock()
    def worker():
        for _ in range(n):
            if use_lock:
                with lock:
                    shared[0] += 1
            else:
                value = shared[0]
                time.sleep(0)
                shared[0] = value + 1
    threads = [threading.Thread(target=worker) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return shared[0]

def main():
    print("=== EXP1 race condition vs lock ===")
    for trial in range(3):
        r = race_trial(False, n=20000)
        print(f"no lock trial {trial}: final={r} expect {40000} lost={40000 - r}")
    for trial in range(3):
        r = race_trial(True, n=20000)
        print(f"with lock trial {trial}: final={r} expect 40000 ok={r == 40000}")

    print("=== EXP2 semaphore mutual exclusion (conceptual simulation) ===")
    class Semaphore:
        def __init__(self, value):
            self.value = value
            self.lock = threading.Lock()
        def acquire(self):
            while True:
                with self.lock:
                    if self.value > 0:
                        self.value -= 1
                        return
        def release(self):
            with self.lock:
                self.value += 1
    sem = Semaphore(1)
    counter = 0
    def inc_sem():
        nonlocal counter
        for _ in range(5000):
            sem.acquire()
            counter += 1
            sem.release()
    ts = [threading.Thread(target=inc_sem) for _ in range(2)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print("semaphore counter =", counter, "expect 10000")

    print("=== EXP3 deadlock demo ===")
    lock_a = threading.Lock()
    lock_b = threading.Lock()
    result = {"deadlocked": False}
    def deadlock_worker(first, second, name):
        first.acquire()
        time.sleep(0.05)
        got = second.acquire(timeout=0.1)
        if not got:
            result["deadlocked"] = True
        else:
            second.release()
        first.release()
    t1 = threading.Thread(target=deadlock_worker, args=(lock_a, lock_b, "t1"))
    t2 = threading.Thread(target=deadlock_worker, args=(lock_b, lock_a, "t2"))
    t1.start(); t2.start(); t1.join(); t2.join()
    print("deadlock detected =", result["deadlocked"], "(expect True: one thread timed out waiting for the other lock)")

if __name__ == "__main__":
    main()
