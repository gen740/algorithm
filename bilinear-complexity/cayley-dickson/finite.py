"""Two-level lift from the numerical four-coordinate certificate.

The three ports use different scalar maps. All non-scalar positions
use the same six directions. All numbers below are exact.
"""
from fractions import Fraction as Q
from pathlib import Path
import sys

import sedenion
from sedenion import normalize, star, write

WEIGHTS = [Q(1, 1), Q(-1, 4), Q(-1, 4), Q(1, 1), Q(-1, 4), Q(-1, 4)]

FORMS = [(1, 0, 0, -1), (1, 1, 1, -1), (1, -1, -1, -1), (1, 0, 0, 1), (1, 1, -1, 1), (1, -1, 1, 1)]

SCALARS = [[(Q(0, 1), Q(1, 1), Q(0, 1), Q(1, 1)),
  (Q(-1, 1), Q(1, 2), Q(0, 1), Q(3, 2)),
  (Q(-1, 1), Q(3, 2), Q(0, 1), Q(1, 2)),
  (Q(0, 1), Q(1, 1), Q(0, 1), Q(-1, 1)),
  (Q(-1, 1), Q(1, 2), Q(0, 1), Q(-3, 2)),
  (Q(-1, 1), Q(3, 2), Q(0, 1), Q(-1, 2))],
 [(Q(0, 1), Q(1, 1), Q(0, 1), Q(-1, 1)),
  (Q(-1, 1), Q(3, 2), Q(0, 1), Q(-1, 2)),
  (Q(-1, 1), Q(1, 2), Q(0, 1), Q(-3, 2)),
  (Q(0, 1), Q(1, 1), Q(0, 1), Q(1, 1)),
  (Q(-1, 1), Q(3, 2), Q(0, 1), Q(1, 2)),
  (Q(-1, 1), Q(1, 2), Q(0, 1), Q(3, 2))],
 [(Q(0, 1), Q(-1, 1), Q(0, 1), Q(1, 1)),
  (Q(-1, 1), Q(-3, 2), Q(0, 1), Q(1, 2)),
  (Q(-1, 1), Q(-1, 2), Q(0, 1), Q(3, 2)),
  (Q(0, 1), Q(-1, 1), Q(0, 1), Q(-1, 1)),
  (Q(-1, 1), Q(-3, 2), Q(0, 1), Q(-1, 2)),
  (Q(-1, 1), Q(-1, 2), Q(0, 1), Q(-3, 2))]]

CORRECTIONS = [[((-1, 0, 2, -1),
   (0, 1, -1, -2),
   (Q(0, 1), Q(1, 4), Q(1, 2), Q(-1, 4))),
  ((2, -1, -1, 0), (1, 2, 0, -1), (Q(0, 1), Q(1, 4), Q(1, 2), Q(1, 4))),
  ((2, -1, 1, 0), (1, 2, 0, 1), (Q(0, 1), Q(1, 4), Q(-1, 2), Q(-1, 4))),
  ((1, 0, 2, -1),
   (0, -1, -1, -2),
   (Q(0, 1), Q(1, 4), Q(-1, 2), Q(1, 4)))],
 [((-1, 2, 0, -1),
   (2, 1, -1, 0),
   (Q(0, 1), Q(-1, 4), Q(1, 2), Q(-1, 4))),
  ((1, -2, 0, -1), (2, 1, 1, 0), (Q(0, 1), Q(1, 4), Q(1, 2), Q(-1, 4))),
  ((0, -1, 1, -2),
   (1, 0, 2, 1),
   (Q(0, 1), Q(-1, 4), Q(-1, 2), Q(-1, 4))),
  ((0, 1, 1, -2),
   (1, 0, -2, -1),
   (Q(0, 1), Q(1, 4), Q(-1, 2), Q(-1, 4)))],
 [((1, 0, 2, 1), (0, -1, 1, -2), (Q(0, 1), Q(1, 4), Q(1, 2), Q(1, 4))),
  ((1, 0, -2, -1),
   (0, 1, 1, -2),
   (Q(0, 1), Q(-1, 4), Q(1, 2), Q(1, 4))),
  ((2, 1, -1, 0),
   (-1, 2, 0, -1),
   (Q(0, 1), Q(1, 4), Q(-1, 2), Q(1, 4))),
  ((2, 1, 1, 0),
   (1, -2, 0, -1),
   (Q(0, 1), Q(-1, 4), Q(-1, 2), Q(1, 4)))]]

REMAINDER = [(Q(-1, 2619), (648, -1296, 773, 341), (1, 0, 0, 0), (0, 0, 17, 14)),
 (Q(1, 13968), (9, -18, -4, 2), (525, 291, 388, -97), (3, 3, -4, -9)),
 (Q(-1, 776), (1, -2, 0, 0), (1, 0, 0, 0), (1187, 3224, -3264, -2688)),
 (Q(-1, 1728), (3, -12, 4, 4), (4, 1, 2, 1), (36, -81, -152, -77)),
 (Q(-1, 1728), (3, -12, -4, -4), (4, 1, -2, -1), (36, -81, 152, 77)),
 (Q(1, 13968), (9, -18, 4, -2), (525, 291, -388, 97), (3, 3, 4, 9)),
 (Q(1, 2), (1, -2, 0, 0), (0, 0, 8, -1), (0, 0, 0, 1)),
 (Q(-1, 1728), (3, -12, 4, 4), (0, 37, 2, 37), (0, 9, 8, 5)),
 (Q(-1, 1728), (3, -12, -4, -4), (0, 37, -2, -37), (0, 9, -8, -5))]

def multiply(base):
    """Yield ordinary multiplication in the doubled-twice Fano basis."""
    w,p,alpha,correction = WEIGHTS,FORMS,SCALARS,CORRECTIONS
    base = tuple(base)
    m=len(base[0][1])
    def bind(v, field, scalars):
        return tuple(x*s if not j else x*y
                     for y,s in zip(field,scalars) for j,x in enumerate(v))
    def embed(v,j):
        return tuple((x if i==j else 0) for x in v for i in range(m))
    for z,field,scalars in zip(w,p,zip(*alpha)):
        for scale,a,b,c in base:
            q = normalize((z*scale,*(bind(f,field,s) for f,s in zip((a,b,star(c)),scalars))))
            if q:
                yield q[0],q[1],q[2],star(q[3])
    for i,patch in enumerate(correction):
        for l,r,s in patch:
            for j in range(1,m):
                u = [embed(s,0),embed(l,j),embed(r,j)]
                q = normalize((Q(1), *(u[-i:]+u[:-i])))
                yield q[0],q[1],q[2],star(q[3])
    for w,a,b,c in REMAINDER:
        yield w, embed(a,0),embed(b,0),star(embed(c,0))


def standard_basis(rows):
    # Signed isomorphism from the ordinary recursively doubled basis to the
    # 124 235 346 457 561 672 713 frame. Apply it to each octonion block.
    bridge = (0, 1, 2, 4, 3, 7, 5, -6)

    def port(v):
        return tuple(v[j+abs(h)] * (-1 if h<0 else 1)
                     for j in range(0,len(v),8) for h in bridge)
    for w,a,b,c in rows:
        yield w,port(a),port(b),port(c)


def finite(k):
    if k==3:
        return sedenion.read()
    if k==4:
        return sedenion.multiply()
    if 5<=k<=7:
        return multiply(finite(k-2))
    raise ValueError("unsupported transfer size")


if __name__ == '__main__':
    write(standard_basis(finite(int(sys.argv[1]))), Path(sys.argv[2]))
