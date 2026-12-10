# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(48144)
MAXS, MAXV = 200000, 10**9
tests = []


def rand_list(n, lo, hi):
    rnd, span = random.random, hi - lo + 1
    return [lo + int(rnd() * span) for _ in range(n)]


def add(S, v):
    k = len(v)
    assert 1 <= k <= S <= MAXS
    assert all(1 <= x <= MAXV for x in v)
    tests.append(f"{k} {S}\n{' '.join(map(str, v))}\n")


add(9, [105, 125, 45, 130])
add(4, [7, 3])
add(3, [7])
add(3, [5, 8, 6])
add(14, [9, 35, 99, 81, 49])


add(10, [12, 12, 12])
add(14, [1, 1, 1, 1, 100])
add(7, [10**9, 10**9 - 1, 999999998])
add(12, [6, 10, 15, 21])
add(13, [MAXV, 1, 1])
add(11, [30, 45, 60, 75, 90])


add(1000, rand_list(100, 1, MAXV))
add(5000, rand_list(4000, 1, 1000))


S = MAXS
add(S, rand_list(100000, 1, MAXV))
add(S, [MAXV] * 100000)
add(S, [MAXV - 1] * 66667)
add(S, rand_list(50000, MAXV - 1000, MAXV))
add(S, rand_list(150000, 1, 10))
add(S, [MAXV] + rand_list(99999, 1, 1000))
add(S, [int(random.random() ** 3 * (MAXV - 1)) + 1 for _ in range(100000)])
add(S, [1000 * x for x in rand_list(80000, 1, 10**6)])
add(S, rand_list(120000, 1, MAXV))
add(S, rand_list(100000, 1, MAXV))
add(S, [MAXV - (i & 1) for i in range(100000)])
add(S, rand_list(70000, 10**8, MAXV))
add(S, rand_list(130000, 1, 10**6))
add(S, rand_list(S, 1, MAXV))
add(S, [MAXV])
add(S, rand_list(10, 1, MAXV))
add(S, rand_list(500, 1, MAXV))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
