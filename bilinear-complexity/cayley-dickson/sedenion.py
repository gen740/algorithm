"""Rational trilinear product schedules in the 124 235 346 457 561 672 713 frame."""
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
from math import gcd, lcm


def read(path=Path(__file__).with_name("oct24.tsv")):
    for line in path.read_text().splitlines():
        if line and not line.startswith('#'):
            *v, d = line.split('\t')
            a, b, c = (tuple(map(int, x.split())) for x in v)
            yield Q(1, int(d)), a, b, c


def normalize(row):
    w, *forms = row
    v = []
    for f in forms:
        d = lcm(*(Q(i).denominator for i in f))
        t = tuple(int(i*d) for i in f)
        g = gcd(*t)
        if g == 0:
            return None
        if next(x for x in t if x) < 0:
            g = -g
        v.append(tuple(x//g for x in t))
        w *= Q(g, d)
    return (w, *v) if w else None


def write(rows, path):
    with path.open("w") as file:
        print('# left\tright\toutput\tdivisor', file=file)
        for w, a, b, c in rows:
            v = (a, b, tuple(x*w.numerator for x in c))
            print(*(' '.join(map(str, f)) for f in v), w.denominator, sep='\t', file=file)


def star(v):
    return (v[0], *(-x for x in v[1:]))


def rotated(w, a, b, c):
    # T(x,y,z) = Re((xy)z). Use (u x)(y u) = (u(x y))u, u = 1+e4.
    # The two multiplication maps have the following signed coordinate actions.
    # 4*1=2, 4*2=-1, 4*3=-6, 4*5=7, 4*6=3, 4*7=-5.
    m = (4, 2, -1, -6, 0, 7, 3, -5)
    l = [a[0]+a[4]]
    r = [b[0]+b[4]]
    for i, j in enumerate(m[1:], 1):
        l.append(a[i]+(1 if j > 0 else -1)*a[abs(j)])
        r.append(b[i]+(1 if j < 0 else -1)*b[abs(j)])
    t = list(c)
    t[0], t[4] = -c[4], c[0]
    return w/2, tuple(l), tuple(r), tuple(t)


def scalar(a, b):
    return (a, *([0]*7), b, *([0]*7))


def pull(v, h, k, slope):
    return (h*v[0], *v[1:], k*v[0], *(slope*x for x in v[1:]))


def projected(branch, base, rotate=True):
    scale = (Q(2), Q(-1, 2), Q(-1, 2))[branch]
    h = (0, -1, -1)[branch]
    k = ((1,-1,0), (3,1,-1), (1,-1,1))[branch]
    slope = (0,1,-1)[branch]
    for w, a, b, c in base:
        c = star(c)
        if not branch and rotate:
            w, a, b, c = rotated(w, a, b, c)
        term = normalize((scale*w, *(pull(v, h, j, slope) for v, j in zip((a,b,c), k))))
        if term:
            yield term


def defect():
    for i in range(1, 8):
        for sign in (1, -1):
            forms = []
            for d, (a,b) in zip((-2,-2,2), ((1,0),(0,1),(1,1))):
                v = list(scalar(0,d))
                v[i], v[i+8] = sign*a, sign*b
                forms.append(tuple(v))
            yield normalize((Q(1,2), *forms))
    yield Q(2), scalar(0,1), scalar(1,-1), scalar(1,0)
    yield Q(-58), scalar(0,1), scalar(0,1), scalar(0,1)


def multiply(rotate=True):
    base = tuple(read())
    for branch in range(3):
        for w, a, b, c in projected(branch, base, rotate):
            yield w, a, b, star(c)
    for w, a, b, c in defect():
        yield w, a, b, star(c)


if __name__ == "__main__":
    import sys
    write(multiply(), Path(sys.argv[1]))
