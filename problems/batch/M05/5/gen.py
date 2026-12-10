# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(4515)
MAXN, MAXM, MAXW, MAXC = 50000, 100000, 10**6, 10**6
tests = []


def rr(lo, hi):
    return lo + int(random.random() * (hi - lo + 1))


def add_raw(n, edges):
    m = len(edges)
    assert 2 <= n <= MAXN and 1 <= m <= MAXM
    par = list(range(n + 1))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for u, v, w, c in edges:
        assert 1 <= u <= n and 1 <= v <= n and u != v
        assert 1 <= w <= MAXW and 1 <= c <= MAXC
        par[find(u)] = find(v)
    assert find(1) == find(n)
    tests.append(f"{n} {m}\n" + "".join(f"{u} {v} {w} {c}\n" for u, v, w, c in edges))


def add(n, edges):
    perm = list(range(2, n))
    random.shuffle(perm)
    lab = [1] + perm + [n]
    out = []
    for u, v, w, c in edges:
        a, b = lab[u], lab[v]
        if random.random() < 0.5:
            a, b = b, a
        out.append((a, b, w, c))
    random.shuffle(out)
    add_raw(n, out)


def tree_edges(nodes, wlo, whi, clo, chi):
    order = nodes[:]
    random.shuffle(order)
    return [(order[i], order[rr(0, i - 1)], rr(wlo, whi), rr(clo, chi)) for i in range(1, len(order))]


def extra_edges(nodes, k, wlo, whi, clo, chi):
    out, L = [], len(nodes)
    while len(out) < k:
        a, b = nodes[int(random.random() * L)], nodes[int(random.random() * L)]
        if a != b:
            out.append((a, b, rr(wlo, whi), rr(clo, chi)))
    return out


def low_bridge(n, m, k, bridge_c):
    body = list(range(n - 1))
    e = tree_edges(body, 1, MAXW, 500000, MAXC)
    e += extra_edges(body, m - k - len(e), 1, MAXW, 500000, MAXC)
    e += [(body[rr(0, n - 2)], n - 1, rr(1, MAXW), rr(*bridge_c)) for _ in range(k)]
    return e


def low_cut(n, m, k):
    h = n // 2
    left, right = list(range(h)), list(range(h, n))
    e = tree_edges(left, 1, MAXW, 300000, MAXC) + tree_edges(right, 1, MAXW, 300000, MAXC)
    e += [(left[rr(0, h - 1)], right[rr(0, n - h - 1)], rr(1, MAXW), rr(1, 200000)) for _ in range(k)]
    rest = m - len(e)
    e += extra_edges(left, rest // 2, 1, MAXW, 300000, MAXC) + extra_edges(right, rest - rest // 2, 1, MAXW, 300000, MAXC)
    return e


def express(n, m, n_exp, bridge):
    body = list(range(n - 1))
    e = tree_edges(body, 500000, MAXW, 600000, MAXC)
    e += extra_edges(body, m - n_exp - bridge - len(e), 500000, MAXW, 600000, MAXC)
    e += extra_edges(body, n_exp, 1, 100, 200000, 599999)
    e += [(body[rr(0, n - 2)], n - 1, rr(1, 1000), rr(100000, 199999)) for _ in range(bridge)]
    return e


def local_chain(n, m, span, last_c):
    e = [(i, i + 1, MAXW, rr(900000, MAXC)) for i in range(n - 2)]
    while len(e) < m - 1:
        a = rr(0, n - 3)
        b = min(n - 2, a + rr(2, span))
        e.append((a, b, MAXW, rr(500000, 899999)))
    e.append((n - 2, n - 1, MAXW, last_c))
    return e


def grid(h, w, wall_col, m=None):
    idx = {}
    order = [(r, c) for r in range(h) for c in range(w)]
    for i, rc in enumerate(order):
        idx[rc] = i

    e = []
    for r in range(h):
        for c in range(w):
            if c + 1 < w:
                lim = rr(1000, 300000) if c == wall_col else rr(300001, MAXC)
                e.append((idx[(r, c)], idx[(r, c + 1)], rr(1, MAXW), lim))
            if r + 1 < h:
                e.append((idx[(r, c)], idx[(r + 1, c)], rr(1, MAXW), rr(300001, MAXC)))
    return e


def diamonds(k, tail_c, scale=1, heavy=(60, 99), light=(30, 59)):
    e, cur, nxt = [], 0, 1
    for _ in range(k):
        a, b, t = nxt, nxt + 1, nxt + 2
        nxt += 3
        e += [(cur, a, rr(50, 90) * scale, rr(*heavy)), (a, t, rr(50, 90) * scale, rr(*heavy)),
              (cur, b, rr(1, 20) * scale, rr(*light)), (b, t, rr(1, 20) * scale, rr(*light))]
        cur = t
    e.append((cur, nxt, rr(1, 9) * scale, tail_c))
    return nxt + 1, e


add_raw(5, [(1, 2, 5, 4), (2, 3, 1, 9), (3, 5, 1, 8), (2, 5, 6, 5), (1, 5, 1, 3)])
add_raw(4, [(1, 2, 3, 5), (2, 4, 4, 4), (1, 3, 2, 3), (3, 4, 1, 6), (2, 3, 9, 8)])
add_raw(2, [(1, 2, 5, 3), (2, 1, 9, 7), (1, 2, 2, 4)])
add_raw(3, [(1, 2, MAXW, MAXC), (2, 3, MAXW, 1)])
add_raw(6, [(1, 2, 8, 19), (1, 6, 5, 10), (2, 5, 2, 7), (2, 6, 9, 12), (3, 2, 5, 17), (3, 4, 4, 6),
            (5, 3, 6, 11), (4, 6, 7, 18)])


add_raw(2, [(2, 1, 1, 1)])
n, e = diamonds(2, 20)
add(n, e)
add(8, tree_edges(list(range(8)), 1, 9, 1, 3) + extra_edges(list(range(8)), 7, 1, 9, 1, 3))
add(10, [(u, v, w, 7) for u, v, w, c in tree_edges(list(range(10)), 1, 20, 1, 1) + extra_edges(list(range(10)), 8, 1, 20, 1, 1)])
add(12, [(i, i + 1, rr(1, 30), rr(5, 40)) for i in range(11)] + extra_edges(list(range(12)), 6, 1, 30, 1, 40))
add(9, low_bridge(9, 16, 2, (1, 600000)))

add(2000, tree_edges(list(range(2000)), 1, MAXW, 1, MAXC) + extra_edges(list(range(2000)), 2000, 1, MAXW, 1, MAXC))
add(2000, low_bridge(2000, 5000, 3, (1, 499999)))
n, e = diamonds(600, 25)
add(n, e)
add(1500, tree_edges(list(range(1500)), 1, 1000, 1, 4) + extra_edges(list(range(1500)), 2500, 1, 1000, 1, 4))
add(3000, tree_edges(list(range(3000)), 1, MAXW, 1, MAXC) + extra_edges(list(range(3000)), 3000, 1, MAXW, 1, MAXC))


N, M = MAXN, MAXM
add(N, low_bridge(N, M, 2, (100000, 450000)))
add(N, low_bridge(N, M, 1, (1, 1)))
add(N, low_cut(N, M, 3))
add(N, express(N, M, 30000, 3))
add(N, express(N, M, 5000, 1))
add(N, local_chain(N, M, 5, 1000))
add(N, local_chain(N, M, 3, 499999))
add(N, grid(200, 250, 125))
add(N, grid(250, 200, 196))
add(N, low_bridge(N, M, 40, (1, 499999)))
body = list(range(N - 1))
e = tree_edges(body, 1, MAXW, 1, MAXC)
e += extra_edges(body, M - 3 - len(e), 1, MAXW, 1, MAXC)
e += [(body[rr(0, N - 2)], N - 1, rr(1, MAXW), rr(1, 100000)) for _ in range(3)]
add(N, e)
add(N, low_cut(N, M, 1))
n, e = diamonds((N - 2) // 3, 1000, 10000, (600000, MAXC), (200000, 599999))
add(n, e)

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
