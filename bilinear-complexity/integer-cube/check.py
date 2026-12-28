"""Exhaust all 3^8 cubes; no stored rank labels used."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from math import gcd, isqrt, lcm

pairs = list(combinations(range(4), 2))


def det(x):
    return x[0]*x[3]-x[1]*x[2]


def mix(a, b, x, y):
    return tuple(x*i+y*j for i, j in zip(a, b))


def primitive(u):
    d = gcd(*u)
    return tuple(i//d for i in u)


def outer(x, y, z):
    return tuple(a*b*c for a, b, c in product(x, y, z))


def rank_one(m):
    assert not det(m) and any(m)
    a, b, c, d = m
    u = primitive((a, c) if a or c else (b, d))
    v = (a//u[0], b//u[0]) if u[0] else (c//u[1], d//u[1])
    assert tuple(x*y for x, y in product(u, v)) == m
    return u, v


def classify(t):
    # Rational rank, least multiplier for two integral terms, least two-term
    # height at that multiplier (when it is one).
    if not any(t):
        return 0, 1, 0
    for bit in (4, 2, 1):
        a = tuple(t[i] for i in range(8) if not i & bit)
        b = tuple(t[i | bit] for i in range(8) if not i & bit)
        if all(a[i]*b[j] == a[j]*b[i] for i, j in pairs):
            return (2 if det(a) or det(b) else 1), 1, 1
    A, C = det(a), det(b)
    B = det(mix(a, b, 1, 1))-A-C
    D = B*B-4*A*C
    if D <= 0 or isqrt(D)**2 != D:
        return 3, None, None
    if A:
        roots = [(-B+sgn*isqrt(D), 2*A) for sgn in (1, -1)]
    else:
        roots = [(1, 0), (-C, B)]
    x, y = [primitive(mix(a, b, *r)) for r in roots]
    i, j = next((i, j) for i, j in pairs if x[i]*y[j] != x[j]*y[i])
    d = x[i]*y[j]-x[j]*y[i]
    def coordinates(v):
        return Q(v[i]*y[j]-v[j]*y[i], d), Q(x[i]*v[j]-x[j]*v[i], d)
    ax, ay = coordinates(a)
    bx, by = coordinates(b)
    m = lcm(*(q.denominator for q in (ax, ay, bx, by)))
    ux, vx = rank_one(x)
    uy, vy = rank_one(y)
    p, r = (int(m*ax), int(m*bx)), (int(m*ay), int(m*by))
    assert mix(outer(ux, vx, p), outer(uy, vy, r), 1, 1) == tuple(m*z for z in t)
    return 2, m, max(map(abs, ux+vx+uy+vy+p+r))


def digits(code):
    return tuple((0, 1, -1)[code//3**j % 3] for j in range(8))


def orbit(t):
    # Signed coordinate permutations on each of three axes, and axis permutations.
    coords = list(product(range(2), repeat=3))
    for perm in permutations(range(3)):
        for flip in coords:
            ix = [sum((u[perm[k]] ^ flip[k]) << (2-k) for k in range(3)) for u in coords]
            for mask in range(8):
                yield tuple(t[i]*(-1)**((mask & j).bit_count()) for j, i in enumerate(ix))


def four_exceptions():
    recipes = {
        1094: [((0, 1), (0, 1), (2, -1)), ((1, -1), (1, -1), (-1, 0)),
               ((1, 1), (1, 1), (0, 1))],
        3374: [((0, 2), (0, 1), (0, 1)), ((1, -1), (1, -1), (1, -1)),
               ((2, 0), (1, 0), (-1, 0))]}
    result = set()
    for code, terms in recipes.items():
        t = digits(code)
        assert tuple(map(sum, zip(*(outer(*term) for term in terms)))) == t
        result.update(orbit(t))
    return result | {tuple(-i for i in t) for t in result}


def main():
    v = list(product((-1, 0, 1), repeat=2))
    one = {outer(*p) for p in product(v, repeat=3)}
    two = {mix(x, y, 1, 1) for x, y in product(one, repeat=2)}
    counts, exceptions = Counter(), set()
    for t in product((-1, 0, 1), repeat=8):
        r, m, height = classify(t)
        restricted = (0 if not any(t) else 1 if t in one else 2 if t in two
                      else 3 if any(mix(t, u, 1, -1) in two for u in one) else 4)
        if restricted == 4:
            exceptions.add(t)
        rank_z = r if m == 1 else 3
        assert r <= rank_z <= restricted
        if restricted > rank_z == 2:
            assert height == 2
        counts[restricted, rank_z, r, m] += 1
    assert exceptions == four_exceptions() and len(exceptions) == 144
    for row, count in sorted(counts.items()):
        print(row, count)
    assert counts == {(0, 0, 0, 1): 1, (1, 1, 1, 1): 128, (2, 2, 2, 1): 2544,
                      (3, 2, 2, 1): 896, (3, 3, 2, 2): 592, (3, 3, 2, 3): 384,
                      (3, 3, 3, None): 1872, (4, 3, 3, None): 144}


if __name__ == "__main__":
    main()
