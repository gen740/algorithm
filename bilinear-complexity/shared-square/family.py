"""Compute every coefficient of a product with a common symbolic square D."""
from fractions import Fraction as Q
from operator import mul


def eight(a, b, mm=mul):
    """Use exact division on scalar integers and fractions, array division on matrices."""
    if all(isinstance(x, (int, Q)) for x in (*a, *b)):
        a, b = list(map(Q, a)), list(map(Q, b))
    # Coefficient order is 00 (D^0,D^1,D^2), 01 (0,1), 10 (0,1), 11 (0).
    lo, hi = mm(a[0], b[0]), mm(a[3], b[3])

    def branch(s):
        def pair(x):
            return x[1]+s*x[2], s*x[3]

        u, v = pair(a)
        w, z = pair(b)
        x, y = a[0]+v, b[0]+z
        pos, neg = mm(x+u, y+w), mm(x-u, y-w)
        twice = mm(a[0]+2*u+4*v, b[0]+2*w+4*z)
        even = (pos+neg)/2-lo-hi
        odd = (pos-neg)/2
        high = (twice-lo-16*hi-4*even-2*odd)/6
        return odd-high, even, high

    p, q, r = branch(1)
    x, y, z = branch(-1)
    return lo, (q+y)/2, hi, (p+x)/2, (r+z)/2, (p-x)/2, (r-z)/2, (q-y)/2


def nine(a, b, mm=mul):
    def row(x, y):
        p, q = mm(x[0], y[0]), mm(x[1], y[1])
        return p, mm(x[0]+x[1], y[0]+y[1])-p-q, q

    lo, hi = row(a[:2], b[:2]), row(a[2:], b[2:])
    mid = row([a[0]+a[2], a[1]+a[3]], [b[0]+b[2], b[1]+b[3]])
    u, v, w = [r-p-q for p, q, r in zip(lo, hi, mid)]
    return lo[0], lo[2]+hi[0], hi[2], lo[1], hi[1], u, w, v


def evaluate(c, d):
    a, b, e, x, u, y, v, z = c
    return a+d*(b+d*e), x+d*u, y+d*v, z


def walsh(v):
    out = list(v)
    step = 1
    while step < len(v):
        for i in range(len(v)):
            if i & step:
                x, y = out[i-step], out[i]
                out[i-step], out[i] = x+y, x-y
        step *= 2
    return out


def recover(samples, h):
    """Invert the Walsh submatrix on a downward-closed family, in place."""
    for bit in range(h):
        b = 1 << bit
        for s in samples:
            if s & b:
                samples[s] -= samples[s ^ b]
    for s in samples:
        samples[s] *= Q(1, (-2)**s.bit_count())
    for bit in range(h):
        b = 1 << bit
        for s in samples:
            if s & b:
                samples[s ^ b] -= samples[s]


def interpolate(points):
    # Newton divided differences, followed by conversion to monomials.
    nodes = [x for x, _ in points]
    c = [v for _, v in points]
    for degree in range(1, len(c)):
        for j in range(len(c)-1, degree-1, -1):
            c[j] = (c[j]-c[j-1])*Q(1, nodes[j]-nodes[j-degree])
    for i in reversed(range(len(c)-1)):
        for j in range(i, len(c)-1):
            c[j] -= nodes[i]*c[j+1]
    return c


def general(a, b, mm=mul):
    """Return lists of coefficients in increasing powers of D, indexed by XOR."""
    n = len(a)
    if n < 2 or n & (n-1) or len(b) != n:
        raise ValueError("two equal power-of-two lengths >= 2 required")
    h = n.bit_length()-1
    weight = [s.bit_count() for s in range(n)]
    points = [[] for _ in range(n)]
    points[0].append((0, mm(a[0], b[0])))
    solved = {}
    for t in range(1, h+1):
        limit = h+1-t

        def transform(v):
            return walsh([x*t**w for x, w in zip(v, weight)])
        x, y = transform(a), transform(b)
        known = [0]*n
        for s, poly in solved.items():
            known[s] = t**weight[s]*sum(c*t**(2*i) for i, c in enumerate(poly))
        offsets = walsh(known)
        data = {s: mm(x[s], y[s])-offsets[s] for s in range(n) if weight[s] <= limit}
        recover(data, h)
        for s, val in data.items():
            points[s].append((t*t, val*Q(1, t**weight[s])))
            if weight[s] == limit or t == h:
                solved[s] = interpolate(points[s])
    return [solved[s] for s in range(n)]
