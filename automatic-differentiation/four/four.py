"""Each (c,w) contributes c * w[i] * w[j] * w[15 ^ k] to 24 times C[k]."""
from itertools import combinations, product


def terms():
    bits = (1, 2, 4, 8)
    for signs in product((1, -1), repeat=3):
        if signs == (1, 1, 1):
            continue
        s = dict(zip(bits, (1,) + signs))
        p = signs[0] * signs[1] * signs[2]
        m = [0] * 16
        for i, j in combinations(bits, 2):
            m[15 ^ i ^ j] = (s[i] * s[j] - p) // 2
        for r in (1, -1):
            w = m.copy()
            for i in bits:
                w[i] = r * s[i]
            yield 3, w
        m[0] = -2 * p
        yield -6, m

    for i in bits:
        for a, b in product((1, -1), repeat=2):
            w = [0] * 16
            w[0], w[i], w[15 ^ i] = 1, a, b
            yield 6 * a * b, w
    for r, c in ((-1, 4), (1, -12), (2, 8)):
        yield c, [r] + [0] * 14 + [1]


def ordered():
    """Three ordered products replace the last three cubes. Scale is now 8."""
    for c,w in list(terms())[:37]:
        assert c % 3 == 0
        yield w,w,[c//3 * x for x in reversed(w)]
    zero, top = [1]+[0]*15, [0]*15+[1]
    yield zero,zero,[8]+[0]*14+[16]
    yield zero,top,[0]*15+[8]
    yield top,zero,[0]*15+[8]


def multiply(left, right, mm, *, symmetric=False):
    """For numpy-like matrices over characteristic zero. Use exact division for integers."""
    if len(left) != 16 or len(right) != 16:
        raise ValueError("expected all 16 subset coefficients on each side")

    def lin(w, xs):
        return sum(a * x for a, x in zip(w, xs) if a)

    z = [0] * 16
    if symmetric:
        plan = ((w,w,[c*x for x in reversed(w)]) for c,w in terms())
        scale = 24
    else:
        plan, scale = ordered(), 8
    for u,v,w in plan:
        value = mm(lin(u, left), lin(v, right))
        for k,weight in enumerate(w):
            if weight:
                z[k] += weight * value
    return [x / scale for x in z]
