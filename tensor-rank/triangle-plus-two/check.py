"""Independent exact check for a six-coordinate symmetric tensor. Python 3.10+."""
from fractions import Fraction as Q
from itertools import permutations, product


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
            v = [int(i == j) for i in range(n)]
            for p, row in zip(pivots, reduced):
                v[p] = -row[j]
            result.append(v)
    return result


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def tensor():
    T = [[[0]*6 for _ in range(6)] for _ in range(6)]
    T[0][0][0] = 1
    for item in [(1, 2, 3)]+[(0, i, i) for i in range(1, 6)]:
        for a, b, c in set(permutations(item)):
            T[a][b][c] = 1
    return T


def constraints(T, triple):
    M = [[0]*18 for _ in range(18)]
    edges = [(0, 1), (0, 2), (1, 2)]
    for (r, s), linear in zip(edges, triple, strict=True):
        for i, j in product(range(6), repeat=2):
            entry = dot(T[i][j], linear)
            M[6*r+i][6*s+j] = entry
            M[6*s+i][6*r+j] = -entry
    if rank(M) != 16:
        return []
    rows = []
    for u in null(list(zip(*M))):
        for j in range(3):
            row = []
            for i, k in product(range(6), repeat=2):
                row.append(sum((u[6*r+i]*(j == s)-u[6*s+i]*(j == r))*f[k]
                               for (r, s), f in zip(edges, triple)))
            rows.append(row)
    return rows

def vector(letters):
    return [int(c in letters) for c in "hxyzuv"]


def verify(T):
    probes = [("xyu", "xzv"), ("xyu", "xuv"), ("xyu", "yzv"),
              ("xyu", "yuv"), ("xyu", "zuv"), ("xyv", "xzu"),
              ("xyv", "xuv"), ("xyv", "yzu"), ("xzu", "xuv")]
    rows = []
    dims = []
    for a, b in probes:
        eq = constraints(T, [vector(s) for s in ("h", a, b)])
        assert len(eq) == 6
        rows.extend(eq)
        dims.append(36-rank(rows))
    assert dims == [30, 25, 21, 20, 17, 14, 12, 11, 10]
    print("Pair space dimensions:", dims)
    mask = "".join(["abcdef", "bmdc..", "cdmb..", "dcbm..", "e...gj", "f...jk"])
    directions = [[int(q == letter) for q in mask] for letter in "abcdefmgjk"]
    assert len(mask) == 36 and rank(directions) == 10
    assert all(dot(row, v) == 0 for row in rows for v in directions)
    assert sum(x != 0 for sl in T for row in sl for x in row) == 22


def constructions(T):
    # Each atom carries (weight times 4, integer vector, imaginary coordinate).
    first = [(1, [1, s, t, s*t, 0, 0], None) for s, t in product([-1, 1], repeat=2)]
    pu = [(2, [1, 0, 0, 0, s, 0], None) for s in (-1, 1)]
    pv = [(2, [1, 0, 0, 0, 0, s], None) for s in (-1, 1)]
    pi = [(-2, [1, 0, 0, 0, 0, s], 5) for s in (-1, 1)]
    for program in (first + pu + pv + [(-8, vector("h"), None)], first + pu + pi):
        for i, j, k in product(range(6), repeat=3):
            real = imag = 0
            for w, v, index in program:
                t = w*v[i]*v[j]*v[k]
                power = (i, j, k).count(index)
                real += (1, 0, -1, 0)[power]*t
                imag += (0, 1, 0, -1)[power]*t
            assert real == 4*T[i][j][k] and imag == 0
        print(len(program), "terms, all 216 ordered coefficients verified")
    assert rank([[1, a, b, a*b] for a, b in product((-1, 1), repeat=2)]) == 4


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    target = tensor()
    verify(target)
    constructions(target)
