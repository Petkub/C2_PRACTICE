# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(5013)
MAXN, MAXM, MAXF = 100000, 150000, 10**9
tests = []
R = random.randint


def rr(lo, hi):
    return lo + int(random.random() * (hi - lo + 1))


def rand_list(n, lo, hi):
    rnd, span = random.random, hi - lo + 1
    return [lo + int(rnd() * span) for _ in range(n)]


def add_raw(n, f, edges):
    m = len(edges)
    assert 1 <= n <= MAXN and 0 <= m <= MAXM and len(f) == n and all(1 <= x <= MAXF for x in f)
    assert all(1 <= u <= n and 1 <= v <= n and u != v for u, v in edges)
    assert len(set(edges)) == m

    out, indeg = [[] for _ in range(n + 1)], [0] * (n + 1)
    for u, v in edges:
        out[u].append(v)
        indeg[v] += 1
    q = [v for v in range(1, n + 1) if indeg[v] == 0]
    for v in q:
        for w in out[v]:
            indeg[w] -= 1
            if indeg[w] == 0:
                q.append(w)
    assert len(q) == n
    tests.append(f"{n} {m}\n" + " ".join(map(str, f)) + "\n" + "".join(f"{u} {v}\n" for u, v in edges))


def add(n, f, edges):
    m = len(edges)
    assert 1 <= n <= MAXN and 0 <= m <= MAXM and len(f) == n and all(1 <= x <= MAXF for x in f)
    assert all(0 <= a < b < n for a, b in edges)
    perm = list(range(1, n + 1))
    random.shuffle(perm)
    ff = [0] * n
    for i in range(n):
        ff[perm[i] - 1] = f[i]
    k = n + 1
    codes = sorted(perm[a] * k + perm[b] for a, b in edges)
    assert len(set(codes)) == m
    lab = [str(i) for i in range(k)]
    tests.append(f"{n} {m}\n" + " ".join(map(str, ff)) + "\n"
                 + "".join(lab[c // k] + " " + lab[c % k] + "\n" for c in codes))


def rand_edges(n, m, reach=None):
    rnd, seen, edges = random.random, set(), []
    reach = n if reach is None else reach
    while len(edges) < m:
        a = int(rnd() * (n - 1))
        b = a + 1 + int(rnd() * (min(n - 1, a + reach) - a))
        if a * n + b not in seen:
            seen.add(a * n + b)
            edges.append((a, b))
    return edges


def chain_plus(n, m, reach=None):
    rnd, edges = random.random, [(i, i + 1) for i in range(n - 1)]
    seen = set(i * n + i + 1 for i in range(n - 1))
    reach = n if reach is None else reach
    while len(edges) < m:
        a = int(rnd() * (n - 1))
        b = a + 1 + int(rnd() * (min(n - 1, a + reach) - a))
        if a * n + b not in seen:
            seen.add(a * n + b)
            edges.append((a, b))
    return edges


def layered(n, m, layers):
    size = n // layers
    layer = [min(i // size, layers - 1) for i in range(n)]
    start = [0] * (layers + 1)
    for i in range(n):
        start[layer[i] + 1] = i + 1
    edges, has_out = [], [False] * n
    for i in range(start[1], n):
        t = layer[i]
        a = rr(start[t - 1], start[t] - 1)
        edges.append((a, i))
        has_out[a] = True
    for i in range(start[layers - 1]):
        if not has_out[i]:
            t = layer[i]
            edges.append((i, rr(start[t + 1], start[t + 2] - 1)))
    assert len(edges) <= m
    seen = set(a * n + b for a, b in edges)
    while len(edges) < m:
        i = rr(0, start[layers - 1] - 1)
        t = layer[i]
        b = rr(start[t + 1], start[t + 2] - 1)
        if i * n + b not in seen:
            seen.add(i * n + b)
            edges.append((i, b))
    return edges


def grid(w, h, m):
    all_e = []
    for r in range(h):
        for c in range(w):
            i = r * w + c
            if c + 1 < w:
                all_e.append((i, i + 1))
            if r + 1 < h:
                all_e.append((i, i + w))
    return random.sample(all_e, m)


def diamonds(n, m):
    edges, f, nxt = [], [], 1
    f.append(R(10**8, MAXF))
    cur = 0
    while nxt + 3 <= n and len(edges) + 4 <= m - (n - nxt):
        x, y, t = nxt, nxt + 1, nxt + 2
        nxt += 3
        edges += [(cur, x), (cur, y), (x, t), (y, t)]
        v = R(10**8, MAXF)
        f += [v, v if R(0, 2) else v - R(1, 5), R(10**8, MAXF)]
        cur = t
    while nxt < n:
        edges.append((cur, nxt))
        f.append(R(10**8, MAXF))
        cur = nxt
        nxt += 1
    return f, edges


add_raw(5, [2, 5, 5, 4, 3], [(1, 2), (1, 3), (2, 4), (3, 4)])
add_raw(5, [4, 3, 6, 2, 7], [(1, 3), (4, 3), (5, 2)])
add_raw(3, [5, 9, 9], [])
add_raw(6, [3, 1, 4, 1, 5, 9], [(1, 2), (2, 3), (1, 3), (3, 4), (4, 6), (3, 5), (5, 6)])
add_raw(3, [MAXF, MAXF, 1], [(1, 2), (3, 2)])

add_raw(1, [7], [])
add_raw(2, [MAXF, MAXF], [(2, 1)])
add(12, [1] * 12, [(a, b) for a in range(12) for b in range(a + 1, 12)])
add(10, [R(1, 2) for _ in range(10)], rand_edges(10, 20))
add(11, [R(1, 3) for _ in range(11)], layered(11, 16, 4))
add(12, [MAXF - R(0, 1) for _ in range(12)], rand_edges(12, 25))
add(9, [R(1, 10**9) for _ in range(9)], rand_edges(9, 14))
add(12, [R(1, 4) for _ in range(12)], grid(4, 3, 14))
f, e = diamonds(13, 16)
add(13, f, e)

N, M = MAXN, MAXM
add(N, rand_list(N, 1, MAXF), rand_edges(N, M))
add(N, rand_list(N, 1, 2), layered(N, M, 300))
add(N, [MAXF] * N, chain_plus(N, M))
add(N, rand_list(N, 1, 3), grid(250, 400, M))
add(N, [MAXF - R(0, 1) for _ in range(N)], rand_edges(N, M, 20))
f, e = diamonds(N, M)
add(N, f, e)
add(N, rand_list(N, 10**8, MAXF), layered(N, M, 50))
add(N, [1] * N, grid(200, 500, M))
add(N, rand_list(N, 1, 1000), rand_edges(N, M, 1000))
add(N, rand_list(N, MAXF - 3, MAXF), layered(N, M, 2000))

h = N // 2
e = [(a, b) for a, b in rand_edges(h, M // 2 - 2, 30)] + [(h + a, h + b) for a, b in rand_edges(N - h, M // 2 - 2, 30)]
e += [(h - 1, h), (h - 2, h), (h, h + 1), (h, h + 2)]
f = rand_list(N, 1, 2)
f[h] = MAXF
add(N, f, e)

half = N // 2
e = [(a, b) for a, b in chain_plus(half, M // 2, 10)] + [(half + a, half + b) for a, b in chain_plus(half, M // 2, 10)]
f = rand_list(half, 1, 3)
add(N, f + f[:], e)

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
