# Test generator of this problem (the judge runs it to rebuild the big tests).
import operator, os, random

random.seed(521203)
MAXN, MAXM, MAXW = 200000, 200000, 10 ** 9
R = random.random
tests = []


def ri(lo, hi):
    return lo + int(R() * (hi - lo + 1))


def add(n, s, ropes):
    m = len(ropes)
    assert 2 <= n <= MAXN and 1 <= m <= MAXM
    assert len(s) == n and set(s) <= {"A", "B"}
    if m:
        U, V, W = zip(*ropes)
        assert min(U) >= 1 and max(U) <= n and min(V) >= 1 and max(V) <= n and all(map(operator.ne, U, V))
        assert min(W) >= 1 and max(W) <= MAXW
    tests.append(f"{n} {m}\n{s}\n" + "".join([f"{u} {v} {w}\n" for u, v, w in ropes]))


def banks(n, p=0.5):
    return "".join(["A" if R() < p else "B" for _ in range(n)])


def graph(n, m, s, wr, connected=True):
    cl, cs, bl, bs = wr[0], wr[1] - wr[0] + 1, wr[2], wr[3] - wr[2] + 1
    ropes = []
    if connected:
        for i in range(2, n + 1):
            j = 1 + int(R() * (i - 1))
            w = cl + int(R() * cs) if s[i - 1] != s[j - 1] else bl + int(R() * bs)
            ropes.append((i, j, w) if R() < 0.5 else (j, i, w))
    for _ in range(m - len(ropes)):
        u, v = 1 + int(R() * n), 1 + int(R() * (n - 1))
        v += v >= u
        ropes.append((u, v, cl + int(R() * cs) if s[u - 1] != s[v - 1] else bl + int(R() * bs)))
    return ropes


def finish(n, s, ropes, cross_first=False):
    random.shuffle(ropes)
    if cross_first:
        ropes = [r for r in ropes if s[r[0] - 1] != s[r[1] - 1]] + [r for r in ropes if s[r[0] - 1] == s[r[1] - 1]]
    add(n, s, ropes)


def flat(lo, hi):
    return (lo, hi, lo, hi)


def cheap_cross(cl, ch, bl, bh):
    return (cl, ch, bl, bh)


def chain(n, hub_first):
    ropes = [((1, k, k - 1) if hub_first or R() < 0.5 else (k, 1, k - 1)) for k in range(2, n + 1)]
    random.shuffle(ropes)
    add(n, banks(n), ropes)


add(4, "AABB", [(1, 2, 5), (3, 4, 2), (1, 3, 3), (2, 4, 5), (2, 3, 6)])
add(5, "ABABB", [(1, 2, 1), (2, 3, 1), (4, 5, 2), (2, 5, 3), (3, 4, 3), (1, 4, 6)])
add(3, "AAA", [(1, 2, 4), (2, 3, 4), (1, 3, 4)])
add(6, "AABBAB", [(1, 2, 2), (2, 5, 2), (3, 4, 1), (4, 6, 3), (1, 3, 3), (5, 6, 3), (2, 3, 4), (3, 6, 4)])
add(5, "ABABA", [(1, 3, 5), (3, 5, 5), (2, 4, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 5, 5)])


add(2, "AB", [(1, 2, 7), (2, 1, 3)])
s = banks(6)
finish(6, s, graph(6, 12, s, flat(1, 2)), cross_first=True)
s = banks(7)
finish(7, s, graph(7, 14, s, cheap_cross(1, 3, 4, 9)))
add(5, "ABBAB", [(1, 2, 3), (2, 3, 1), (3, 1, 2), (4, 5, 6)])
s = banks(8)
finish(8, s, graph(8, 16, s, flat(1, 3)), cross_first=True)
finish(7, "B" * 7, graph(7, 10, "B" * 7, flat(1, 2)))
s = banks(6)
finish(6, s, graph(6, 15, s, flat(MAXW - 3, MAXW)), cross_first=True)

s = banks(1000)
finish(1000, s, graph(1000, 3000, s, flat(1, 3)), cross_first=True)
s = banks(5000, 0.3)
finish(5000, s, graph(5000, 10000, s, cheap_cross(1, 50, 30, 100)))
s = banks(20000)
finish(20000, s, graph(20000, 40000, s, flat(MAXW - 1, MAXW)), cross_first=True)

H = MAXN // 2
s = banks(H)
finish(H, s, graph(H, MAXM, s, flat(1, 3)), cross_first=True)
s = banks(H)
finish(H, s, graph(H, MAXM, s, flat(1, 9)))
s = banks(H, 0.4)
finish(H, s, graph(H, MAXM, s, cheap_cross(1, 3, 4, 9)))
s = "".join("AB"[i % 2] for i in range(MAXN))
finish(MAXN, s, [(i, i + 1, ri(1, 2)) for i in range(1, MAXN)] + [(1, MAXN, 1)], cross_first=True)
s = banks(MAXN)
finish(MAXN, s, graph(H, MAXM // 2, s[:H], flat(1, 9))
       + [(u + H, v + H, w) for u, v, w in graph(MAXN - H, MAXM // 2, s[H:], flat(1, 9))])
chain(MAXN, True)
chain(MAXN, False)
s = banks(H)
base = graph(H, H - 1, s, flat(1, 2))
finish(H, s, base + [(u, v, ri(1, 2)) for u, v, _ in (random.choice(base) for _ in range(MAXM - (H - 1)))], cross_first=True)
s = banks(H, 0.7)
finish(H, s, graph(H, MAXM, s, flat(7, 7)), cross_first=True)
s = "A" * (H // 2) + "B" * (H - H // 2)
finish(H, s, graph(H, MAXM, s, cheap_cross(1, 2, 2, 3)))
s = banks(MAXN)
finish(MAXN, s, graph(MAXN, MAXM, s, flat(1, 5)), cross_first=True)

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
