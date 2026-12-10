# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(500111)
MAXN = 200000
tests = []
FACES = list(range(1, 21))


def add(k, rolls):
    n = len(rolls)
    assert 1 <= n <= MAXN and 0 <= k <= n
    assert all(1 <= x <= 20 for x in rolls)
    tests.append(f"{n} {k}\n{' '.join(map(str, rolls))}\n")


def fair(n):
    return random.choices(FACES, k=n)


def weighted(n, p1, p20):
    out = []
    for _ in range(n):
        x = random.random()
        out.append(1 if x < p1 else 20 if x < p1 + p20 else random.randint(2, 19))
    return out


add(1, [3, 1, 20, 1, 7])
add(2, [19, 1, 18, 5])
add(2, [1, 20, 1, 1, 20, 9, 1, 20, 1, 20])
add(0, [20])
add(2, [1, 1, 20, 17, 1, 20, 1, 6])


add(0, [1, 20, 1, 1, 20, 1, 13, 1, 20, 20, 1, 1])
add(1, weighted(15, 0.4, 0.2))
add(3, [1] * 7 + [20] + [1] * 7)
add(2, weighted(30, 0.3, 0.1))


add(5, weighted(3000, 0.15, 0.02))
add(40, fair(5000))
add(800, weighted(20000, 0.3, 0.0005))


N = MAXN
add(N, fair(N))
add(10000, fair(N))
add(0, fair(N // 4))
add(50, fair(N // 4))
add(0, random.choices(FACES[1:], k=N))
r = weighted(N, 0.0001, 0)
for i in random.sample(range(N - 3000, N), 30):
    r[i] = 20
add(5, r)
add(0, [20] * N)
add(N, [1] * N)
add(90000, [1] * (N // 2) + [20] + [1] * (N // 2 - 1))
blocks = []
while len(blocks) < N:
    blocks += [1] * 40000 + [20] * random.randint(1, 5) + random.choices(FACES[1:19], k=random.randint(0, 3000))
add(35000, blocks[:N])
add(5000, fair(N))
add(10, weighted(N, 0.0002, 0.0005))
add(1, weighted(N, 0.00005, 0.05))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
