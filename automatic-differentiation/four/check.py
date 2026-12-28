from fractions import Fraction
from itertools import product
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from four import terms, ordered, multiply

plan = list(terms())
other = list(ordered())
assert len(plan) == len(other) == 40 and max(abs(x) for _, w in plan for x in w) == 2
for i, j, k in product(range(16), repeat=3):
    got = sum(c * w[i] * w[j] * w[15-k] for c,w in plan)
    assert got == 24 * (i + j == k and (i & j) == 0)
    assert got == 3 * sum(a[i]*b[j]*c[k] for a,b,c in other)


class Block(tuple):
    def __add__(self, other):
        if other == 0:
            return self
        assert len(other) == len(self)
        return Block(x+y for x,y in zip(self,other))

    __radd__ = __add__

    def __rmul__(self, c):
        return Block(c*x for x in self)

    def __truediv__(self, c):
        return Fraction(1,c)*self


def mm(a,b):
    return Block(sum(a[3*i+r]*b[2*r+j] for r in range(3)) for i,j in product(range(2),repeat=2))


rng = Random(62)
for _ in range(12):
    left, right = [[Block(rng.randrange(-5,6) for _ in range(6)) for _ in range(16)] for _ in range(2)]
    expected = [sum(mm(left[i],right[k^i]) for i in range(16) if i&k==i) for k in range(16)]
    for mode in (False,True):
        calls = []
        def count(a,b):
            calls.append(1)
            return mm(a,b)
        assert multiply(left,right,count,symmetric=mode) == expected
        assert len(calls) == 40

# Regression witness: only the ordered version isolates the constant output.
a = [1.0]+[0.0]*14+[float(2**30)]
assert multiply(a,a,lambda x,y:x*y,symmetric=True)[0] == 0.0
assert multiply(a,a,lambda x,y:x*y)[0] == 1.0
a[1],a[-1] = a[-1],0.0
assert multiply(a,a,lambda x,y:x*y)[3] != 0.0
print("Two 40-product plans, 4096 coefficients each, 12 rectangular tests each, binary64 limitations")
