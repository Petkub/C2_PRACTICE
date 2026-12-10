# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(461606)
MAXN, MAXM, MAXQ, MAXW = 2000, 5000, 200000, 10 ** 9
R = random.random
tests = []


def ri(lo, hi):
    return lo + int(R() * (hi - lo + 1))


def add(n, edges, queries):
    m, q = len(edges), len(queries)
    assert 2 <= n <= MAXN and 1 <= m <= MAXM and 1 <= q <= MAXQ
    for u, v, w in edges:
        assert 1 <= u <= n and 1 <= v <= n and u != v and 1 <= w <= MAXW
    for e, c in queries:
        assert 1 <= e <= m and 1 <= c <= edges[e - 1][2]
    parts = [f"{n} {m} {q}\n"]
    parts += [f"{u} {v} {w}\n" for u, v, w in edges]
    parts += [f"{e} {c}\n" for e, c in queries]
    tests.append("".join(parts))


def shuffled(n, tree, extra):
    lab = list(range(1, n + 1))
    random.shuffle(lab)
    items = [(u, v, w, 1) for u, v, w in tree] + [(u, v, w, 0) for u, v, w in extra]
    random.shuffle(items)
    edges, flag = [], []
    for u, v, w, t in items:
        a, b = lab[u - 1], lab[v - 1]
        if R() < 0.5:
            a, b = b, a
        edges.append((a, b, w))
        flag.append(t)
    return edges, flag


def tree_shape(n, kind):
    if kind == "path":
        return [0, 0] + [i - 1 for i in range(2, n + 1)]
    if kind == "star":
        return [0, 0] + [1] * (n - 1)
    if kind == "deep":
        return [0, 0] + [max(1, i - ri(1, 3)) for i in range(2, n + 1)]
    return [0, 0] + [ri(1, i - 1) for i in range(2, n + 1)]


def planted(n, m, kind, tw, xw, span=None):
    par = tree_shape(n, kind)
    tree = [(i, par[i], ri(*tw)) for i in range(2, n + 1)]
    extra = []
    while len(tree) + len(extra) < m:
        u = ri(1, n)
        if span is None:
            v = ri(1, n)
        else:
            v = min(n, max(1, u + ri(-span, span)))
        if u != v:
            extra.append((u, v, ri(*xw)))
    return shuffled(n, tree, extra)


def random_graph(n, m, wl, wh, connected=True):
    tree = [(i, ri(1, i - 1), ri(wl, wh)) for i in range(2, n + 1)] if connected else []
    extra = []
    while len(tree) + len(extra) < m:
        u, v = ri(1, n), ri(1, n)
        if u != v:
            extra.append((u, v, ri(wl, wh)))
    edges, _ = shuffled(n, tree, extra)
    return edges


def rand_queries(edges, q):
    out = []
    for _ in range(q):
        e = ri(1, len(edges))
        out.append((e, ri(1, edges[e - 1][2])))
    return out


def aimed_queries(edges, flag, q, lo=1):
    tr = [i + 1 for i in range(len(edges)) if flag[i]]
    nt = [i + 1 for i in range(len(edges)) if not flag[i]] or tr
    out = []
    for _ in range(q):
        x = R()
        if x < 0.3:
            e = tr[int(R() * len(tr))]
            w = edges[e - 1][2]
            c = w if R() < 0.1 else ri(min(lo, w), w)
        elif x < 0.65:
            e = nt[int(R() * len(nt))]
            c = ri(min(lo, edges[e - 1][2]), edges[e - 1][2])
        else:
            e = nt[int(R() * len(nt))]
            w = edges[e - 1][2]
            c = ri(max(1, w - (w - lo) // 10), w)
        out.append((e, c))
    return out


add(4, [(1, 2, 4), (2, 3, 6), (3, 4, 5), (1, 3, 9)], [(2, 1), (4, 3), (4, 7)])
add(5, [(1, 2, 3), (2, 3, 7), (3, 4, 2), (4, 5, 6), (1, 5, 10)], [(5, 4), (2, 2)])
add(4, [(1, 2, 5), (2, 3, 1), (3, 1, 2)], [(1, 1), (3, 1)])
add(2, [(1, 2, 5), (1, 2, 5), (2, 1, 9)], [(3, 1), (2, 5), (1, 3)])
add(4, [(1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 1, 5), (2, 4, 1)], [(4, 5), (1, 2), (5, 1)])


add(5, [(1, 2, 3), (2, 3, 7), (3, 4, 2), (4, 5, 6), (1, 5, 10), (3, 4, 4)], [(5, 4), (2, 2), (5, 9), (1, 1), (6, 1)])
add(6, [(1, 2, 8), (2, 3, 3), (3, 4, 9), (4, 5, 2), (5, 6, 7), (6, 1, 6), (2, 5, 5), (3, 6, 10)],
    [(8, 4), (6, 1), (7, 1), (1, 7), (3, 9), (3, 1), (3, 6)])
add(2, [(1, 2, 5), (2, 1, 3), (1, 2, 9)], [(2, 3), (2, 1), (1, 1), (3, 2), (3, 4), (1, 5), (3, 9)])
e8 = random_graph(8, 14, 1, 5)
add(8, e8, rand_queries(e8, 60))
e, f = planted(10, 18, "random", (1, 50), (51, 100))
add(10, e, aimed_queries(e, f, 80))
e6 = [(1, 2, 4), (2, 3, 7), (3, 1, 2), (4, 5, 3), (5, 6, 6), (6, 4, 8), (1, 3, 9)]
add(6, e6, rand_queries(e6, 10))
e, f = planted(12, 11, "random", (1, 1000), (1, 1))
add(12, e, rand_queries(e, 50))
e30 = random_graph(30, 60, 10 ** 8, MAXW)
add(30, e30, rand_queries(e30, 300))
e, f = planted(50, 120, "deep", (5 * 10 ** 8, 7 * 10 ** 8), (7 * 10 ** 8 + 1, MAXW))
add(50, e, aimed_queries(e, f, 500, 5 * 10 ** 8))

e, f = planted(300, 800, "path", (1, 10 ** 6), (10 ** 6 + 1, 2 * 10 ** 6), span=60)
add(300, e, aimed_queries(e, f, 2000))
e = random_graph(400, 1000, 1, 4)
add(400, e, rand_queries(e, 1500))
e, f = planted(1000, 3000, "random", (1, 10 ** 9 // 2), (10 ** 9 // 2 + 1, MAXW))
add(1000, e, aimed_queries(e, f, 20000))

e = random_graph(MAXN, MAXM, 1, MAXW)
add(MAXN, e, rand_queries(e, MAXQ))
e, f = planted(MAXN, MAXM, "random", (1, 5 * 10 ** 8), (5 * 10 ** 8 + 1, MAXW))
add(MAXN, e, aimed_queries(e, f, MAXQ))
e, f = planted(MAXN, MAXM, "path", (1, 10 ** 6), (10 ** 6 + 1, 10 ** 7))
add(MAXN, e, aimed_queries(e, f, MAXQ))
e = random_graph(MAXN, MAXM, 1, 3)
add(MAXN, e, rand_queries(e, MAXQ))
e, f = planted(MAXN, MAXN - 1 + 50, "deep", (1, 10 ** 8), (10 ** 8 + 1, 10 ** 9))
add(MAXN, e, aimed_queries(e, f, MAXQ))
e, f = planted(MAXN, MAXN - 1, "random", (1, MAXW), (1, 1))
add(MAXN, e, rand_queries(e, MAXQ))
e = [(u, v, MAXW) for u, v, _ in random_graph(MAXN, MAXM, 1, 1)]
add(MAXN, e, [(ri(1, MAXM), MAXW if R() < 0.5 else ri(1, MAXW)) for _ in range(MAXQ)])
half = MAXN // 2
left = random_graph(half, MAXM // 2, 1, MAXW)
right = [(u + half, v + half, w) for u, v, w in random_graph(half, MAXM // 2, 1, MAXW)]
add(MAXN, left + right, rand_queries(left + right, MAXQ))
e, f = planted(MAXN, MAXM, "star", (1, 10 ** 6), (10 ** 6 + 1, MAXW))
add(MAXN, e, aimed_queries(e, f, MAXQ))
e, f = planted(MAXN, MAXM, "path", (10 ** 8, 2 * 10 ** 8), (2 * 10 ** 8 + 1, 3 * 10 ** 8), span=5)
add(MAXN, e, aimed_queries(e, f, MAXQ, 10 ** 8))
e, f = planted(MAXN, MAXM, "deep", (1, 10 ** 9 // 2), (10 ** 9 // 2 + 1, MAXW), span=MAXN)
add(MAXN, e, aimed_queries(e, f, MAXQ))
e, f = planted(MAXN, MAXM, "random", (6 * 10 ** 8, 9 * 10 ** 8), (9 * 10 ** 8 + 1, MAXW))
add(MAXN, e, aimed_queries(e, f, MAXQ, 6 * 10 ** 8))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
