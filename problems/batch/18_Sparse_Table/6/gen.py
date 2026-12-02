# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(180006)
MAXN, MAXQ, MAXV = 500_000, 200_000, 10**9
tests = []


def ri(lo, hi):
    return lo + int(random.random() * (hi - lo + 1))


def add(k, s, qs):
    n, q = len(s), len(qs)
    assert 1 <= k <= n <= MAXN and 1 <= q <= MAXQ
    assert all(1 <= v <= MAXV for v in s)
    assert all(1 <= l <= r <= n for l, r in qs)
    t = f"{n} {k} {q}\n" + " ".join(map(str, s)) + "\n" + "".join(f"{l} {r}\n" for l, r in qs)
    assert len(t) <= 3_100_000
    tests.append(t)


def rnd_q(n):
    l = ri(1, n)
    return (l, ri(l, n))


def long_q(n):
    l = ri(1, max(1, n // 10))
    return (l, ri(max(l, n - n // 10), n))


def near_k(n, k):
    ln = max(1, min(n, k + ri(-2, 3)))
    l = ri(1, n - ln + 1)
    return (l, l + ln - 1)


def queries(n, k, q, long_frac, near_frac=0.1):
    res = []
    for _ in range(q):
        x = random.random()
        res.append(near_k(n, k) if x < near_frac else long_q(n) if x < near_frac + long_frac else rnd_q(n))
    return res


add(3, [4, 8, 6, 2, 9, 7, 5], [(1, 7), (1, 4), (2, 5), (3, 4)])
add(1, [3, 1, 4, 1], [(1, 4), (2, 2), (4, 4)])
add(1, [MAXV], [(1, 1)])
add(4, [5, 5, 5, 1, 5, 5, 5, 5], [(1, 8), (1, 7), (2, 7), (5, 8), (1, 3)])
add(2, [6, 2, 7, 7, 1, 8, 3, 9], [(1, 8), (1, 2), (2, 3), (5, 8), (3, 4), (8, 8)])

for k in (1, 2, 5, 10):
    s = [ri(1, 20) for _ in range(10)]
    add(k, s, [(l, r) for l in range(1, 11) for r in range(l, 11)])
s = [ri(1, 1000) for _ in range(300)]
add(7, s, queries(300, 7, 500, 0.3, 0.3))
s = [ri(1, MAXV) for _ in range(2000)]
add(40, s, queries(2000, 40, 2000, 0.3, 0.3))
s = [ri(1, MAXV) for _ in range(2000)]
add(2000, s, queries(2000, 2000, 2000, 0.3, 0.3))

N2 = 200_000
s = [MAXV] * N2
add(N2 // 3, s, queries(N2, N2 // 3, 50_000, 0.8))
s = list(range(1, N2 + 1))
add(1000, s, queries(N2, 1000, 130_000, 0.8))


def strong_runs(n, k, runs):
    s = [1] * n
    for i in range(runs):
        ln = min(n, k + ri(0, k + 2))
        edge = n // 8
        lo = ri(1, edge) if i % 4 == 0 else ri(n - edge, n) if i % 4 == 1 else ri(1, n)
        lo = max(1, min(lo, n - ln + 1))
        d = ri(2, 9)
        for x in range(lo - 1, lo - 1 + ln):
            s[x] = d
    return s


def weak_points(n, cnt):
    s = [9] * n
    for _ in range(cnt):
        s[ri(0, n - 1)] = ri(1, 8)
    return s


N = MAXN
BIGQ = 140_000
for k, runs in ((1, 300), (2, 300), (3, 200), (5, 200), (30, 120), (300, 60)):
    add(k, strong_runs(N, k, runs), queries(N, k, BIGQ, 0.9, 0.05))
for k in (50, 700, 2000, 5000):
    add(k, weak_points(N, 3 * N // k), queries(N, k, BIGQ, 0.9, 0.05))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
