"""Verify the ordinary ranks from the integral definitions and curve coefficients.
Python >= 3.10, no solver, no stored ranks, primes or pencil coefficients.
"""
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement as pairs, product
from math import factorial as fac, comb, gcd, lcm
import json
from pathlib import Path


NAMES = "moments relaxation transport iterated simplex Laplace normal cosine".split()


def cell(kind, i, j, k):
    n = i+j+k
    if kind == "moments":
        return Q(1+(-1)**n, n+1)
    if kind == "relaxation":
        return Q(1, n+1) + (Q(i-j, n) if i != j else 0) - (Q(i*j, n-1) if i*j else 0)
    if kind == "transport":
        return 1 - (Q(k, n) if k else 0)
    if kind == "iterated":
        return Q(fac(i)*fac(k), fac(i+k+1)*(n+2))
    if kind == "simplex":
        return Q(fac(i)*fac(j)*fac(k), fac(n+2))
    if kind == "Laplace":
        return fac(n)
    if kind == "normal":
        return fac(n)//(2**(n//2)*fac(n//2)) if n%2 == 0 else 0
    assert kind == "cosine"
    return Q(comb(i+j, n//2), 2**(i+j)) if n%2 == 0 else 0


def shape(family):
    return ([0, 1, 3, 4], range(3)) if family == "S" else (list(range(5)), range(4))


def unit(n, i):
    return [int(j == i) for j in range(n)]


def rref(rows):
    rows = [list(map(Q, r)) for r in rows]
    pivots = []
    for col in range(len(rows[0])):
        k = len(pivots)
        j = next((j for j in range(k, len(rows)) if rows[j][col]), None)
        if j is None:
            continue
        rows[k], rows[j] = rows[j], rows[k]
        val = rows[k][col]
        rows[k] = [a / val for a in rows[k]]
        for i, row in enumerate(rows):
            if i != k and row[col]:
                rows[i] = [a - row[col]*b for a, b in zip(row, rows[k], strict=True)]
        pivots.append(col)
    return rows[:len(pivots)], pivots


def rank(rows):
    return len(rref(rows)[1])


def null(rows):
    reduced, pivots = rref(rows)
    n = len(rows[0])
    result = []
    for j in range(n):
        if j not in pivots:
            v = unit(n, j)
            for p, row in zip(pivots, reduced):
                v[p] = -row[j]
            result.append(v)
    return result


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def coordinates(basis, data):
    # Transpose and solve for all slices at once. Reconstruct each entry again.
    n = len(basis)
    rows, pivots = rref(zip(*basis, *data))
    assert pivots == list(range(n))
    answer = list(zip(*(r[n:] for r in rows)))
    for c, v in zip(answer, data, strict=True):
        assert list(v) == [dot(c, x) for x in zip(*basis)]
    return answer


def polar(x, y):
    n = len(x)//4
    def entry(a, b):
        return x[a]*y[b] + y[a]*x[b]
    return [entry(n*i+j, n*k+l) - entry(n*i+l, n*k+j)
            for i, k in combinations(range(4), 2) for j, l in combinations(range(n), 2)]


def envelope(slices):
    m, n = len(slices), len(slices[0])
    span = [polar(s, t) for s, t in pairs(slices, 2)]
    assert rank(span) == m*(m+1)//2
    orth = null(span)
    columns = [[dot(q, polar(s, unit(n, i))) for s in slices for q in orth]
               for i in range(n)]
    return null(list(zip(*columns)))


def skew_space(slices):
    # Here rows of each 4 x 3 slice are indexed by i, slices by k.
    K = [[0]*12 for _ in range(12)]
    edges = [(0, 1), (0, 2), (1, 2)]
    for j, (r, s) in enumerate(edges):
        for i, k in product(range(4), repeat=2):
            a = slices[k][3*i+j]
            K[4*r+i][4*s+k] = a
            K[4*s+i][4*r+k] = -a
    assert rank(K) == 10
    equations = []
    for u in null(list(zip(*K))):
        for col in range(3):
            equations.append([u[4*r+i]*(col == s) - u[4*s+i]*(col == r)
                              for i in range(4) for r, s in edges])
    return null(equations)


def split_mod(v, p):
    a = [x % p for x in v]
    while a and not a[-1]:
        a.pop()  # factors at infinity
    assert a
    for t in range(p):
        while len(a) > 1 and sum(c*t**i for i, c in enumerate(a)) % p == 0:
            for i in range(len(a)-1, 0, -1):
                a[i-1] = (a[i-1] + t*a[i]) % p
            assert a.pop(0) == 0
    return len(a) == 1


def primitive(v):
    den = lcm(*(x.denominator for x in v))
    a = [int(x*den) for x in v]
    return [x//gcd(*a) for x in a]


def obstruction(A, B):
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
        forms = [B] + [[a+r*b for a, b in zip(A, B)] for r in range(p)]
        if all(any(x%p for x in v) and not split_mod(v, p) for v in forms):
            return p
    raise ValueError("no obstruction")


def real_roots(a):
    # Sturm at +/- infinity, also certify that the polynomial is square-free.
    a = list(map(Q, a))
    seq = [a, [j*a[j] for j in range(1, len(a))]]
    while len(seq[-1]) > 1:
        r, b = seq[-2][:], seq[-1]
        while len(r) >= len(b):
            q = r[-1]/b[-1]
            for i in range(1, len(b)+1):
                r[-i] -= q*b[-i]
            while r and not r[-1]:
                r.pop()
        assert r
        seq.append([-x for x in r])
    def changes(sign):
        s = [v[-1]*sign**(len(v)-1) > 0 for v in seq]
        return sum(x != y for x, y in zip(s, s[1:]))
    return changes(-1)-changes(1)


def score(v):
    total = 0
    for c in ([3, 7] if len(v) == 6 else [-1, 17]):
        a = v
        ops = [(0, 1)]*2+[(1, c)] if len(v) == 6 else [(1, c)]*4
        for x, y in ops:
            n = len(a)-1
            a = [x*(n-j)*a[j] + y*(j+1)*a[j+1] for j in range(n)]
        u, w, z = a
        total += w*w - 4*u*z
    return total


def verify(family, kind, basis):
    left, right = shape(family)
    name = family+"-"+kind
    if family == "D":
        S = [[cell(kind, i, j, k) for j in right for k in range(4)] for i in left]
    elif kind in ("cosine", "transport"):
        S = [[cell(kind, i, j, k) for i in left for j in right] for k in range(4)]
    else:
        S = [[cell(kind, i, j, k) for k in range(4) for j in right] for i in left]
    d = len(basis)-1
    m = len(S)
    assert rank(S) == m and rank(basis) == d+1
    assert d == m+1-(name == "D-transport")
    E = skew_space(S) if name == "S-transport" else envelope(S)
    assert len(E) == m+2 and rank(E+basis+S) == m+2
    assert rank([polar(x, y) for x, y in pairs(basis, 2)]) == d*(d-1)//2
    points = []
    for t in range(2*d+1):
        v = [sum(a*t**i for i, a in enumerate(row)) for row in zip(*basis)]
        assert any(v) and not any(polar(v, v))
        points.append(v)
    must, extra = S, []
    if name == "D-transport":
        p, g = [1, 0, -1, -2]*4, [0, 1, 2, 3]*4
        assert all(not any(v[::4]) for v in basis)
        assert rank(basis+[p]) == rank(E+[p]) == 7 and rank(basis+[g]) == 6
        assert rank([[v[i]-v[i%4] for i in range(4,16)] for v in E]) == 5
        assert all(v[::4] == [1]*4 for v in S)
        must = [[x-y for x, y in zip(v, S[0])] for v in S[1:]]
        extra = [p]
        L = [1, -30, 210, -560, 630, -252]
        assert real_roots(L) == 5
        for j in range(5):
            assert sum(Q(x, i+j+1) for i, x in enumerate(L)) == 0
    coordinates(points[:d+1]+extra, S)
    pencil = null(coordinates(basis, must))
    A, B = map(primitive, pencil)
    prime = obstruction(A, B)
    if name != "D-transport":
        poly = [a*B[-1]-b*A[-1] for a, b in zip(A, B)]
        assert poly[-1] == 0 and poly[-2]
        count = real_roots(poly[:-1])
        if kind == "simplex":
            u, w = score(A), score(B)
            b = score([x+y for x, y in zip(A, B)])-u-w
            assert u < 0 and 4*u*w > b*b
        else:
            assert count == d-1
    print(f"{name:14}  p={prime:2}  ranks={m+2},{m+1+int(kind=='simplex')},{m+1}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    curves = json.loads(Path(__file__).with_name("curves.json").read_text())
    total = 0
    for f in ["S", "D"]:
        for name in NAMES:
            if name != "iterated":
                verify(f, name, curves.pop(f+"-"+name))
            else:
                for i, j, k in product(*shape(f), range(4)):
                    assert cell(name, i, j, k) == sum((-1)**l * comb(j, l)
                        * cell("simplex", i, l, k) for l in range(j+1))
            total += len(shape(f)[0])*len(shape(f)[1])*4
    assert not curves and total == 1024
    print("Both iterated maps verified by reflection. Ordered coefficients:", total)
