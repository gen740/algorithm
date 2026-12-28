"""Check the fourfold integer formula against the ordered product rule."""
from itertools import combinations, product
from math import comb
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from program import evaluate, plan, slots


def check(d, L, R):
    keys = slots(d)
    a, b = keys[:d+1]+list(L), keys[:d+1]+list(R)
    idx = {k: i for i, k in enumerate(keys)}
    sums = {(x, y): [0]*len(keys) for x in a for y in b}
    terms = list(plan(d, L, R))
    assert len(terms) == 2+d+comb(d, 2)+len(L)+len(R)
    for left, right, output in terms:
        for x, cx in left.items():
            for y, cy in right.items():
                v = sums[x, y]
                for k, ck in output.items():
                    v[idx[k]] += cx*cy*ck
    for (x, y), got in sums.items():
        target = [0]*len(keys)
        # Disjoint union is exactly the Leibniz rule for these slots.
        if len(x+y) <= 2 and set(x).isdisjoint(y):
            target[idx[tuple(sorted(x+y))]] = 4
        assert got == target, (d, L, R, x, y)
    return len(sums)*len(keys)


def masks(edges):
    return [s for i in range(len(edges)+1) for s in combinations(edges, i)]


standard = 0
partial = 0
for d in range(1, 13):
    edges = slots(d)[d+1:]
    for L, R in product(((), tuple(edges)), repeat=2):
        standard += check(d, L, R)
    if d <= 3:
        for L, R in product(masks(edges), repeat=2):
            if 0 < len(L) < len(edges) or 0 < len(R) < len(edges):
                partial += check(d, L, R)
    else:
        partial += check(d, edges[::2], edges[1::3])

assert standard == 1630573
# Worked example, including one-sided mixed coordinates.
a = {(): 2, (0,): 3, (1,): 5, (2,): 7, (0, 1): 11}
b = {(): 13, (0,): 17, (1,): 19, (2,): 23, (1, 2): 29}
calls = []


def counted(x, y):
    calls.append((x, y))
    return x*y


result = evaluate(3, a, b, counted)
assert len(calls) == 10
assert result == {k: 4*v for k, v in zip(slots(3), (26,73,103,137,285,188,306), strict=True)}
print(f"mixed jets: {standard} endpoint and {partial} partial-mask coefficients, 10-product example")
