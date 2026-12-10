# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(4614)
MAXN, MAXV = 200000, 10**9
tests = []
R = random.randint


def add(d, w, a):
    n = len(a)
    assert 1 <= n <= MAXN and 0 <= d <= MAXV and 0 <= w <= MAXV and all(0 <= x <= MAXV for x in a)
    tests.append(f"{n} {d} {w}\n" + " ".join(map(str, a)) + "\n")


def clip(a):
    return [min(MAXV, max(0, x)) for x in a]


def plan(n, d, w, start, keep):
    a = []
    for i in range(n):
        x = start + d * i
        if random.random() > keep:
            x += R(-3 * d - 5, 3 * d + 5)
        a.append(x)
    return clip(a)


def walk(n, d, start, p_exact, drop):
    a, x = [], start
    for _ in range(n):
        a.append(x)
        r = random.random()
        if r < p_exact:
            x += d
        elif r < 1 - drop:
            x += d + R(1, 2 * d + 2)
        else:
            x -= R(1, 20 * d + 20)
    return clip(a)


def trap(n, d, w, frac):
    a = []
    for i in range(1, n + 1):
        line = w + d * (i - 1)
        if i >= 2 and random.random() < frac:
            a.append(line - 1)
        else:
            a.append(R(line, min(MAXV, line + 40 * d + 1000)))
    return clip(a)


add(2, 10, [12, 11, 17, 20, 25])
add(1, 8, [5, 9, 11, 10, 14])
add(1, 3, [3, 5, 8, 10])
add(5, 100, [50, 60, 70])
add(0, 3, [9, 4, 6, 2, 7, 8])

add(7, 10, [9])
add(0, 5, [5, 5, 5, 5, 5, 5, 5])
add(3, 4, [4, 7, 10, 13, 16, 19, 22, 25, 28, 31])
add(3, 4, [3, 6, 9, 12, 15, 18, 21, 24, 27, 30])
add(MAXV, 0, [MAXV, 0, MAXV, 0, MAXV, MAXV])
add(MAXV, 0, [0, MAXV, 5, 0, MAXV])
add(2, 1, plan(16, 2, 1, 1, 0.6))
add(1, 6, trap(16, 1, 6, 0.5))
add(3, 0, [R(0, 40) for _ in range(18)])

add(1, 50, [49 + i for i in range(60000)])
add(3000, 0, walk(40000, 3000, 10**7, 0.5, 0.02))

N = MAXN
add(1000, 0, [R(0, MAXV) for _ in range(N)])
add(3000, 1000, plan(N, 3000, 1000, 1000 + 7, 0.7))
add(3000, 0, walk(N, 3000, 10**7, 0.6, 0.02))
add(2500, 123456, trap(N, 2500, 123456, 0.5))
add(0, 30, [R(0, 100) for _ in range(N)])
add(1, 0, sorted([R(0, MAXV) for _ in range(N)], reverse=True))
add(2000, 1000000, walk(N, 2000, 3 * 10**7, 0.3, 0.05))
add(1000, 3000, trap(N, 1000, 3000, 0.6))
add(2000, 500000000, [R(500000000, MAXV) for _ in range(N)])
add(1, 1, plan(N, 1, 1, 1, 0.9))
add(0, 0, [i // 7 for i in range(N)][::-1][:N // 2] + [R(0, 10) for _ in range(N - N // 2)])
add(4999, 0, plan(N, 4999, 0, 0, 0.95))
add(3000, 777, trap(N, 3000, 777, 0.35))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
