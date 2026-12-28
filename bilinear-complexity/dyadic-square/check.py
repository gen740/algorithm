"""Check the hypotheses of the rank argument for all 3**8 coefficient arrays."""
from collections import Counter
from itertools import combinations, product
from math import isqrt


def det(a):
    return a[0]*a[3] - a[1]*a[2]


def unit(z):
    return z != 0 and abs(z) & (abs(z)-1) == 0


def classify(t):
    if not any(t):
        return 0, 0
    ranks = []
    for bit in (1, 2, 4):
        a = [t[j] for j in range(8) if not j & bit]
        b = [t[j | bit] for j in range(8) if not j & bit]
        minors = [a[i]*b[j]-a[j]*b[i] for i, j in combinations(range(4), 2)]
        ranks.append(2 if any(minors) else 1)
    if 1 in ranks:
        return max(ranks)**2, max(ranks)**2

    # Replace one slice by a sum or exchange the two. Both moves are invertible.
    if not det(a):
        if det(b):
            a, b = b, a
        else:
            a = [x+y for x, y in zip(a, b)]
    assert unit(det(a))
    p, r, s, u = a
    v, w, x, y = b
    m, n, o, h = u*v-r*x, u*w-r*y, p*x-s*v, p*y-s*w  # adj(A) B
    D = (m-h)**2 + 4*n*o
    # One of (1,0), (0,1), (1,1) gives a cyclic basis with unit determinant.
    assert any(unit(z) for z in (o, -n, h-m+o-n))
    rational = 7 if not D else 4 if D > 0 and isqrt(D)**2 == D else 6
    return rational, rational if unit(D) else 7


counts = Counter(map(classify, product((-1, 0, 1), repeat=8)))
assert counts == {(0, 0): 1, (1, 1): 128, (4, 4): 4032, (4, 7): 384,
                  (6, 6): 416, (6, 7): 640, (7, 7): 960}
print(sum(counts.values()), "arrays,", sum(n for (a, b), n in counts.items() if a != b), "gaps")
