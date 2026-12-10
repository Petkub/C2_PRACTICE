# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(5113)
MAXN, MAXM, MAXW, MAXF = 60000, 100000, 10**6, 10
tests = []


def rr(lo, hi):
    return lo + int(random.random() * (hi - lo + 1))


def shuffled(lst):
    rnd = random.random
    keys = [rnd() for _ in lst]
    return [lst[i] for i in sorted(range(len(lst)), key=keys.__getitem__)]


def add_raw(n, edges):
    m = len(edges)
    assert 2 <= n <= MAXN and 1 <= m <= MAXM
    us, vs, ws, fs = zip(*edges)
    assert 1 <= min(us) and max(us) <= n and 1 <= min(vs) and max(vs) <= n
    assert all(u != v for u, v in zip(us, vs))
    assert 1 <= min(ws) and max(ws) <= MAXW and 0 <= min(fs) and max(fs) <= MAXF
    adj = [[] for _ in range(n + 1)]
    for u, v in zip(us, vs):
        adj[u].append(v)
        adj[v].append(u)
    seen = [False] * (n + 1)
    seen[1] = True
    stack = [1]
    while stack:
        for v in adj[stack.pop()]:
            if not seen[v]:
                seen[v] = True
                stack.append(v)
    assert seen[n]
    tests.append(f"{n} {m}\n" + "".join("%d %d %d %d\n" % e for e in edges))


def add(n, edges, start=0, end=None):
    end = n - 1 if end is None else end
    others = [i for i in range(n) if i != start and i != end]
    perm = shuffled(list(range(2, n)))
    lab = [0] * n
    lab[start], lab[end] = 1, n
    for i, p in zip(others, perm):
        lab[i] = p
    rnd = random.random
    out = [(lab[u], lab[v], w, f) if rnd() < 0.5 else (lab[v], lab[u], w, f) for u, v, w, f in edges]
    add_raw(n, shuffled(out))


def fl_any():
    return rr(0, MAXF)


def fl_few():
    x = random.random()
    return 0 if x < 0.8 else rr(1, 3) if x < 0.97 else rr(4, MAXF)


def rand_graph(n, m, wf, ff):
    order = shuffled(list(range(n)))
    e = [(order[i], order[rr(0, i - 1)], wf(), ff()) for i in range(1, n)]
    while len(e) < m:
        a, b = rr(0, n - 1), rr(0, n - 1)
        if a != b:
            e.append((a, b, wf(), ff()))
    return e


def chain_shortcuts(n, m, span):
    e = [(i, i + 1, MAXW, 0) for i in range(n - 1)]
    while len(e) < m:
        a = rr(0, n - 2)
        b = min(n - 1, a + rr(2, span))
        e.append((a, b, rr(1, 1000), rr(1, 2)))
    return e


def buildings(nb, floors, rooms, m_extra):
    idx = lambda b, f, r: (b * floors + f) * rooms + r
    e = []
    for b in range(nb):
        for f in range(floors):
            for r in range(rooms - 1):
                e.append((idx(b, f, r), idx(b, f, r + 1), rr(5, 30), 0))
            if f + 1 < floors:
                for r in (0, rooms - 1):
                    e.append((idx(b, f, r), idx(b, f + 1, r), rr(15, 25), 1))
                if rooms > 20:
                    r = rooms // 2
                    e.append((idx(b, f, r), idx(b, f + 1, r), rr(15, 25), 1))
    for b in range(nb - 1):
        e.append((idx(b, 0, rooms - 1), idx(b + 1, 0, 0), rr(50, 400), 0))
    n = nb * floors * rooms
    for _ in range(m_extra):
        b = rr(0, nb - 2)
        f = rr(1, floors - 1)
        e.append((idx(b, f, rr(0, rooms - 1)), idx(b + 1, f, rr(0, rooms - 1)), rr(200, 5000), 0))
    return n, e, idx(0, floors - 1, rooms // 3), idx(nb - 1, floors // 2, rooms - 2)


def grid(h, w, m, ff):
    cells = h * w
    all_e = []
    for r in range(h):
        for c in range(w):
            i = r * w + c
            if c + 1 < w:
                all_e.append((i, i + 1))
            if r + 1 < h:
                all_e.append((i, i + w))
    all_e = shuffled(all_e)
    par = list(range(cells))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    tree, rest = [], []
    for a, b in all_e:
        ra, rb = find(a), find(b)
        if ra != rb:
            par[ra] = rb
            tree.append((a, b))
        else:
            rest.append((a, b))
    chosen = tree + rest[:m - len(tree)]
    return [(a, b, rr(1, MAXW), ff()) for a, b in chosen]


def diamonds(k, scale, fmax=3):
    e, cur, nxt = [], 0, 1
    for _ in range(k):
        a, b, t = nxt, nxt + 1, nxt + 2
        nxt += 3
        f1 = rr(0, fmax)
        f2 = f1 + (rr(1, 2) if random.random() < 0.7 else 0)
        e += [(cur, a, rr(50, 100) * scale, f1), (a, t, rr(50, 100) * scale, 0),
              (cur, b, rr(1, 49) * scale, f2), (b, t, rr(1, 49) * scale, 0)]
        cur = t
    return nxt, e


add_raw(5, [(1, 2, 3, 1), (2, 5, 4, 0), (1, 3, 2, 0), (3, 4, 2, 2), (4, 5, 1, 0), (1, 4, 9, 1)])
add_raw(4, [(1, 2, 2, 1), (1, 3, 1, 1), (2, 4, 1, 1), (3, 4, 3, 1), (2, 3, 1, 0)])
add_raw(2, [(1, 2, 4, 1), (2, 1, 6, 1), (1, 2, 9, 3)])
add_raw(3, [(1, 2, MAXW, MAXF), (2, 3, MAXW, MAXF)])
add_raw(6, [(1, 3, 23, 0), (1, 5, 16, 1), (2, 3, 5, 1), (3, 5, 16, 0), (4, 2, 29, 0), (4, 6, 16, 3),
            (5, 2, 17, 0), (6, 3, 7, 3)])


add_raw(2, [(1, 2, 1, 0)])
add_raw(4, [(1, 2, 1, 0), (2, 4, 1, 0), (1, 3, 1, 0), (3, 4, 1, 0), (1, 4, 3, 0)])
n, e = diamonds(3, 1)
add(n, e)
add(8, rand_graph(8, 14, lambda: rr(1, 9), lambda: rr(0, 2)))
add(10, rand_graph(10, 16, lambda: rr(1, 20), lambda: 0))
add(10, rand_graph(10, 16, lambda: 7, lambda: rr(0, 3)))
add(12, chain_shortcuts(12, 20, 4))

add(2000, rand_graph(2000, 4000, lambda: rr(1, MAXW), fl_any))
n, e, s, t = buildings(4, 6, 40, 30)
add(n, e, s, t)
add(1500, grid(30, 50, 2500, fl_few))


N, M = MAXN, MAXM
add(N, rand_graph(N, M, lambda: rr(1, MAXW), fl_any))
add(N, rand_graph(N, M, lambda: rr(1, MAXW), fl_few))
add(N, rand_graph(N, M, lambda: rr(1, MAXW), lambda: 0))
add(N, rand_graph(N, M, lambda: rr(1, 100), lambda: MAXF))
add(N, chain_shortcuts(N, M, 5))
add(N, chain_shortcuts(N, M, 50))
add(N, grid(200, 300, M, fl_few))
add(N, grid(240, 250, M, fl_any))
n, e, s, t = buildings(30, 10, 200, 2000)
add(n, e, s, t)
n, e = diamonds((N - 1) // 3, 10000, 1)
for _ in range(M - len(e)):
    a = rr(0, n - 2)
    e.append((a, min(n - 1, a + rr(1, 9)), rr(1, 1000), MAXF))
add(n, e)
order = list(range(N))
e = [(i, i + 1, rr(900000, MAXW), 0) for i in range(N - 1)]
e += [(a, b, rr(1, MAXW), rr(1, 2)) for a, b in ((rr(0, N - 1), rr(0, N - 1)) for _ in range(M - (N - 1))) if a != b]
add(N, e)

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
