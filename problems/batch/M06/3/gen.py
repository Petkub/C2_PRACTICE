# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(461303)
MAXR = MAXC = 1000
R_ = random.random
tests = []


def ri(lo, hi):
    return lo + int(R_() * (hi - lo + 1))


def add(rows):
    r, c = len(rows), len(rows[0])
    assert 1 <= r <= MAXR and 1 <= c <= MAXC
    for row in rows:
        assert len(row) == c and not set(row) - set(".~#SF")
    flat = "".join(rows)
    assert flat.count("S") == 1 and flat.count("F") == 1
    tests.append(f"{r} {c}\n" + "\n".join(rows) + "\n")


def add_grid(g, s, f):
    assert s != f
    g[s[0]][s[1]] = "S"
    g[f[0]][f[1]] = "F"
    add(["".join(row) for row in g])


def random_grid(r, c, pp, pf):
    return [random.choices(".~#", weights=(1 - pp - pf, pp, pf), k=c) for _ in range(r)]


def snake(r, c, pp, sep, sep_holes=0.0):
    g = []
    for i in range(r):
        if i % 2 == 0:
            g.append(random.choices(".~", weights=(1 - pp, pp), k=c))
        else:
            row = [sep] * c
            for j in range(c):
                if R_() < sep_holes:
                    row[j] = "~"
            row[c - 1 if i % 4 == 1 else 0] = "."
            g.append(row)
    return g


def transpose(g):
    return [list(col) for col in zip(*g)]


def maze(r, c, pp, p_open):
    g = [["#"] * c for _ in range(r)]
    rr, cc = (r + 1) // 2, (c + 1) // 2
    seen = [[False] * cc for _ in range(rr)]
    stack = [(0, 0)]
    seen[0][0] = True
    g[0][0] = "."
    while stack:
        y, x = stack[-1]
        nb = [(y + dy, x + dx, dy, dx) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))
              if 0 <= y + dy < rr and 0 <= x + dx < cc and not seen[y + dy][x + dx]]
        if not nb:
            stack.pop()
            continue
        ny, nx, dy, dx = nb[int(R_() * len(nb))]
        seen[ny][nx] = True
        g[2 * y + dy][2 * x + dx] = "~" if R_() < pp else "."
        g[2 * ny][2 * nx] = "~" if R_() < pp else "."
        stack.append((ny, nx))
    for i in range(r):
        for j in range(c):
            if g[i][j] == "#" and R_() < p_open:
                g[i][j] = "~"
    return g


def rooms(r, c, size, pp, p_dry, p_wet):
    g = random_grid(r, c, pp, 0.0)
    for i in range(r):
        for j in range(c):
            if i % size == size - 1 or j % size == size - 1:
                g[i][j] = "#"
    for i in range(0, r, size):
        for j in range(0, c, size):
            for side in range(2):
                x = R_()
                door = "." if x < p_dry else ("~" if x < p_dry + p_wet else None)
                if door is None:
                    continue
                if side == 0 and j + size - 1 < c - 1:
                    g[min(r - 1, i + ri(0, size - 2))][j + size - 1] = door
                if side == 1 and i + size - 1 < r - 1:
                    g[i + size - 1][min(c - 1, j + ri(0, size - 2))] = door
    return g


def fence_ring(g, f, rad):
    fr, fc = f
    for i in range(fr - rad, fr + rad + 1):
        for j in range(fc - rad, fc + rad + 1):
            if 0 <= i < len(g) and 0 <= j < len(g[0]) and max(abs(i - fr), abs(j - fc)) == rad:
                g[i][j] = "#"


add(["S.~~.F", ".####.", ".####.", "...~.."])
add(["S.~.~.", ".#~#~.", "..~.~F"])
add(["S.~.", "##.#", "~.#F"])
add(["S~.~~F"])
add(["S~F", "..."])


add(["SF"])
add(["..#..", ".~~~.", ".~F~.", ".~~~.", "S...."])
add(["S", "#", "F"])
add(["S~~~~F", ".####.", "......"])
add(["S..~..", ".#.~#.", ".#.~.~", "...~.F"])
add(["S......", ".~~~~~.", ".~~~~~.", ".~~F~~.", ".~~~~~."])
add(["S.~.~.~.", "~#~#~#~#", ".~.~.~.~", "#~#~#~#~", "~.~.~.F."])
g = random_grid(8, 8, 0.45, 0.15)
add_grid(g, (7, 7), (0, 0))
g = random_grid(30, 30, 0.4, 0.2)
add_grid(g, (29, 29), (0, 0))

g = random_grid(100, 100, 0.5, 0.1)
add_grid(g, (99, 99), (0, 0))
g = snake(301, 300, 0.25, "#")
add_grid(g, (300, 0), (0, 299))
g = maze(399, 399, 0.15, 0.08)
add_grid(g, (398, 398), (0, 0))

N = MAXR
g = random_grid(N, N, 0.45, 0.0)
add_grid(g, (N - 1, N - 1), (0, 0))
g = snake(N, N, 0.25, "#")
add_grid(g, (N - 2, N - 1), (0, 0))
g = snake(N, N, 0.0, "~")
add_grid(g, (N - 2, 0), (0, 0))
g = transpose(snake(N, N, 0.3, "#", 0.002))
add_grid(g, (N - 1, N - 2), (0, 0))
g = maze(N - 1, N - 1, 0.1, 0.05)
for row in g:
    row.append(".")
g.append(["."] * N)
add_grid(g, (N - 2, N - 2), (0, 0))
g = random_grid(N, N, 0.35, 0.25)
for i in range(3):
    for j in range(3):
        g[i][j] = g[N - 1 - i][N - 1 - j] = "."
add_grid(g, (N - 1, N - 1), (0, 0))
g = [["~"] * N for _ in range(N)]
add_grid(g, (N - 1, N - 1), (0, 0))
g = random_grid(N, N, 0.3, 0.2)
fence_ring(g, (300, 300), 2)
add_grid(g, (N - 1, N - 1), (300, 300))
g = maze(N - 1, N - 1, 0.0, 0.002)
for row in g:
    row.append("#")
g.append(["#"] * N)
add_grid(g, (N - 2, N - 2), (0, 0))
g = transpose(snake(N, N, 0.0, "~", 0.0))
for i in range(N):
    for j in range(N):
        if j % 2 == 1 and g[i][j] == "~" and R_() < 0.001:
            g[i][j] = "#"
add_grid(g, (0, N - 2), (N - 1, 0))
g = rooms(N, N, 8, 0.3, 0.3, 0.4)
add_grid(g, (N - 2, N - 2), (0, 0))
g = random_grid(N, N, 0.55, 0.1)
add_grid(g, (N - 1, ri(0, N - 1)), (0, ri(0, N - 1)))

for t in tests:
    assert t.endswith("\n") and " " not in t.split("\n", 1)[1]
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
