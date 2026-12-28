from fractions import Fraction
from itertools import product

def multiply(left, right):
    a, b, c, d = left
    e, f, g, h = right
    p, q, r = a*e, a*h, d*e
    u, v = (b+c)*(f+g), (b-c)*(f-g)
    w, z = (a+b+c)*(e+f+g)-u, (a+b-c)*(e+f-g)-v
    return p, (w+z)/2-p, (w-z)/2, q+r+(u-v)/2

basis = [tuple(Fraction(i == j) for i in range(4)) for j in range(4)]
for i, j in product(range(4), repeat=2):
    expected = (0,)*4 if i & j else basis[i | j]
    assert multiply(basis[i], basis[j]) == expected
print("hyper-dual multiplication, 16 basis pairs")
