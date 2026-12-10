# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(4913)
MAXN, MAXH = 200000, 10 ** 9
tests = []


def add(w, d, h, shuffle=True):
    n = len(h)
    assert 1 <= n <= MAXN and 1 <= w <= n and 0 <= d <= MAXH
    assert all(0 <= x <= MAXH for x in h)
    h = h[:]
    if shuffle:
        random.shuffle(h)
    tests.append(f"{n} {w} {d}\n" + " ".join(map(str, h)) + "\n")


def build(segs, d, base=0):
    h, cur = [], base
    for s in segs:
        cur += d + 1 + random.randint(0, 3)
        if s[0] == "iso":
            for _ in range(s[1]):
                h.append(cur)
                cur += d + 1 + random.randint(0, 2)
        elif s[0] == "run":
            for _ in range(s[1]):
                h.append(cur)
                cur += s[2]
            cur -= s[2]
        else:
            h += [cur + random.randint(0, s[2]) for _ in range(s[1])]
            cur += s[2]
    assert h[-1] <= MAXH
    return h


def mixed(n, lead, kinds, small_iso=(1, 3)):
    segs, total = [("iso", lead)], lead
    while total < n:
        s = random.choice(kinds)()
        k = min(s[1], n - total)
        segs.append((s[0], k) + s[2:])
        total += k
        if total < n:
            k = min(random.randint(*small_iso), n - total)
            segs.append(("iso", k))
            total += k
    return segs


add(3, 5, [160, 171, 158, 175, 163, 170], False)
add(2, 1, [10, 4, 11, 5, 20], False)
add(3, 3, [7, 1, 4, 10], False)
add(1, 0, [5, 5, 2, 9], False)
add(3, 0, [10 ** 9] * 3, False)
add(3, 4, [8, 1, 4, 2, 9, 6], False)

add(3, 3, [random.randint(0, 12) for _ in range(12)])
add(2, 0, [random.randint(1, 4) for _ in range(11)])
add(4, 7, [7] * 12)
add(12, 10 ** 9, [random.randint(0, MAXH) for _ in range(12)])
add(5, 6, [random.randint(0, 25) for _ in range(12)])
add(1, 0, [random.randint(0, MAXH) for _ in range(10)])
add(2, 3, [MAXH - random.randint(0, 9) for _ in range(12)])

add(5, 30, [random.randint(0, 10000) for _ in range(3000)])
add(7, 10 ** 9, [random.randint(0, MAXH) for _ in range(2500)])
add(3, 6, build(mixed(2800, 300, [lambda: ("run", random.randint(2, 30), 2), lambda: ("lump", 3, 6)]), 6))


N = MAXN

add(2, 8, build(mixed(N, 90001, [lambda: ("run", random.randint(3, 40), 4)]), 8))

add(3, 0, build(mixed(N, 100000, [lambda: ("lump", random.randint(1, 10), 0)], (1, 2)), 0))

add(5, 5, build(mixed(N, 80000, [lambda: ("run", random.randint(5, 60), 1)]), 5))

add(20, 1000, build(mixed(N, 100000, [lambda: ("lump", random.randint(20, 45), 1000),
                                      lambda: ("run", random.randint(20, 80), 50)]), 1000))

add(100, 1000, build(mixed(N, 100000, [lambda: ("run", random.randint(100, 350), 10)]), 1000))

add(1000, 50, build(mixed(N, 90000, [lambda: ("lump", random.randint(1000, 3500), 50)], (1, 999)), 50))

add(N // 2, 5, build([("iso", N // 2 - 1), ("lump", N // 2, 5), ("iso", 1)], 5))

add(N // 2 - 1, 3, build([("iso", 100002), ("lump", N // 2 - 2, 3)], 3))

add(40000, 20, build([("iso", 60000), ("lump", 50000, 20), ("iso", 1), ("lump", 41000, 20), ("iso", 48999)], 20))

add(2, 1, build(mixed(N, 100001, [lambda: ("run", random.randint(2, 9), 1)]), 1, MAXH - 700000))

add(7, 14, build(mixed(N, 90000, [lambda: ("run", random.randint(7, 70), 2)], (1, 6)), 14))

add(3, 1, build(mixed(N, 100000, [lambda: ("lump", random.randint(3, 5), 1)], (1, 4)), 1))

add(250, 1000, build(mixed(N, 100000, [lambda: ("run", random.randint(250, 700), 4)], (1, 300)), 1000))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
