# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(421207)
MAXN = 200000
tests = []


def add(a, b):
    n, m = len(a), len(b)
    assert 1 <= m <= n <= MAXN
    assert sorted(a) == list(range(1, n + 1))
    assert len(set(b)) == m and all(1 <= x <= n for x in b)
    tests.append(f"{n} {m}\n{' '.join(map(str, a))}\n{' '.join(map(str, b))}\n")


def perm(n):
    a = list(range(1, n + 1))
    random.shuffle(a)
    return a


def by_places(a, places):
    return [a[p - 1] for p in places]


def going_down(n, m, swap_p):
    places = sorted(random.sample(range(1, n + 1), m))
    i = 0
    while i + 1 < m:
        if random.random() < swap_p:
            places[i], places[i + 1] = places[i + 1], places[i]
            i += 2
        else:
            i += 1
    return places


def dig_and_climb(n, dig_from, digs, climbs):
    deep = sorted(random.sample(range(dig_from, n + 1), digs))
    free = list(range(1, dig_from))
    random.shuffle(free)
    places = []
    for p in deep:
        places.append(p)
        for _ in range(climbs):
            if free:
                places.append(free.pop())
    return places


def zigzag(n, digs, climb_p):
    deep = sorted(random.sample(range(1, n + 1), digs))
    pool, places, last = [], [], 0
    for p in deep:
        pool += range(last + 1, p)
        last = p
        if pool and random.random() < climb_p:
            j = random.randrange(len(pool))
            pool[j], pool[-1] = pool[-1], pool[j]
            places.append(pool.pop())
        places.append(p)
    return places


def blocks(n, size, keep):
    places = []
    for lo in range(1, n + 1, size):
        hi = min(n, lo + size - 1)
        part = [p for p in range(lo, hi + 1) if random.random() < keep]
        random.shuffle(part)
        places += part
    return places or [n]


add([1, 2, 3, 4], [4, 2, 1, 3])
add([6, 1, 3, 5, 2, 4], [5, 2, 6])
add([7, 5, 3, 8, 6, 1, 2, 4], [5, 6, 7, 1, 2, 3])
add([1], [1])
add([2, 5, 1, 4, 3], [3, 2, 5, 1, 4])

add([3, 1, 2], [3, 2, 1])
add([1, 2, 3, 4, 5, 6, 7], [7, 6, 5, 4, 3, 2, 1])
add([5, 3, 6, 1, 7, 2, 4], [6, 2, 5, 3])
a = perm(7)
add(a, by_places(a, [4, 2, 6, 1, 3]))

a = perm(1000)
add(a, by_places(a, going_down(1000, 600, 0.3)))
a = perm(3000)
add(a, random.sample(a, 3000))
a = perm(20000)
add(a, by_places(a, blocks(20000, 500, 0.6)))
a = perm(50000)
add(a, random.sample(a, 30000))

N = MAXN
a = perm(N)
add(a, by_places(a, range(2, N + 1, 2)))
a = perm(N)
add(a, by_places(a, going_down(N, N // 2, 0.35)))
a = perm(N)
add(a, by_places(a, going_down(N, 120000, 0.15)))
a = list(range(1, N + 1))
add(a, by_places(a, dig_and_climb(N, N // 2 + 1, N // 2, 1)))
a = perm(N)
add(a, by_places(a, dig_and_climb(N, N // 2 + 1, 60000, 3)))
a = perm(N)
add(a, by_places(a, dig_and_climb(N, 40001, 100000, 0) + list(range(40000, 0, -1))))
a = perm(N)
add(a, by_places(a, zigzag(N, 90000, 0.5)))
a = perm(N)
add(a, by_places(a, zigzag(N, 130000, 0.2)))
a = perm(N)
add(a, by_places(a, going_down(N, N // 3, 0.5)))
a = list(range(N, 0, -1))
add(a, by_places(a, list(range(100001, N + 1)) + list(range(1, 100001))))
a = perm(N)
add(a, by_places(a, dig_and_climb(N, 70001, 80000, 2)))
a = perm(N)
p = going_down(N, N // 2, 0.0)
add(a, by_places(a, p + random.sample(sorted(set(range(1, N + 1)) - set(p)), N - N // 2)))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
