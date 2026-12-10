# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(440411)
MAXN = 200000
MAXS = 10 ** 9
MAXD = 10 ** 9
tests = []
rnd = random.random


def add(d, people, shuffle=True):
    people = list(people)
    if shuffle:
        random.shuffle(people)
    n = len(people)
    assert 1 <= n <= MAXN and 0 <= d <= MAXD
    assert all(0 <= s <= MAXS and g in (5, 6) for s, g in people)
    tests.append(f"{n} {d}\n" + "".join(f"{s} {g}\n" for s, g in people))


def grade(p5):
    return 5 if rnd() < p5 else 6


def block(cnt, lo, hi, p5):
    w = hi - lo + 1
    return [(lo + int(rnd() * w), grade(p5)) for _ in range(cnt)]


add(10, [(62, 5), (55, 6), (70, 6), (58, 5), (81, 5), (64, 6), (49, 5)], shuffle=False)
add(3, [(10, 5), (20, 6), (12, 5), (30, 6)], shuffle=False)
add(MAXD, [(0, 6), (10 ** 9, 6), (3, 6), (500, 5), (999, 6)], shuffle=False)
add(5, [(10, 5), (15, 6), (3, 6), (21, 5)], shuffle=False)
add(20, [(53, 5), (95, 5), (80, 6), (74, 5), (97, 6), (99, 6), (73, 5), (94, 5), (96, 5)], shuffle=False)


add(4, [(5, 5)])
add(0, [(7, 5), (7, 6), (7, 6), (7, 5), (7, 6), (8, 5)])
add(2, [(1, 6), (3, 5), (5, 6), (7, 5), (9, 6), (3, 6), (4, 5), (10, 5)])
add(MAXD, [(0, 5), (MAXS, 6)])
add(5, block(12, 0, 20, 0.5))


add(300, block(3000, 0, 10000, 0.5))
add(1000, block(2000, 0, 100000, 0.2) + block(2000, 200000, 201000, 0.5))
add(5000, [(0, 5)] * 900 + [(5000, 6)] * 1000 + block(2000, 1, 4999, 0.1))


N = MAXN

add(MAXD, block(N, 0, MAXS, 0.5))
add(MAXD, block(N, 0, MAXS, 0.7))

add(10 ** 6, block(110000, 0, 10 ** 6, 0.01) + block(90000, 5 * 10 ** 8, 5 * 10 ** 8 + 10 ** 6, 0.49))
add(10 ** 7, block(85000, 10 ** 8, 10 ** 8 + 10 ** 7, 0.5) + block(115000, 9 * 10 ** 8, 9 * 10 ** 8 + 10 ** 7, 0.98))

add(5 * 10 ** 8, [(10 ** 8, 5)] * 60000 + [(6 * 10 ** 8, 6)] * 60000
    + block(40000, 10 ** 8 + 1, 6 * 10 ** 8 - 1, 0.97) + block(40000, 10 ** 8 + 1, 6 * 10 ** 8 - 1, 0.03))

add(MAXD, [(0, 5)] * 30000 + [(MAXS, 6)] * 30000 + block(70000, 0, 10, 1.0) + block(70000, MAXS - 10, MAXS, 0.0))


def drift(scale, phase):
    out = []
    for i in range(N):
        p = 0.5 + 0.45 * ((i * 7 // N + phase) % 3 - 1)
        out.append((i * scale, grade(p)))
    return out


add(60000 * 5000, drift(5000, 0))
add(70000 * 5000, drift(5000, 1))

add(0, [(int(rnd() * 1000) * 1000, grade(0.5)) for _ in range(N // 4)])

add(MAXD, block(N, 0, MAXS, 0.0))

add(5000, block(N // 4, 0, MAXS, 0.5))

add(MAXD, block(N - 1, 0, MAXS, 0.0) + [(123456789, 5)])

add(0, [(777777777, grade(0.45)) for _ in range(N)])

add(2 * 10 ** 6, block(80000, 0, 2 * 10 ** 6, 0.95) + block(60000, 3 * 10 ** 8, 3 * 10 ** 8 + 2 * 10 ** 6, 0.5)
    + block(60000, 7 * 10 ** 8, 7 * 10 ** 8 + 2 * 10 ** 6, 0.3))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
