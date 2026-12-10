# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(44012)
MAXN, MAXA = 200_000, 10**9
tests = []


def ri(lo, hi):
    return lo + int(random.random() * (hi - lo + 1))


def add(a):
    n = len(a)
    assert 1 <= n <= MAXN
    assert all(0 <= x <= MAXA for x in a)
    tests.append(f"{n}\n" + " ".join(map(str, a)) + "\n")


add([7, 3, 10, 3, 5])
add([4, 9, 4])
add([6])
add([50, 50, 50])
add([12, 30, 21, 16, 26, 12])

add([0, MAXA])
add([MAXA, 0, MAXA, 0, MAXA - 1])
add([ri(0, 20) for _ in range(12)])
add([ri(0, MAXA) for _ in range(40)])
add([ri(0, 3) * 300_000_000 for _ in range(300)])

add([ri(0, MAXA) for _ in range(3000)])
add([MAXA if random.random() < 0.1 else ri(0, 10) for _ in range(20_000)])
add([ri(0, 1000) for _ in range(50_000)])

N = MAXN
add([ri(0, MAXA) for _ in range(N)])
add([MAXA if i % 2 else 0 for i in range(N)])
add([MAXA] * (N - 1) + [0])
add([0] * (N - 1) + [MAXA])
add(sorted(ri(0, MAXA) for _ in range(N)))
add(sorted((ri(0, MAXA) for _ in range(N)), reverse=True))
add([MAXA - ri(0, 3) for _ in range(N)])
add([ri(0, 5) * 200_000_000 for _ in range(N)])
add([MAXA] * N)
add([MAXA - i * 5000 for i in range(N)])
add([ri(0, 100) for _ in range(N)])
add([ri(0, 1000) if random.random() < 0.5 else ri(MAXA - 1000, MAXA) for _ in range(N)])

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
