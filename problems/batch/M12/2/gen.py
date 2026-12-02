# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(521202)
MAXN, MAXH = 200000, 10 ** 9
R = random.random
tests = []


def ri(lo, hi):
    return lo + int(R() * (hi - lo + 1))


def add(h):
    n = len(h)
    assert 1 <= n <= MAXN
    assert min(h) >= 1 and max(h) <= MAXH
    tests.append(f"{n}\n" + " ".join(map(str, h)) + "\n")


def rnd(n, lo, hi):
    return [ri(lo, hi) for _ in range(n)]


add([174, 163, 156, 181, 151, 174, 177])
add([161, 156, 180, 173, 151, 183, 157, 173])
add([170])
add([170, 150, 153, 158, 152, 157, 153, 154, 180, 152])
add([164, 162, 180, 184, 185, 180, 175, 159, 164, 159])


add([165, 158, 172, 160, 155, 162, 150])
add([170, 182, 175, 160, 175, 168, 181, 159])
add([155, 160, 166, 171, 178, 180])
add([180, 175, 170, 165, 160])
add([168] * 6)
add(rnd(50, 1, 5))

add(rnd(5000, 1, MAXH))
add(rnd(3000, 150, 190))

N = MAXN
add(list(range(1, N + 1)))
add([MAXH] * N)
add(list(range(MAXH, MAXH - N, -1)))
add(rnd(N, 1, MAXH))
add(rnd(N, 1, 10))
add(rnd(N, 1, 3))
add([i * 1000 + ri(0, 1500) for i in range(1, N + 1)])
add([1 + (i // 500) * 10 ** 6 + (i % 500) * 100 + ri(0, 99) for i in range(N)])
half = N // 2
add([10 ** 6 + i for i in range(half)] + [10 ** 6 + half - 1 - i for i in range(N - half)])
add([MAXH - 2 * i for i in range(half)] + [MAXH - 2 * half + 1 + 2 * i for i in range(N - half)])
add([MAXH] + [ri(1, 2) for _ in range(N - 1)])
add([150 + (50 * i) // N + ri(0, 1) for i in range(N)])
add([1 + i // 3 for i in range(N)])
add([MAXH - i for i in range(1000)] + [1 + 5 * i + ri(0, 4) for i in range(N - 1000)])
add([10 ** 8 + 3 * i + ri(0, 3) for i in range(N)])

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
