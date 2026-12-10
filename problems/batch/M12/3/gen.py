# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(520003)
MAXN = 200000
MAXV = 10 ** 4
tests = []
rnd = random.random


def r(lo, hi):
    return lo + int(rnd() * (hi - lo + 1))


def add(rows):
    n = len(rows)
    assert 1 <= n <= MAXN
    assert min(min(row) for row in rows) >= 1 and max(max(row) for row in rows) <= MAXV
    tests.append(f"{n}\n" + "".join(f"{t} {w}\n" for t, w in rows))


def rand_rows(n, tlo, thi, wlo, whi):
    return [(r(tlo, thi), r(wlo, whi)) for _ in range(n)]


def ratio_rows(n, spread):
    rows = []
    for _ in range(n):
        t = r(1, 3000)
        w = min(MAXV, max(1, 3 * t + r(-spread, spread)))
        rows.append((t, w))
    return rows


def anti_rows(n):
    rows = []
    for _ in range(n):
        t = r(1, MAXV)
        w = min(MAXV, max(1, t + r(-500, 500)))
        rows.append((t, w))
    for i in range(0, n, 997):
        rows[i] = (r(1, 5), r(1, 5))
    return rows


add([(5, 3), (1, 2), (3, 9)])
add([(6, 3), (2, 9), (1, 7), (5, 1)])
add([(MAXV, MAXV)])
add([(4, 5), (2, 5), (7, 5), (1, 5)])
add([(2, 1), (2, 8), (2, 6), (2, 3), (2, 10)])


add([(1, 1)])
add([(3, 4), (3, 4)])
add(rand_rows(6, 1, 10, 1, 10))
add(rand_rows(7, 1, MAXV, 1, MAXV))
add(rand_rows(8, 1, 3, 1, 3))
add(ratio_rows(8, 3))
add([(MAXV, MAXV)] * 9)
add(anti_rows(9))
add(rand_rows(9, 1, 20, 1, 1000))


N = MAXN
add(rand_rows(N, 1, MAXV, 1, MAXV))
add(rand_rows(N, MAXV, MAXV, 1, MAXV))
add([(MAXV, MAXV)] * N)
add(rand_rows(N, 1, MAXV, 1, 1))
add(ratio_rows(N, 50))
add(ratio_rows(N, 2))
add(anti_rows(N))
add(rand_rows(N, 1, MAXV, 1, 5))
rows = rand_rows(N, 1, MAXV, 1, MAXV)
add(sorted(rows, key=lambda x: (-x[1], x[0])))
add(sorted(rows, key=lambda x: (x[1], -x[0])))
add(rand_rows(N, 1, 10, 9000, MAXV))
add(rand_rows(N, 9000, MAXV, 1, 100))
rows = rand_rows(N - 1, 5000, MAXV, 5000, MAXV)
add(rows[:N // 2] + [(1, 2)] + rows[N // 2:])

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
