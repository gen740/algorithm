"""A small exact input with a lost coefficient in binary64."""
from fractions import Fraction as Q
import sys

from products import ROOT, cubic, schedule

sys.path.insert(0, str(ROOT/'bilinear-complexity/shared-square'))
from family import eight, nine

eps = Q(1, 2**70)
a, b = [Q(1), eps, Q(0), Q(0)], [Q(1), Q(0), Q(0), Q(0)]
for fn, field in ((schedule(cubic()), 1), (eight, 3), (nine, 3)):
    assert fn(a, b)[field] == eps
    value = fn(list(map(float, a)), list(map(float, b)))[field]
    print(fn.__name__, "expected", float(eps), "observed", value)
    assert value != float(eps)
