# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(500006)
MAXN = 200000
tests = []
rnd = random.random


def below(k):
    return int(rnd() * k)


def shuffle(a):
    for i in range(len(a) - 1, 0, -1):
        j = int(rnd() * (i + 1))
        a[i], a[j] = a[j], a[i]


def is_tree(n, edges):
    if len(edges) != n - 1:
        return False
    p = list(range(n + 1))
    for u, v in edges:
        while p[u] != u:
            p[u] = p[p[u]]
            u = p[u]
        while p[v] != v:
            p[v] = p[p[v]]
            v = p[v]
        if u == v:
            return False
        p[u] = v
    return True


def add(n, edges, keep=False):
    assert 1 <= n <= MAXN and len(edges) == n - 1
    assert n == 1 or (min(map(min, edges)) >= 1 and max(map(max, edges)) <= n)
    if not keep:
        lab = list(range(1, n + 1))
        shuffle(lab)
        lab = [0] + lab
        edges = [(lab[u], lab[v]) if rnd() < 0.5 else (lab[v], lab[u]) for u, v in edges]
    assert is_tree(n, edges)
    tests.append(f"{n}\n" + "".join(f"{u} {v}\n" for u, v in edges))


def from_parents(par):
    return [(par[i], i) for i in range(2, len(par))]


def path(n):
    return [(i - 1, i) for i in range(2, n + 1)]


def star(n):
    return [(1, i) for i in range(2, n + 1)]


def random_tree(n, reach=None):
    par = [0, 0] + [i - 1 - below(i - 1 if reach is None else min(reach, i - 1)) for i in range(2, n + 1)]
    return from_parents(par)


def layered(n, chain, how="random"):
    assert chain[-1] == n and all(chain[i + 1] % chain[i] == 0 for i in range(len(chain) - 1))
    edges = []
    size = 1

    def pick(start):
        if how == "first":
            return start
        if how == "last" or (how == "mix" and rnd() < 0.7):
            return start + size - 1
        return start + below(size)

    for d in chain:
        if d == 1:
            continue
        r = d // size
        for g in range(1, n + 1, d):
            for j in range(1, r):
                p = below(j) if how == "random" else j - 1
                edges.append((pick(g + p * size), pick(g + j * size)))
        size = d
    return edges


def spider(legs, length):
    edges, v = [], 1
    for _ in range(legs):
        prev = 1
        for _ in range(length):
            v += 1
            edges.append((prev, v))
            prev = v
    return 1 + legs * length, edges


def caterpillar(spine, leaf_every):
    edges = path(spine)
    v = spine
    for i in range(1, spine + 1):
        if i % leaf_every == 0:
            v += 1
            edges.append((i, v))
    return v, edges


add(6, [(1, 2), (1, 3), (1, 4), (4, 5), (4, 6)], True)
add(8, [(1, 2), (1, 3), (3, 4), (1, 5), (5, 6), (1, 7), (7, 8)], True)
add(8, [(1, 2), (2, 3), (2, 4), (4, 5), (1, 6), (6, 7), (7, 8)], True)
add(4, [(1, 2), (1, 3), (1, 4)], True)
add(1, [], True)


add(2, [(1, 2)])
add(12, layered(12, [2, 6, 12]))
add(16, layered(16, [4, 16], "first"))
add(15, random_tree(15))
add(18, layered(18, [3, 9, 18]))
n, e = spider(3, 5)
add(n, e)
add(12, random_tree(12, 2))
add(14, layered(14, [7, 14], "last"))
add(18, caterpillar(12, 2)[1])


add(166320, path(166320))
add(196560, layered(196560, [2, 4, 12, 60, 420, 5460, 196560], "mix"))
add(166320, layered(166320, [3, 6, 30, 210, 2310, 166320], "random"))
add(180180, random_tree(180180))
add(196560, star(196560))
add(151200, layered(151200, [2, 8, 32, 96, 480, 3360, 151200], "first"))
add(110880, layered(110880, [5, 10, 20, 40, 80, 160, 480, 1440, 110880], "last"))
n, e = spider(12, 13860)
add(n, e)
add(163800, layered(163800, [6, 12, 60, 300, 1800, 12600, 163800], "random"))
add(196560, random_tree(196560, 3))
n, e = caterpillar(110880, 2)
add(n, e)
add(166320, layered(166320, [2, 4, 8, 16, 48, 240, 1680, 166320], "mix"))
add(200000, layered(200000, [2, 10, 50, 250, 1250, 200000], "random"))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
