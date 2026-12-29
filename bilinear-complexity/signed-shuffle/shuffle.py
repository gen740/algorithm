"""Rational product schedules for the (2,2) shuffle, with and without signs.
SPDX-License-Identifier: Apache-2.0
"""
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb
from functools import reduce


def add(x, y, t=1):
    return tuple(a + t*b for a, b in zip(x, y))


def unit(n, i):
    return tuple(int(j == i) for j in range(n))


def axes(n):
    # Coordinates of arbitrary input arrays, row major.
    def e(i, j):
        return unit(n*n, i*n+j)
    s = [e(i, i) for i in range(n)]
    k = {}
    for i, j in combinations(range(n), 2):
        s.append(add(e(i, j), e(j, i)))
        k[i, j] = add(e(i, j), e(j, i), -1)
    return s, k


def symmetric(v):
    yield from v
    for a, b in combinations(v, 2):
        yield add(a, b)


def four(k, f):
    a, b, c, d = f
    return ((k[a,b], k[c,d], 1), (k[a,c], k[b,d], -1), (k[a,d], k[b,c], 1))


def hyperbolic(k, f):
    for x, y, sign in four(k, f):
        yield add(x, y), sign
        yield add(x, y, -1), -sign


def defect(k, f):
    # Seven perturbations. Their signed first moment vanishes, their
    # second moment is twice the desired exterior-product matrix.
    h = list(hyperbolic(k, f))
    v = reduce(add, (a for a, _ in h))
    return [(add(v, a, -2*t), t) for a, t in h] + [(tuple(2*x for x in v), 1)]


def points(n):
    """Integer simplex of total weight 4, including the boundary."""
    for bars in combinations(range(n+3), n-1):
        yield tuple(b-a-1 for a, b in zip((-1,)+bars, bars+(n+3,)))


def positive(n):
    s, k = axes(n)
    for v in points(n):
        yield tuple(x*y for x in v for y in v)
    yield from symmetric(list(k.values()))
    for v in symmetric([unit(n, i) for i in range(n)]):
        x = tuple(i*j for i in v for j in v)
        for y in k.values():
            yield add(x, y)


def exterior(n, k, strategy="auto"):
    if strategy == "auto":
        if n <= 3:
            strategy = "basis"
        elif n == 4:
            strategy = "diagonal"
        elif n == 5:
            strategy = "triangles"
        else:
            strategy = "pairs" if comb(n,4) <= comb(n,3) else "shared"
    if strategy == "basis" and n <= 3:
        yield from k.values()
    elif strategy == "diagonal" and n == 4:
        for x, _ in hyperbolic(k, range(4)):
            yield x
    elif strategy == "triangles" and n == 5:
        for ij, x in k.items():
            a, b, c = sorted(set(range(n)).difference(ij))
            y = add(add(k[a,b], k[a,c], -1), k[b,c])
            yield add(x, y)
            yield add(x, y, -1)
    elif strategy == "pairs":
        yield from k.values()
        for f in combinations(range(n), 4):
            for x, y, _ in four(k, f):
                yield add(x, y)
    elif strategy == "shared":
        yield from k.values()
        for a, b, c in combinations(range(n), 3):
            x, y, z = k[a,b], k[a,c], k[b,c]
            yield add(add(x, y), z, 2)
            yield add(add(x, y, -3), z, 6)
        for f in combinations(range(n), 4):
            yield reduce(add, (tuple(w*t for t in k[e]) for e, w in
                                zip(combinations(f, 2), (1,-3,1,6,2,6))))
    else:
        raise ValueError((n, strategy))


def signed(n, strategy="auto"):
    s, k = axes(n)
    yield from symmetric(s)
    basis = Echelon()
    for b in exterior(n, k, strategy):
        yield b
        if basis.insert(dict(enumerate(b))):
            for a in s:
                yield add(a, b)
    if len(basis.rows) != len(k):
        raise ArithmeticError("missing skew coordinate")


def perturbations(n):
    """(top, bottom) means use the form top + t * bottom, t nonzero."""
    s, k = axes(n)
    zero = (0,)*(n*n)
    for a in symmetric(s):
        yield a, zero
    for t, f in enumerate(combinations(range(n), 4), 1):
        a = tuple(sum(t**j*x for j, x in enumerate(col)) for col in zip(*s))
        for b, _ in defect(k, f):
            yield a, b
    for b in k.values():
        for a in s[comb(n-2, 2):]:
            yield a, b


def bump(row, j, x):
    v = row.get(j, 0) + x
    if v:
        row[j] = v
    else:
        row.pop(j, None)


def accumulate(row, other, a=1):
    for j, x in other.items():
        bump(row, j, a*x)


def outer(a, b):
    return {i*len(b)+j: x*y for i,x in enumerate(a) if x
            for j,y in enumerate(b) if y}


class Echelon:
    """Sparse exact row reduction with optional recovery of coefficients."""
    def __init__(self):
        self.rows = {}

    def reduce(self, row):
        row = {i: Q(x) for i,x in row.items() if x}
        coeff = {}
        while row:
            i = min(row)
            if i not in self.rows:
                break
            b, c = self.rows[i]
            a = row[i]
            accumulate(row, b, -a)
            accumulate(coeff, c, a)
        return row, coeff

    def insert(self, row, key=None):
        rest, coeff = self.reduce(row)
        if not rest:
            return False
        j = min(rest)
        p = rest[j]
        record = {}
        if key is not None:
            record = {i: -x/p for i,x in coeff.items()}
            record[key] = 1/p
        self.rows[j] = {i:x/p for i,x in rest.items()}, record
        return True

    def solve(self, row):
        rest, coeff = self.reduce(row)
        if rest:
            raise ArithmeticError("target outside the span")
        return coeff


def targets(n, negative):
    rows = [{} for _ in range(n**4)]
    for h, word in enumerate(product(range(n), repeat=4)):
        for i,j in combinations(range(4), 2):
            a,b = [word[m] for m in range(4) if m != i and m != j]
            ix = (a*n+b)*n*n + word[i]*n + word[j]
            bump(rows[h], ix, (-1)**(i+j-1) if negative else 1)
    return rows


def plan(n, negative=True):
    """Return integer forms and sparse rational readout rows in word order."""
    if n < 1:
        raise ValueError("positive alphabet size required")
    forms = list(signed(n) if negative else positive(n))
    basis = Echelon()
    for i, a in enumerate(forms):
        basis.insert(outer(a, a), i)
    return forms, [basis.solve(row) for row in targets(n, negative)]


def evaluate(schedule, a, b):
    forms, rows = schedule
    if len(a) != len(forms[0]) or len(b) != len(a):
        raise ValueError("wrong input size")
    def dot(f, z):
        return sum(v*x for v,x in zip(f, z))
    products = [dot(f, a)*dot(f, b) for f in forms]
    return [sum((w*products[i] for i,w in row.items()), Q()) for row in rows]


if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int)
    parser.add_argument("--unsigned", action="store_true")
    args = parser.parse_args()
    forms, rows = plan(args.n, not args.unsigned)
    print(json.dumps(dict(n=args.n, signed=not args.unsigned, forms=forms,
                          outputs=[{i:str(w) for i,w in row.items()} for row in rows])))
