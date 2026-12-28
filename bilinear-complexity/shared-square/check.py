from fractions import Fraction as Q
from itertools import product
from random import Random

from audit import audit
from family import eight, nine, general, evaluate


def reference(a, b, h):
    rows = [[0]*(h+1-s.bit_count()) for s in range(1 << h)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            rows[i ^ j][(i & j).bit_count()] += x*y
    return rows


def check(fn, a, b, count):
    calls = 0

    def mm(x, y):
        nonlocal calls
        calls += 1
        return x*y
    out = fn(a, b, mm)
    assert calls == count
    return out


x = [10**30, 1, 0, 0]
y = [1, 0, 0, 0]
assert eight(x, y) == nine(x, y)

rng = Random(740)
for h in range(1, 9):
    n = 1 << h
    count = (h+2)*(n//2)
    if h <= 4:
        basis = [[Q(i == j) for i in range(n)] for j in range(n)]
        pairs = product(basis, repeat=2)
    else:
        pairs = [([Q(rng.randint(-7, 7)) for _ in range(n)],
                  [Q(rng.randint(-7, 7)) for _ in range(n)]) for _ in range(3)]
    for a, b in pairs:
        ref = reference(a, b, h)
        assert check(general, a, b, count) == ref
        if h == 2:
            for fn, size in ((eight, 8), (nine, 9)):
                out = check(fn, a, b, size)
                assert list(out) == sum(ref, [])
                for d in (-1, 0, 1, Q(7, 11)):
                    assert list(evaluate(out, d)) == [
                        sum(x*d**j for j, x in enumerate(row)) for row in ref]
    print("h =", h, "products =", count, "OK")

# Independently enumerate every nonzero rank-one slice up to scalar over F3 for h=2.
lines = set()
for x in product(range(3), repeat=4):
    if not any(x):
        continue
    if x[1]**2 % 3 == x[2]**2 % 3 and (x[0]*x[3]-x[1]*x[2]) % 3 == 0:
        lines.add(tuple(i*j % 3 for i in x for j in x))
assert len(lines) == 6
print("F3: only six rank-one directions for eight coordinates")

audit()
