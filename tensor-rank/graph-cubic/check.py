# SPDX-License-Identifier: Apache-2.0
"""Exact ordered-coefficient checks for graph trace cubics. No external data."""

from fractions import Fraction as Q
from itertools import combinations, product
from math import lcm

# Vertices 0,1 on one side and 2,3 on the other. Opposite edges come in pairs.
CYCLE = ((0, 3), (1, 2), (0, 2), (1, 3))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def basis(i, n):
    return tuple(int(i == j) for j in range(n))


def add(*terms):
    return tuple(map(sum, zip(*terms)))


def mul(k, vector):
    return tuple(k * x for x in vector)


def compact():
    """Yield (weight, form) for 22500 times the four-cycle tensor."""
    for i, (u, v) in enumerate(CYCLE):
        for sign in (-1, 1):
            yield 225, tuple(2 * int(j in (u, v)) + sign * 5 * int(j == 4+i)
                             for j in range(8))
    for i in range(4):
        yield 4, tuple(16 if j == i else 1 if j == (i ^ 1) else -4
                       for j in range(4)) + (0,) * 4
    yield -576, (1,) * 4 + (0,) * 4


def family(a, b):
    """Rational weighted cubes for arbitrary rational parameters except 0, 1, -1."""
    def circle(t):
        t = Q(t)
        require(t not in (0, -1, 1), "invalid parameter")
        return t / (1 + t*t), (t*t - 1) / (1 + t*t)

    x, p = circle(a)
    y, q = circle(b)
    for i, (u, v) in enumerate(CYCLE):
        h = add(basis(u, 8), basis(v, 8))
        r = x if i < 2 else y
        for sign in (-1, 1):
            yield r*r / 2, add(h, mul(sign / r, basis(4+i, 8)))
    s, t, u, v = [row + (0,) * 4 for row in (
        (1, 1, 1, 1), (1, 1, -1, -1), (1, -1, 1, -1), (1, -1, -1, 1))]
    for i, j in product((-1, 1), repeat=2):
        yield 1 / (64*p*q), add(mul(p*q, s), mul(i*j, t), mul(i*q, u), mul(j*p, v))
    yield -x*x*y*y, s


def matching(n, edges):
    used = set()
    for i, edge in enumerate(edges, n):
        for v in edge:
            require(v not in used, "not a matching")
            used.add(v)
            for sign in (-1, 1):
                yield Q(1, 2), add(basis(v, n + len(edges)), mul(sign, basis(i, n + len(edges))))
    for v in range(n):
        if v not in used:
            yield 1, basis(v, n + len(edges))


def trace(n, edges):
    """Direct matrix units. Count oriented closed walks of length three."""
    units = [[(i, i)] for i in range(n)] + [[(i, j), (j, i)] for i, j in edges]
    return tuple(sum(int(b == c and d == e and f == a)
                     for (a, b), (c, d), (e, f) in product(x, y, z))
                 for x, y, z in product(units, repeat=3))


def expand(terms, target, scale=1):
    """Clear denominators one term at a time before expanding the three factors."""
    rows = []
    for weight, form in terms:
        d = lcm(*(v.denominator for v in form))
        rows.append((Q(weight) / d**3, tuple(int(d*v) for v in form)))
    den = lcm(*(w.denominator for w, _ in rows))
    data = [(int(w*den), v) for w, v in rows]
    n = len(rows[0][1])
    require(n**3 == len(target) and all(len(v) == n for _, v in rows), "wrong shape")
    for coefficient, (i, j, k) in zip(target, product(range(n), repeat=3)):
        actual = sum(w*v[i]*v[j]*v[k] for w, v in data)
        require(actual == den*scale*coefficient, f"mismatch at {(i, j, k)}")
    return len(rows)


def check_matching():
    count = 0
    for n in range(1, 7):
        pairs = tuple(combinations(range(n), 2))
        for m in range(n//2 + 1):
            for edges in combinations(pairs, m):
                if len(set().union(*edges)) != 2*m:
                    continue
                size = expand(matching(n, edges), trace(n, edges))
                require(size == n+2*m, "wrong matching length")
                count += 1
    return count


def main():
    target = trace(4, CYCLE)
    require(expand(compact(), target, 22500) == 13, "wrong compact length")
    # Each ordered error has numerator of degree <= 8 in each parameter
    # after multiplication by the two factors described in cycle.md.
    for a, b in product(range(2, 11), repeat=2):
        require(expand(family(a, b), target) == 13, "wrong family length")
    require(expand(family(Q(-2, 3), Q(5, 7)), target) == 13, "rational test")
    bad = list(compact())
    w, v = bad[-1]
    bad[-1] = (-w, v)
    try:
        expand(bad, target, 22500)
    except ValueError as err:
        require("mismatch at" in str(err), "unexpected failure")
    else:
        raise ValueError("missed a changed sign")
    print("cycle: 512 ordered coefficients per test, 81 interpolation points,",
          "one rational pair, compact formula, rejected a sign error")
    print("labelled matchings through six vertices:", check_matching())


if __name__ == "__main__":
    main()
