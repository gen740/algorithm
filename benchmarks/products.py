"""Small product schedules. Use rational scalars for proof, dense matrices for timing."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "matrix-multiplication"
sys.path.insert(0, str(ROOT / "automatic-differentiation/hyper-dual"))
from formulas import seven_graph


def cubic():
    terms = json.loads((MATRIX / "cubic-polynomial/products.json").read_text())
    return [[list(map(Q, row)) for row in term] for term in terms]


def windows():
    return [(l, w, r) for l, r, w in cubic()]


def multicomplex(h, repeat=False):
    if h < 1:
        raise ValueError("at least one generator")
    state = json.loads((MATRIX / "multicomplex/state.json").read_text())
    terms = state["base"]

    def grow(v, m):
        half = len(v)//2
        return [v[k]*m[0][2*i+j]+v[k+half]*m[1][2*i+j]
                for i in range(2) for k in range(half) for j in range(2)]

    for _ in range(h-1):
        if repeat:
            terms = [[[i*j for i in v for j in w] for v, w in zip(x, y)]
                     for x, y in product(terms, state["base"])]
        else:
            terms = [[grow(v, m) for v, m in zip(x, maps)]
                     for x, maps in product(terms, state["maps"])]
    factor = 1 if repeat else 2**((h-1)*state['shift'])
    return [(u, v, [Q(a*(-1)**(h-i.bit_count()), factor) for i, a in enumerate(w)])
            for u, v, w in terms]


def scalar(a, b, acc=None):
    return a*b if acc is None else a*b+acc


def combine(a, x, b, y):
    return x*a+y*b


def schedule(terms, mm=scalar, mix=combine, cast=Q, outputs=None):
    def sparse(rows):
        return [[(i, cast(x)) for i, x in enumerate(row) if x] for row in rows]

    l, r, w = zip(*terms)
    left, right, out = sparse(l), sparse(r), sparse(zip(*w))[:outputs]

    def lin(items, row):
        i, c = row[0]
        if len(row) == 1:
            return items[i] if c == 1 else items[i]*c
        j, d = row[1]
        val = mix(items[i], c, items[j], d)
        for j, d in row[2:]:
            if d == 1:
                val += items[j]
            elif d == -1:
                val -= items[j]
            else:
                val = mix(val, 1, items[j], d)
        return val

    def run(a, b):
        ts = [mm(lin(a, x), lin(b, y)) for x, y in zip(left, right)]
        return [lin(ts, c) for c in out]
    return run


def affine(a, b, mm=scalar, mix=combine, sx=Q(1), sy=Q(1)):
    def skip(x, y, acc=None):
        if x is None or y is None:
            return acc
        return mm(x, y, acc)
    return seven_graph((*a, None, *b, None), sx, sy, mix, skip)


def triple(a, b, mm=scalar, mix=combine, ratio=Q):
    p = mm(a[0], b[0])
    s = mm(a[0], b[7], mm(a[7], b[0]))
    la = (a[1]+a[2])+a[4]
    lb = (b[1]+b[2])+b[4]
    center = mm(la, lb)
    ys, bs = [], []
    half, three_fourths = ratio(1, 2), ratio(3, 4)
    for u, v, w in ((1, 2, 4), (1, 4, 2), (2, 4, 1)):
        def inputs(aa, ll):
            y = mix(ll, 1, aa[w], -2)
            z = aa[7-u]+aa[7-v]
            return y, mix(aa[0], 1, z, -three_fourths), mix(aa[0], 1, z, three_fourths)

        i, j, k = inputs(a, la)
        x, y, z = inputs(b, lb)
        t = mm(i+j, x+y)
        r = mm(i-j, x-y)
        h = mm(mix(i, half, k, 1), mix(x, half, z, 1))
        g = mm(mix(i, half, k, -1), mix(x, half, z, -1))
        del i, j, k, x, y, z
        first, second = t-r, h-g
        s += mix(first, ratio(-1, 6), second, ratio(1, 3))
        bs.append(mix(first, ratio(1, 8), second, ratio(1, 4)))
        t += r
        h += g
        ys.append(mix(h, ratio(1, 6), t, ratio(-1, 6)))
        del h, g, t, r, first, second
    center *= ratio(1, 4)
    for val in ys:
        center += val
    return (p, bs[0]+bs[1], bs[0]+bs[2], mix(center, 1, ys[0], -2),
            bs[2]+bs[1], mix(center, 1, ys[1], -2), mix(center, 1, ys[2], -2), s)


def verify(fn, na, nb, nc, count, coeff):
    """Exhaust all ordered basis pairs and check the actual number of products."""
    def basis(n, i):
        return [Q(j == i) for j in range(n)]

    def counted(a, b, acc=None):
        nonlocal calls
        calls += 1
        return scalar(a, b, acc)

    run = fn(counted)
    for i, j in product(range(na), range(nb)):
        calls = 0
        result = run(basis(na, i), basis(nb, j))
        assert len(result) == nc and calls == count, (len(result), calls)
        for k, value in enumerate(result):
            assert value == coeff(i, j, k), (i, j, k, value, coeff(i, j, k))
    print(na*nb*nc, "ordered coefficients OK,", count, "products")
