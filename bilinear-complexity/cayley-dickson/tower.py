"""Two Cayley-Dickson doublings at once. Only ordinary integer arithmetic is needed."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys

from sedenion import star, write


# Sparse Gaussian integer linear forms, as (index, real, imaginary) triples.
def basis(i):
    return ((i, 1, 0),)


def lin(*terms):
    # Multipliers are powers of i, written as integers modulo four.
    row = {}
    for phase, v in terms:
        for j, a, b in v:
            u, w = row.get(j, (0,0))
            c, d = ((a,b),(-b,a),(-a,-b),(b,-a))[phase%4]
            row[j] = (u+c, w+d)
    return tuple((j,x,y) for j,(x,y) in row.items() if x or y)


def split(axis, n):
    a,b = [0]*n,[0]*n
    for j,x,y in axis:
        a[j], b[j] = x,y
    return tuple(a), tuple(b)


# Five-product determinant reproduced by algobnn.exterior.paired_products.
DET2 = (
    ((0,1,-1), (0,1,1), (1,0,1)),
    ((0,1,1), (0,1,-1), (-1,0,1)),
    ((1,-1,0), (1,1,0), (0,0,2)),
    ((1,0,-1), (1,0,1), (0,-1,-1)),
    ((1,0,1), (1,0,-1), (0,1,-1)),
)


def determinant(scale, r, s, t):
    def pull(v):
        return lin(*((0 if x>0 else 2, w)
                     for x,w in zip(v, (r,s,t)) for _ in range(abs(x))))
    for u,v,w in DET2:
        yield scale/2, pull(u), pull(v), pull(w)


def imaginary(forms, scale=Q(1), mode='paired'):
    """Trilinear Re((xy)z) restricted to imaginary coordinates, extended to Q(i)."""
    size = len(forms)
    if size == 2:
        return
    if size == 4:
        yield from determinant(-scale, *forms[1:])
        return
    if mode != 'paired':
        m = size//2
        for phase in (1,3):
            child = [()] + [lin((0,forms[j]), (phase,forms[j+m])) for j in range(1,m)]
            yield from imaginary(child, scale/2, mode)
        for j in range(1,m):
            if mode == 'single':
                yield from determinant(scale, forms[m], forms[j], forms[m+j])
            else:
                r,s,t = forms[m],forms[j],forms[m+j]
                for x,y,z in ((r,s,t),(s,t,r),(t,r,s)):
                    yield scale, x,y,z
                    yield -scale, x,z,y
        return
    m = size//4
    # The four pure projections have labels (1, i*t, i*s, -s*t).
    for u,v in product((1,3), repeat=2):
        child = [()] + [lin((0,forms[j]), (u,forms[m+j]), (v,forms[2*m+j]),
                            (u+v,forms[3*m+j])) for j in range(1,m)]
        yield from imaginary(child, scale/4, mode)

    a,b,c = (forms[j*m] for j in (1,2,3))
    yield from determinant(-scale,a,b,c)
    for j in range(1,m):
        x,y,z,w = (forms[j+i*m] for i in range(4))
        for phase in (1,3):
            # M1 +- i M2 = (x -+ i w) wedge (y +- i z).
            yield from determinant(scale/2, lin((0,a),(1,c),(-phase,b)),
                                   lin((0,x),(-phase,w)), lin((0,y),(phase,z)))
        # M1 + i M3 = (x - i z) wedge (y - i w).
        yield from determinant(scale, lin((3,c),), lin((0,x),(3,z)), lin((0,y),(3,w)))


def root(n):
    """The real top-level residual is a sum of quaternions with two shared scalars."""
    m = n//2
    a,b = basis(0),basis(m)
    for j in range(1,m):
        # In this order Re((pq)r) = minus XOR convolution plus four corrections.
        f = (a,b,basis(m+j),basis(j))
        for u,v in product((0,2), repeat=2):
            h = lin((0,a),(u,b),(v,f[2]),(u+v,f[3]))
            yield Q(-1,4), h,h,h
        for r,s,t in ((2,1,3),(3,2,1),(1,3,2)):
            yield Q(2), f[r],f[s],f[t]
    yield Q(2), a,a,a
    if m>2:
        for phase in (0,2):
            h = lin((0,a),(phase,b))
            yield Q(m-2,2), h,h,h


def schedule(level, mode='paired'):
    n = 1<<level
    if level < 2:
        raise ValueError('level >= 2 required')
    m = n//2
    for w, a, b, c in root(n):
        yield w, split(a,n)[0], split(b,n)[0], star(split(c,n)[0])
    forms = [()] + [((i,1,0), (i+m,0,1)) for i in range(1,m)]
    # Re(abc) on complex values is the sum of three real products.
    for w,a,b,c in imaginary(forms, mode=mode):
        ax, ay = split(a,n)
        bx, by = split(b,n)
        cx, cy = split(c,n)
        yield w, ax,bx,star(tuple(x+y for x,y in zip(cx,cy)))
        yield w, ay,by,star(tuple(y-x for x,y in zip(cx,cy)))
        yield -w, tuple(x+y for x,y in zip(ax,ay)), tuple(x+y for x,y in zip(bx,by)), star(cy)


def count(level, mode='paired'):
    def inner(n):
        if n == 1:
            return 0
        if n == 2:
            return 5
        if mode == 'paired':
            return 4*inner(n-2) + 15*(2**(n-2)-1)+5
        return 2*inner(n-1) + (5 if mode=='single' else 6)*(2**(n-1)-1)
    return 3*inner(level-1)+7*(2**(level-1)-1)+(1 if level==2 else 3)


if __name__ == '__main__':
    write(schedule(int(sys.argv[1]), *sys.argv[3:]), Path(sys.argv[2]))
