# Test generator of this problem (the judge runs it to rebuild the big tests).
import os, random

random.seed(51104)
MAXN, MAXD = 200_000, 10**18
D9 = 10**9
tests = []


def ri(lo, hi):
    return lo + int(random.random() * (hi - lo + 1))


def add(acts, shuffle=True):
    acts = list(acts)
    if shuffle:
        random.shuffle(acts)
    n = len(acts)
    assert 1 <= n <= MAXN
    assert all(1 <= s <= e <= MAXD for s, e in acts)
    tests.append(f"{n}\n" + "".join(f"{s} {e}\n" for s, e in acts))


def rand_acts(n, lo, hi, maxlen):
    out = []
    for _ in range(n):
        s = ri(lo, hi)
        out.append((s, min(D9, s + ri(0, maxlen))))
    return out


add([(4, 5), (2, 4), (4, 4), (3, 3), (2, 3)], False)
add([(2, 4), (2, 2), (2, 3)], False)
add([(D9, D9)], False)
add([(1, D9), (D9, D9), (500, 500), (500, 501)], False)
add([(7, 8)] * 4, False)
add([(3, 3), (6, 8), (3, 6), (4, 6), (6, 6), (3, 5), (4, 5)], False)


add([(1, 1)] * 3 + [(1, 3)])
add([(1, 10), (2, 2), (3, 3), (4, 4), (5, 5), (1, 1)])
add([(5, 5), (1, 6), (1, 6), (1, 6)])
add(rand_acts(12, 1, 10, 4))
add(rand_acts(30, 1, 20, 6))
add(rand_acts(40, 1, D9, D9))
add([(s, s + ri(0, 2)) for s in [ri(0, 4) * 200_000_000 + 1 for _ in range(40)]])

add(rand_acts(400, 1, 300, 60))
add([(1, ri(1, 300)) for _ in range(400)] + [(x, x) for x in range(1, 200)])
add([(D9 - ri(0, 500), D9) for _ in range(500)])


def far(main, blocks, end_at_max=False):
    out = list(main)
    for k, b in enumerate(blocks):
        base = max(e for _, e in out)
        lo = min(s for s, _ in b)
        off = base - lo + random.randint(10**15, 10**17)
        if end_at_max and k == len(blocks) - 1:
            off = MAXD - max(e for _, e in b)
        out += [(s + off, e + off) for s, e in b]
    return out


def p_all(n):              return [(1, D9)] * n
def p_firstday(n):         return [(1, ri(1, n)) for _ in range(n)]
def p_long_short(n):
    h = n // 2
    return [(1, D9)] * h + [(x, x) for x in range(1, n - h + 1)]
def p_groups(n):
    acts, b = [], 1
    while len(acts) < n:
        K = min(40_000, n - len(acts) - 1)
        if K <= 0:
            acts.append((b, b)); break
        acts += [(b + K, b + K)] + [(b, b + K + 1)] * K
        b += K + 2 + ri(0, 1000)
    return acts
def p_mixed_long(n):       return rand_acts(n // 2, 1, n // 2, 3000) + [(ri(1, 1000), D9) for _ in range(n - n // 2)]
def p_overloaded(n):       return rand_acts(n - n // 5, 1, n, 1000) + [(ri(1, 10), ri(n, 2 * n)) for _ in range(n // 5)]
def p_one_start(n):        return rand_acts(n - 3 * n // 10, 1, 10**8, 100) + [(777, 777 + ri(0, 10**6)) for _ in range(3 * n // 10)]
def p_stairs(n):           return [(x, x + ri(0, 50_000)) for x in range(1, n // 2 + 1)] + [(1, 1 + ri(0, n)) for _ in range(n - n // 2)]
def p_wide(n):             return rand_acts(n - n // 4, 1, 100_000, 100_000) + [(1, D9)] * (n // 4)
def p_two_kinds(n):        return [(ri(1, 50), ri(60_000, 200_000)) for _ in range(n // 2)] + rand_acts(n - n // 2, 1, 200_000, 20)
def p_nested(n):
    acts = []
    for g in range(2):
        base = g * 2_000_000 + 1
        acts += [(base, base + 40_000)] * (3 * n // 10) + [(base + 10_000 + i, base + 10_000 + i) for i in range(n // 5)]
    return acts
def p_end(n):              return [(D9 - 300_000 + ri(0, 1000), D9) for _ in range(n)]
def p_enough(n):           return [(1, ri(n, 3 * n)) for _ in range(n)]


N, F = MAXN, 3_000
add(far(p_all(N - F), [p_all(F)], True))
add(far(p_firstday(N - F), [p_firstday(F)]))
add(far(p_long_short(N - F), [p_long_short(F // 2), p_long_short(F // 2)]))
add(far(p_groups(N - F), [p_groups(F)]))
add(far(p_mixed_long(N - F), [p_mixed_long(F)], True))
add(far(p_overloaded(N - F), [p_overloaded(F)]))
add(far(p_one_start(N - F), [p_one_start(F // 2), p_one_start(F // 2)]))
add(far(p_stairs(N - F), [p_stairs(F)]))
add(far(p_wide(N - F), [p_wide(F)], True))
add(far(p_two_kinds(N - F), [p_two_kinds(F)]))
add(far(p_nested(N - F), [p_nested(F)]))
add(far(p_end(140_000 - F), [p_end(F)], True))
add(far(p_enough(N - F), [p_enough(F // 3) for _ in range(3)]))

for t in tests:
    assert t.endswith("\n") and "  " not in t and " \n" not in t
os.makedirs("tests", exist_ok=True)
for i, t in enumerate(tests, 1):
    with open(f"tests/{i:02d}.in", "w") as f:
        f.write(t)
