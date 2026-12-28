"""Independent checks of rank-one spans and interpolation determinants."""
from itertools import product
from math import comb, prod


def field(q):
    # The only non-prime case used below is F_9 = F_3[i], i^2 = -1.
    def add(x, y):
        if q != 9:
            return (x+y) % q
        return (x+y) % 3 + 3*((x//3+y//3) % 3)

    def times(x, y):
        if q != 9:
            return x*y % q
        b, a = divmod(x, 3)
        d, c = divmod(y, 3)
        return (a*c-b*d) % 3 + 3*((a*d+b*c) % 3)

    mul = [[times(i, j) for j in range(q)] for i in range(q)]
    neg = [next(j for j in range(q) if add(i, j) == 0) for i in range(q)]
    diff = [[add(i, neg[j]) for j in range(q)] for i in range(q)]
    return mul, diff


def rank(rows, mul, diff):
    basis = {}
    for v in rows:
        for i in range(len(v)):
            x = v[i]
            if not x:
                continue
            if i not in basis:
                inv = mul[x].index(1)
                basis[i] = [mul[inv][z] for z in v]
                break
            v = [diff[y][mul[x][b]] for y, b in zip(v, basis[i])]
    return len(basis)


def all_slices(h, q, mul, union=False):
    """Enumerate every projective vector, without assuming the parametrization."""
    n = 1 << h
    keys = [(i | j if union else i ^ j, (i & j).bit_count())
            for i in range(n) for j in range(n)]
    for pivot in range(n):
        for rest in product(range(q), repeat=n-pivot-1):
            x = (0,)*pivot + (1,) + rest
            coeff = {}
            for (i, j), key in zip(product(range(n), repeat=2), keys):
                value = mul[x[i]][x[j]]
                if coeff.setdefault(key, value) != value:
                    break
            else:
                yield list(coeff.values())


def dimension(h, q):
    if q % 2 == 0:
        return 2 + min(q-1, 2*h-1)
    d = (q-1)//2
    return (2 + min(d, h-1)
            + sum(comb(h, s)*min(d, h+1-s) for s in range(1, h+1)))


def determinant(a):
    """Fraction-free elimination with row pivoting on an integer matrix."""
    sign, prev = 1, 1
    for i in range(len(a)-1):
        if not a[i][i]:
            k = next(k for k in range(i+1, len(a)) if a[k][i])
            a[i], a[k] = a[k], a[i]
            sign = -sign
        for k in range(i+1, len(a)):
            for j in range(i+1, len(a)):
                val = a[i][i]*a[k][j]-a[i][j]*a[k][i]
                a[k][j], rem = divmod(val, prev)
                assert not rem
            a[k][i] = 0
        prev = a[i][i]
    return sign*a[-1][-1]


def grid(h):
    cols = [(s, s.bit_count()+2*m) for s in range(1 << h)
            for m in range(h+1-s.bit_count())]
    rows = [(0, 0)] + [(t, u) for t in range(1, h+1) for u in range(1 << h)
                       if u.bit_count() <= h+1-t]
    assert len(cols) == len(rows) == (h+2)*2**(h-1)
    return [[(-1)**((s & u).bit_count())*t**e for s, e in cols] for t, u in rows]


def predicted_det(h):
    return prod(((2*t)**s * prod(t*t-u*u for u in range(int(s != 0), t)))**comb(h, s)
                for t in range(1, h+1) for s in range(h+2-t))


def audit():
    for h, orders in [(1, [2, 3]), (2, [2, 3, 5, 7, 9, 11]), (3, [2, 3, 5])]:
        for q in orders:
            mul, diff = field(q)
            vectors = list(all_slices(h, q, mul))
            actual = rank(vectors, mul, diff)
            assert actual == dimension(h, q), (h, q, actual)
            assert (actual == (h+2)*2**(h-1)) == (h == 1 or (q % 2 == 1 and q > 2*h-1))
            print(f'h={h} q={q} directions={len(vectors)} span={actual}')
            if (h, q) == (2, 3):
                other = list(all_slices(h, q, mul, union=True))
                assert len(other) == 10 and rank(other, mul, diff) == 8
                assert len(vectors) == 6 and actual == 6
    for h in range(1, 6):
        value = abs(determinant(grid(h)))
        assert value == predicted_det(h)
        print(f'h={h} determinant OK ({value.bit_length()} bits)')


if __name__ == '__main__':
    audit()
