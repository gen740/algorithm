"""Two 2x2 inputs, two merged corners, exact integer arithmetic."""
from itertools import product

# Evaluate both diagonals. The constant and leading products are shared.
def eight(a, b):
    def at(v, t, sign):
        p, q, r, s = v
        return p + (q+sign*r)*t + sign*s*t*t

    p, q = a[0]*b[0], a[3]*b[3]
    sides = []
    for sign in (1, -1):
        def residual(t):
            return at(a, t, sign)*at(b, t, sign)-p-q*t**4
        u, v, w = (residual(t) for t in (1, -1, 2))
        # Six times each of the three interior coefficients.
        sides.append((6*u-2*v-w, 3*(u+v), w-3*u-v))
    (l, m, h), (x, y, z) = sides
    return 12*p, m+y, 12*q, l+x, h+z, l-x, h-z, m-y


def nine(a, b):
    p, q, r, s = (x*y for x, y in zip(a, b, strict=True))

    def cross(i, j, d, e):
        return (a[i]+a[j])*(b[i]+b[j])-d-e
    x, y = cross(0, 1, p, q), cross(2, 3, r, s)
    z, w = cross(0, 2, p, r), cross(1, 3, q, s)
    return p, q+r, s, x, y, z, w, sum(a)*sum(b)-sum((p, q, r, s, x, y, z, w))


def full(a, b):
    out = [0]*9
    for i, j in product(range(4), repeat=2):
        out[i%2+j%2+3*(i//2+j//2)] += a[i]*b[j]
    return out


def fold(c):
    return c[0], c[2]+c[6], c[8], c[1], c[7], c[3], c[5], c[4]


def check(a, b):
    c = full(a, b)
    ref = fold(c)
    assert nine(a, b) == ref
    assert eight(a, b) == tuple(12*t for t in ref)
    # One additional product splits the two corners.
    q = a[1]*b[1]
    p, t, s, x, y, z, w, h = ref
    assert [p, x, q, z, h, w, t-q, y, s] == c


for a, b in product(product((-1, 0, 1), repeat=4), repeat=2):
    check(a, b)
a, b = (1, 2, 3, 4), (5, 6, 7, 8)
check(a, b)
assert fold(full(a, b)) == (5, 33, 32, 16, 52, 22, 40, 60)
print("6561 patch pairs plus worked example, integer and scaled formulas")
