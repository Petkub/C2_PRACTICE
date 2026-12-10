# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(48133)
MAXN, MAXA, MAXT = 200000, 10**9, 10**15
tests = []


def rand_list(n, lo, hi):
    rnd, span = random.random, hi - lo + 1
    return [lo + int(rnd() * span) for _ in range(n)]


def add(t, a):
    n = len(a)
    assert 1 <= n <= MAXN and 1 <= t <= MAXT
    assert all(1 <= x <= MAXA for x in a)
    tests.append(f"{n} {t}\n{' '.join(map(str, a))}\n")


def rotate(a, k):
    return a[k:] + a[:k]


def cheap_stretch(n, length, lo, hi, big_lo, big_hi):
    a = rand_list(length, lo, hi) + rand_list(n - length, big_lo, big_hi)
    total = sum(a[:length])
    return rotate(a, length // 3 + random.randint(0, length // 3)), total


add(600, [240, 210, 180, 150, 200, 230])
add(600, [120, 330, 300, 160])
add(17, [1, 2, 3, 4, 5])
add(4, [5, 9, 6])
add(21, [7, 3, 9, 2, 4, 6, 1, 8])


add(10, [6, 1, 9, 9, 9, 2, 3])
add(10**15, [4, 4, 4, 4])
add(2 * 10**9, [10**9, 10**9, 10**9])
a, s = cheap_stretch(40, 15, 1, 20, 500, 900)
add(s + 3, a)
add(1, [1])
add(8, [1, 1, 1, 1, 9, 4, 2])
add(25, [4, 2, 7, 1, 5, 3])


a, s = cheap_stretch(3000, 1700, 1, 10**6, 10**8, 10**9)
add(s, a)
a = rand_list(5000, 1, 10**9)
add(sum(a) + random.randint(1, 10**9), a)


N = MAXN
a, s = cheap_stretch(N, 150000, 1, 10**6, 9 * 10**8, 10**9)
add(s + 500000, a)
a, s = cheap_stretch(N, 120000, 5 * 10**8, 6 * 10**8, 10**9 - 1000, 10**9)
add(s, a)
a, s = cheap_stretch(N, 180000, 1, 1000, 10**6, 10**9)
add(s - random.randint(1, 1000), a)
a, s = cheap_stretch(N, 100000, 10**8, 10**9 - 10**8, 10**9 - 10**8, 10**9)
add(s, a)
a = rand_list(N, 1, MAXA)
add(MAXT, a)
a = [MAXA] * N
add(MAXA * N - 1, a)
add(MAXA * N, a)
a = rand_list(N, 1, MAXA)
add(sum(a), a)
a = rand_list(N, 1, 1000)
add(sum(a) + 1, a)
a = rand_list(N, 1, MAXA)
add(sum(a) * 3 // 5, a)
a = rand_list(N, 1, MAXA)
add(sum(a) + 5 * 10**8, a)
a = list(range(N, 0, -1))
a = a[: N // 2] + a[N // 2:][::-1]
add(sum(a) // 3, rotate(a, 0))
a = rand_list(N, 10**8, 10**9)
add(random.randint(10**8, 10**9) * 40, a)
a = rand_list(N, 2, MAXA)
add(1, a)
a = rand_list(N, 1, 10**4)
add(sum(a) - 20000, a)
a = rand_list(N, 1, 10**4)
add(MAXA // 100, a)

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
