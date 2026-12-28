"""Exact arithmetic for the two maps and the finite steps of the lower bound."""
from fractions import Fraction as Q
from math import comb, factorial as f
from itertools import product


def multiply(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


def lagrange(t):
    poly = [1]
    for u in range(-3, 4):
        if u != t:
            poly = multiply(poly, [Q(-u, t-u), Q(1, t-u)])
    return poly


def plan(reflect):
    for t in range(-3, 4):
        a = [sum(c*f(i)*Q(1, f(i+k+2)) for k, c in enumerate(lagrange(t)))
             for i in range(5)]
        b = [f(j)*t**j for j in range(4)]
        if reflect:
            b = [sum(comb(j,k)*(-1)**k*b[k] for k in range(j+1)) for j in range(4)]
        yield a, b, [f(r)*t**r for r in range(4)]


def verify(reflect):
    terms = list(plan(reflect))
    assert len(terms) == 7
    for i,j,r in product(range(5), range(4), range(4)):
        want = (Q(f(i)*f(r), f(i+r+1)*(i+j+r+2)) if reflect
                else Q(f(i)*f(j)*f(r), f(i+j+r+2)))
        assert sum(a[i]*b[j]*c[r] for a,b,c in terms) == want


def finite_checks():
    a = [1,-35,560,-5040,25200,-55440]
    b = [0,1,-40,720,-7200,39600,-95040]
    for p in (a,b):
        assert p[-1] % 13
        for i in range(5):
            assert sum(Q(v, f(i+k+2)) for k,v in enumerate(p)) == 0
    while b:
        while len(a) >= len(b):
            h = a[-1]*pow(b[-1], -1, 13) % 13
            for k,v in enumerate(reversed(b)):
                a[-1-k] = (a[-1-k] - h*v) % 13
            while a and not a[-1]:
                a.pop()
        a,b = b,a
    assert a == [4]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    verify(False)
    verify(True)
    finite_checks()
    print("2 x 80 coefficients OK, annihilators OK, gcd mod 13 constant")
