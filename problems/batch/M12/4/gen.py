# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(521204)
MAXN, MAXS = 200000, 10 ** 9
R = random.random
tests = []


def ri(lo, hi):
    return lo + int(R() * (hi - lo + 1))


def add(s):
    n = len(s)
    assert 1 <= n <= MAXN
    assert min(s) >= 0 and max(s) <= MAXS and all(isinstance(x, int) for x in s)
    tests.append(f"{n}\n" + " ".join(map(str, s)) + "\n")


def rnd(n, lo, hi):
    return [ri(lo, hi) for _ in range(n)]


def alternate(n):
    return [ri(9 * 10 ** 8, MAXS) if i % 2 else ri(0, 10 ** 8) for i in range(n)]


def rising(n, noise):
    step = MAXS // n
    return [min(MAXS, i * step + ri(0, noise)) for i in range(n)]


def pairs_down(n):
    return [MAXS - (i // 2) * 3000 for i in range(n)]


def cluster(n):
    return [ri(500, 502) if R() < 0.7 else ri(0, MAXS) for _ in range(n)]


def sawtooth(n, run):
    return [(i % run) * 1000 + ri(0, 999) for i in range(n)]


add([10, 17, 2, 10, 7, 11])
add([4, 16, 8, 11, 4])
add([1, 3, 0, 15, 7, 14, 11, 1])
add([0])
add([2, 1, 15, 6, 11, 17, 14, 6])

add([5, 5])
add([0, MAXS, MAXS])
add(rnd(10, 0, 5))
add(rnd(30, 0, 10))
add(rnd(100, 0, 3))
add(rnd(1000, 0, MAXS))
add(rnd(5000, 0, 50))
add(rising(20000, 10 ** 6)[::-1])

add(rnd(MAXN, 0, MAXS))
add(rnd(MAXN, 0, 100))
add([MAXS] * MAXN)
add(rising(MAXN, 0))
add(rising(MAXN, 0)[::-1])
add(alternate(MAXN))
add(rnd(MAXN, 0, 3))
add(rising(MAXN - 1, 10 ** 5))
add(pairs_down(MAXN - 2))
add(cluster(MAXN))
add(sawtooth(MAXN, 700))
add(rnd(MAXN - 1, 0, MAXS))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
