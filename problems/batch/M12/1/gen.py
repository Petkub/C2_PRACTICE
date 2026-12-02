# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(521201)
MAXCELLS = 10 ** 6
R_ = random.random
tests = []


def ri(lo, hi):
    return lo + int(R_() * (hi - lo + 1))


def add(rows, k):
    r, c = len(rows), len(rows[0])
    assert 1 <= r and 1 <= c and r * c <= MAXCELLS and 1 <= k <= 3
    allowed = set(".#" + "".join(str(i) for i in range(1, k + 1)))
    for row in rows:
        assert len(row) == c and not set(row) - allowed
    flat = "".join(rows)
    for i in range(1, k + 1):
        assert flat.count(str(i)) == 1
    tests.append(f"{r} {c} {k}\n" + "\n".join(rows) + "\n")


def random_grid(r, c, p):
    return [["#" if R_() < p else "." for _ in range(c)] for _ in range(r)]


def place(g, cells):
    for i, (r, c) in enumerate(cells, 1):
        g[r][c] = str(i)


def carve(g, a, b):
    (r1, c1), (r2, c2) = a, b
    for c in range(min(c1, c2), max(c1, c2) + 1):
        if g[r1][c] == "#":
            g[r1][c] = "."
    for r in range(min(r1, r2), max(r1, r2) + 1):
        if g[r][c2] == "#":
            g[r][c2] = "."


def rand_cells(r, c, k):
    cells = set()
    while len(cells) < k:
        cells.add((ri(0, r - 1), ri(0, c - 1)))
    cells = sorted(cells)
    random.shuffle(cells)
    return cells


def random_case(r, c, k, p, connect=True):
    g = random_grid(r, c, p)
    cells = rand_cells(r, c, k)
    if connect:
        for i in range(k - 1):
            carve(g, cells[i], cells[i + 1])
    place(g, cells)
    add(["".join(row) for row in g], k)


def snake(r, c, k, cells):
    g = []
    for i in range(r):
        if i % 2 == 0:
            g.append(["."] * c)
        else:
            row = ["#"] * c
            row[c - 1 if i % 4 == 1 else 0] = "."
            g.append(row)
    place(g, cells)
    add(["".join(row) for row in g], k)


def rooms(r, c, k, size, door_p):
    g = [["#" if (i % size == size - 1 or j % size == size - 1) else "." for j in range(c)] for i in range(r)]
    for i in range(0, r, size):
        for j in range(0, c, size):
            if j + size - 1 < c - 1 and R_() < door_p:
                g[min(r - 1, i + ri(0, size - 2))][j + size - 1] = "."
            if i + size - 1 < r - 1 and R_() < door_p:
                g[i + size - 1][min(c - 1, j + ri(0, size - 2))] = "."
    cells = []
    while len(cells) < k:
        x = (ri(0, r - 1), ri(0, c - 1))
        if g[x[0]][x[1]] == "." and x not in cells:
            cells.append(x)
    for i in range(k - 1):
        carve(g, cells[i], cells[i + 1])
    place(g, cells)
    add(["".join(row) for row in g], k)


add(["1..#..", ".#...2", "...#..", "#3...."], 3)
add(["1.....2", ".#.#.#.", "...3..."], 3)
add(["1.#..", "..#.2", "###..", ".....", "3...."], 3)
add(["1.#....", "..#.#..", "....#.2"], 2)
add(["..#.....", "2.#.##.3", ".......#", ".##.#...", "...1#..."], 3)


add(["1"], 1)
add(["1.2.3"], 3)
add(["12"], 2)
add(["1..#...", ".#.#.#2", "...#...", ".....3."], 3)
add(["1.#.3", "..#..", "###.#", "....2"], 3)
add([".#.", "#1#", ".#.", "2.3"], 3)
add(["....3", ".###.", ".#1#.", ".#.#.", "2...."], 3)
random_case(10, 10, 3, 0.35)
random_case(15, 20, 3, 0.3, connect=False)
random_case(30, 30, 3, 0.2)

random_case(200, 300, 3, 0.3)
random_case(1, 2000, 3, 0.0)

g = [["."] * 1000 for _ in range(1000)]
place(g, [(0, 0), (0, 999), (999, 0)])
add(["".join(row) for row in g], 3)
random_case(1000, 1000, 3, 0.30)
random_case(1000, 1000, 3, 0.40)
snake(1000, 1000, 3, [(0, 0), (500, 123), (998, 999)])
random_case(1, MAXCELLS, 3, 0.0)
random_case(MAXCELLS, 1, 3, 0.0)
rooms(1000, 1000, 3, 10, 0.6)
g = random_grid(1000, 1000, 0.2)
for i in range(1000):
    g[i][600] = "#"
place(g, [(ri(0, 999), ri(0, 599)), (ri(0, 999), ri(601, 999)), (ri(0, 999), ri(0, 599))])
add(["".join(row) for row in g], 3)
g = [["."] * 1000 for _ in range(1000)]
place(g, [(490 + ri(0, 20), 490 + ri(0, 20)), (480, 520), (515, 470)])
add(["".join(row) for row in g], 3)
random_case(500, 2000, 2, 0.25)
g = [["."] * 500] + [["." if j % 2 == 0 else "#" for j in range(500)] for _ in range(1999)]
place(g, [(1999, 0), (1999, 250), (1999, 498)])
add(["".join(row) for row in g], 3)
random_case(1000, 1000, 3, 0.35)

for t in tests:
    assert t.endswith("\n") and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
