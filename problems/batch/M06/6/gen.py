# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(460606)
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
        assert 1 <= e <= m and 1 <= c <= MAXW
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


def rand_queries(m, q, cl, ch):
    return [(ri(1, m), ri(cl, ch)) for _ in range(q)]


def aimed_queries(edges, flag, q, hi):
    tr = [i + 1 for i in range(len(edges)) if flag[i]]
    nt = [i + 1 for i in range(len(edges)) if not flag[i]] or tr
    out = []
    for _ in range(q):
        x = R()
        if x < 0.45:
            e = tr[int(R() * len(tr))]
            w = edges[e - 1][2]
            c = ri(w, MAXW) if R() < 0.5 else ri(w, min(MAXW, hi))
        elif x < 0.6:
            e = tr[int(R() * len(tr))]
            c = ri(1, edges[e - 1][2])
        elif x < 0.9:
            e = nt[int(R() * len(nt))]
            c = ri(1, edges[e - 1][2])
        else:
            e = nt[int(R() * len(nt))]
            c = ri(edges[e - 1][2], MAXW)
        out.append((e, c))
    return out


add(4, [(1, 2, 3), (2, 3, 5), (3, 4, 4), (1, 3, 6)], [(4, 2), (1, 1), (3, 6)])
add(5, [(1, 2, 4), (2, 3, 2), (1, 3, 5), (3, 4, 6), (4, 5, 3), (4, 5, 8)], [(4, 20), (6, 1), (2, 5), (3, 4)])
add(3, [(1, 2, 5), (2, 3, 5), (3, 1, 5)], [(3, 1), (2, 3)])
add(6, [(1, 2, 7), (2, 3, 3), (3, 4, 8), (4, 5, 2), (5, 6, 6), (1, 6, 9), (2, 5, 5)], [(7, 8), (6, 4), (1, 9)])
add(5, [(1, 2, 4), (2, 3, 1), (3, 4, 9), (4, 5, 2), (3, 5, 9)], [(3, 3), (5, 8), (4, 9)])


add(2, [(1, 2, 5), (2, 1, 3), (1, 2, 9)], [(2, 10), (2, 4), (1, 1), (3, 2), (2, 1), (1, 6)])
add(8, random_graph(8, 14, 1, 5), rand_queries(14, 60, 1, 6))
e, f = planted(10, 18, "random", (1, 50), (51, 100))
add(10, e, aimed_queries(e, f, 80, 120))
add(6, [(1, 2, 4), (2, 3, 7), (3, 1, 2), (4, 5, 3), (5, 6, 6), (6, 4, 8), (1, 3, 9)], rand_queries(7, 10, 1, 30))
e, f = planted(12, 11, "random", (1, 1000), (1, 1))
add(12, e, rand_queries(11, 50, 1, 2000))
add(30, random_graph(30, 60, 10 ** 8, MAXW), rand_queries(60, 300, 1, MAXW))
e, f = planted(50, 120, "deep", (5 * 10 ** 8, 7 * 10 ** 8), (7 * 10 ** 8 + 1, MAXW))
add(50, e, aimed_queries(e, f, 500, MAXW))

e, f = planted(300, 800, "path", (1, 10 ** 6), (10 ** 6 + 1, 2 * 10 ** 6), span=60)
add(300, e, aimed_queries(e, f, 2000, 3 * 10 ** 6))
add(400, random_graph(400, 1000, 1, 4), rand_queries(1000, 1500, 1, 5))
e, f = planted(1000, 3000, "random", (1, 10 ** 9 // 2), (10 ** 9 // 2 + 1, MAXW))
add(1000, e, aimed_queries(e, f, 20000, MAXW))

add(MAXN, random_graph(MAXN, MAXM, 1, MAXW), rand_queries(MAXM, MAXQ, 1, MAXW))
e, f = planted(MAXN, MAXM, "random", (1, 5 * 10 ** 8), (5 * 10 ** 8 + 1, MAXW))
add(MAXN, e, aimed_queries(e, f, MAXQ, MAXW))
e, f = planted(MAXN, MAXM, "path", (1, 10 ** 6), (10 ** 6 + 1, 10 ** 7))
add(MAXN, e, aimed_queries(e, f, MAXQ, 2 * 10 ** 7))
add(MAXN, random_graph(MAXN, MAXM, 1, 3), rand_queries(MAXM, MAXQ, 1, 4))
e, f = planted(MAXN, MAXN - 1 + 50, "deep", (1, 10 ** 8), (10 ** 8 + 1, 10 ** 9))
add(MAXN, e, aimed_queries(e, f, MAXQ, MAXW))
e, f = planted(MAXN, MAXN - 1, "random", (1, MAXW), (1, 1))
add(MAXN, e, rand_queries(MAXN - 1, MAXQ, 1, MAXW))
add(MAXN, [(u, v, MAXW) for u, v, _ in random_graph(MAXN, MAXM, 1, 1)],
    [(ri(1, MAXM), MAXW if R() < 0.7 else ri(1, MAXW)) for _ in range(MAXQ)])
half = MAXN // 2
left = random_graph(half, MAXM // 2, 1, MAXW)
right = [(u + half, v + half, w) for u, v, w in random_graph(half, MAXM // 2, 1, MAXW)]
add(MAXN, left + right, rand_queries(MAXM, MAXQ, 1, MAXW))
e, f = planted(MAXN, MAXM, "star", (1, 10 ** 6), (10 ** 6 + 1, MAXW))
add(MAXN, e, aimed_queries(e, f, MAXQ, MAXW))
e, f = planted(MAXN, MAXM, "path", (10 ** 8, 2 * 10 ** 8), (2 * 10 ** 8 + 1, 3 * 10 ** 8), span=5)
add(MAXN, e, aimed_queries(e, f, MAXQ, 4 * 10 ** 8))
e, f = planted(MAXN, MAXM, "deep", (1, 10 ** 9 // 2), (10 ** 9 // 2 + 1, MAXW), span=MAXN)
add(MAXN, e, aimed_queries(e, f, MAXQ, MAXW))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
