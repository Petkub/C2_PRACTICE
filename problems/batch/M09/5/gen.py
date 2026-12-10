# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(4915)
MAXN, MAXM, MAXV = 100000, 200000, 10 ** 9
tests = []


def add(n, ev):
    m = len(ev)
    assert 1 <= n <= MAXN and 1 <= m <= MAXM
    assert any(e[0] == 3 for e in ev)
    for e in ev:
        assert e[0] in (1, 2, 3) and 1 <= e[1] <= n
        if e[0] == 1:
            assert len(e) == 3 and 1 <= e[2] <= n
        elif e[0] == 2:
            assert len(e) == 3 and -MAXV <= e[2] <= MAXV
        else:
            assert len(e) == 2
    tests.append(f"{n} {m}\n" + "".join(" ".join(map(str, e)) + "\n" for e in ev))


def sample(text):
    lines = text.strip().split("\n")
    n, m = map(int, lines[0].split())
    ev = [tuple(map(int, l.split())) for l in lines[1:]]
    assert len(ev) == m
    add(n, ev)


def rr(lo, hi):
    return lo + int(random.random() * (hi - lo + 1))


def rv(vr):
    return rr(*vr)


def events(n, m, k, add_prob=0.0, w=(0, 7, 3), vr=(-MAXV, MAXV), self_merge=0.01, frac=0.8):
    rnd, ev = random.random, []
    pick = lambda: rr(1, n)
    perm = list(range(1, n + 1))
    random.shuffle(perm)
    groups = [[x] for x in perm]

    def merge(a, b):
        ga, gb = groups[a], groups[b]
        ev.append((1, ga[rr(0, len(ga) - 1)], gb[rr(0, len(gb) - 1)]))
        return ga + gb

    while len(groups) > k and len(ev) < m - 1:
        r = rr(0, len(groups) - 1)
        groups = groups[r:] + groups[:r]
        new, i, left = [], 0, len(groups)
        while i < len(groups):
            if i + 1 < len(groups) and left > k and len(ev) < m - 1 and rnd() < frac:
                new.append(merge(i, i + 1))
                left -= 1
                i += 2
                if rnd() < add_prob and len(ev) < m - 1:
                    ev.append((2, pick(), rv(vr)))
            else:
                new.append(groups[i])
                i += 1
        groups = new
    sw = sum(w)
    while len(ev) < m - 1:
        x = rnd() * sw
        if x < w[0]:
            if len(groups) > 1 and rnd() >= self_merge:
                i = rr(0, len(groups) - 1)
                j = rr(0, len(groups) - 2)
                j += j >= i
                g = merge(i, j)
                groups = [h for t, h in enumerate(groups) if t != i and t != j] + [g]
            else:
                g = groups[rr(0, len(groups) - 1)]
                ev.append((1, g[rr(0, len(g) - 1)], g[rr(0, len(g) - 1)]))
        elif x < w[0] + w[1]:
            ev.append((2, pick(), rv(vr)))
        else:
            ev.append((3, pick()))
    ev.append((3, pick()))
    return ev


sample("4 6\n1 1 2\n2 3 5\n1 3 1\n2 1 2\n3 3\n3 2")
sample("4 7\n2 1 3\n2 2 -2\n1 1 3\n1 2 4\n1 3 4\n2 4 1\n3 2")
sample("2 3\n1 1 1\n2 1 1000000000\n3 2")
sample("3 5\n1 1 2\n1 2 1\n2 2 7\n2 3 -7\n3 3")
sample("3 5\n2 3 1000000000\n1 1 2\n1 3 1\n2 2 999999999\n3 3")

add(1, events(1, 20, 1, w=(1, 3, 3), vr=(-9, 9)))
add(2, events(2, 30, 2, w=(1, 3, 3), vr=(-9, 9)))
add(6, events(6, 60, 6, w=(3, 3, 2), vr=(-20, 20), self_merge=0.2))
add(8, events(8, 100, 8, w=(2, 4, 3)))
add(30, events(30, 300, 30, w=(2, 3, 3), vr=(MAXV - 10, MAXV)))
add(50, events(50, 400, 1, add_prob=1.0, w=(1, 3, 3), vr=(-MAXV, -MAXV + 10)))

add(2000, events(2000, 10000, 2000, w=(3, 4, 3)))
add(1500, events(1500, 12000, 1, add_prob=0.5, w=(1, 5, 3), vr=(-1000, 1000)))


N, M = MAXN, MAXM
add(N, events(N, M, 1))
add(N, events(N, M, 1, add_prob=0.3))
add(N, events(N, M, 1, add_prob=0.2, w=(0, 3, 1)))
add(N, events(N, M, 1, add_prob=0.15, vr=(MAXV - 1000, MAXV), frac=1.0))
add(N, events(N, M, 2, add_prob=0.2, w=(1, 8, 3)))
add(N, events(N, M, 1, add_prob=0.15, w=(0, 2, 1), vr=(-MAXV, -MAXV + 1000)))
add(N, events(N, M, 1, add_prob=0.1, w=(0, 12, 2), self_merge=1.0))
add(N, events(N, M, 1, add_prob=0.1, vr=(0, MAXV), frac=0.3))
add(N, events(N, M, 1, add_prob=0.2, w=(0, 6, 4), vr=(-1000, 1000)))
add(N, events(N, M, 1, add_prob=0.05, w=(0, 9, 1), vr=(MAXV - 5, MAXV)))
add(N, events(N, M, 1, add_prob=0.25, w=(0, 5, 3), frac=1.0))

add(N, events(N, M, 1, w=(0, 1, 0), vr=(MAXV, MAXV)))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
