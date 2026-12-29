"""Rational tests for two input spans. Run with Python 3.10+."""
from fractions import Fraction as F
from itertools import combinations, permutations, product


def rank(rows):
    pivots = {}
    for v in rows:
        v = list(map(F, v))
        for i in range(len(v)):
            c = v[i]
            if not c:
                continue
            if i not in pivots:
                pivots[i] = [a / c for a in v]
                break
            v = [a - c * b for a, b in zip(v, pivots[i], strict=True)]
    return len(pivots)


def square(v):
    return tuple(x*y for x in v for y in v)


def audit(ws, qs):
    b = len(ws)
    n = 1 + 3*b
    assert sum(ws) and len(qs) == b and all(ws) and all(q and q*q != 1 for q in qs)
    h = [1] + [0]*(n-1)
    target = [[[F(0) for _ in h] for _ in h] for _ in h]
    old, other, new = [], [], []
    initial, shared = [], []
    mix = [0]*n
    c = sum(w*(1-q*q) for w, q in zip(ws, qs))
    for i, (w, q) in enumerate(zip(ws, qs)):
        x, y, z = range(1+3*i, 4+3*i)
        target[0][0][0] += w
        for j in (x, y, z):
            for r, s, t in set(permutations((0, j, j))):
                target[r][s][t] += w
        for r, s, t in permutations((x, y, z)):
            target[r][s][t] += w/q

        def lift(u):
            row = [0]*n
            row[0], row[x], row[y], row[z] = u
            return row

        signs = [(1, *u) for u in product((-1, 1), repeat=3)]
        atoms = [square(u) for u in signs]
        slices = [[sum(F(w, 8)*(1+a*d*e/q)*v[k]*m[j]
                       for v, m in zip(signs, atoms) for _, a, d, e in [v])
                   for j in range(16)] for k in range(4)]
        assert rank(atoms) == 7
        for six in combinations(atoms, 6):
            assert rank([*six, *slices]) > 6
        old.extend(square(lift(u)) for u in signs[:-1])
        for a, d in product((-1, 1), repeat=2):
            v = lift([1, a, d/q, a*d])
            other.append(square(v))
            initial.append((w/4, v, v, v))
            shared.append((w/4, v, v, v))
            new.append((w/(4*q), lift([q, a, d, a*d])))
        m = w*(1-1/(q*q))
        mix[y] = m
        axis = lift([0, 0, 1, 0])
        plus, minus = lift([1, 0, 1, 0]), lift([1, 0, -1, 0])
        initial.extend([(m, h, axis, axis), (m, axis, h, axis), (m, axis, axis, h)])
        shared.extend([(m, plus, axis, plus), (m, axis, minus, axis)])
        for r, s in [(0, y), (y, 0), (y, y)]:
            other.append([int(j == n*r+s) for j in range(n*n)])
    shared.append((-1, h, mix, h))
    for program, cost in [(initial, 7*b), (shared, 6*b+1)]:
        assert len(program) == cost
        matrices = [[x*y for x in a for y in d] for _, a, d, _ in program]
        assert rank(matrices) == cost and rank(other+matrices) == 7*b
        for i, j, k in product(range(n), repeat=3):
            assert sum(w*a[i]*d[j]*e[k] for w, a, d, e in program) == target[i][j][k]
    if c:
        new.append((c, h))
    expected = 4*b + int(bool(c))
    assert len(new) == expected
    for i, j, k in product(range(n), repeat=3):
        assert sum(w*v[i]*v[j]*v[k] for w, v in new) == target[i][j][k]
    for space in (old, other):
        assert rank(space) == 7*b
        assert rank(space+[square(h)]) == 7*b+1
        assert rank(space+[square(v) for _, v in new]) == 7*b+1
        assert rank(space+[square(h)]+[square(v) for _, v in new]) == 7*b+1
        assert rank(space+[[v for row in sl for v in row] for sl in target]) == 7*b
    # Eliminate on the entire skew flattening, without the commutator formula.
    skew = [[0]*(3*n) for _ in range(3*n)]
    for a, d, idx in [(0, 1, [0]), (0, 2, range(1,n,3)), (1, 2, range(3,n,3))]:
        for j, k in product(range(n), repeat=2):
            v = sum(target[i][j][k] for i in idx)
            skew[n*a+j][n*d+k], skew[n*d+k][n*a+j] = v, -v
    assert rank(skew) == 2*expected
    print(f"b={b}  sign={7*b}  other={len(shared)}  extended={expected}  ordered entries={n**3}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    for b in range(1, 6):
        audit([F(1)]*b, [F(2)]*b)
        if b > 1:
            audit([F(1)]*(b-1)+[F(4*(b-1))], [F(2)]*(b-1)+[F(1,2)])
    audit([F(-2), F(5,3), F(2)], [F(3,2), F(-2), F(-3,5)])
