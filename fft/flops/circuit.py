"""Counted real linear gates for an unnormalized complex DFT.

Omit the scales between a half-Walsh leaf and a modified split-radix
parent whenever they can be absorbed in already charged constants.
"""

from functools import cache
from math import cos, sin, tau

from scale_dft import count


class Coefficients:
    """Input-independent real constants. Override angle for formal verification."""

    one = 1
    zero = 0

    @staticmethod
    def power(exponent):
        return 2.0**exponent

    def angle(self, n, k):
        if not k:
            return self.one, self.zero
        c = cos(tau * k / n)
        return c, c if 8 * k == n else sin(tau * k / n)

    def __init__(self):
        self.scale = cache(self._scale)

    def _scale(self, n, k):
        if n <= 4:
            return self.one
        j = k % (n // 4)
        c, s = self.angle(n, j)
        return (c if 8 * j <= n else s) * self.scale(n // 4, j)


class Gates:
    def __init__(self, constants):
        self.constants = constants
        self.adds = self.mults = 0

    @property
    def total(self):
        return self.adds + self.mults

    def add(self, a, b):
        self.adds += 1
        return a + b

    def scale(self, a, c):
        self.mults += 1
        return a * c

    def pair_sum(self, a, b):
        return self.add(a[0], b[0]), self.add(a[1], b[1])

    def pair_scale(self, a, c):
        return self.scale(a[0], c), self.scale(a[1], c)

    def butterfly(self, a, b):
        return self.pair_sum(a, b), self.pair_sum(a, (-b[0], -b[1]))

    @staticmethod
    def radix(n, blocks):
        if not blocks:
            return 2
        k = n.bit_length() - 1
        assert 2 * blocks <= k
        return 4 if k < 3 * blocks else 8

    def half(self, x):
        """H4/2 or H8/2 in standard Walsh order."""
        if len(x) == 4:
            a, b, c, d = x
            op = self.add
            t = self.scale(op(op(a, b), op(c, -d)), self.constants.power(-1))
            return op(t, d), op(t, -b), op(t, -c), op(a, -t)
        assert len(x) == 8
        # H8/2 uses starting sign mask 5 in find_half.py.
        op = self.add
        a, b, c, d = op(x[1], -x[0]), op(x[3], -x[2]), op(x[4], x[5]), op(x[6], x[7])
        e, f = op(a, b), op(c, d)
        t = self.scale(op(e, f), self.constants.power(-1))
        u = op(t, -x[4])
        v, w = op(x[7], -u), op(u, -x[6])
        z = op(t, x[0])
        q, r = op(z, -x[3]), op(z, x[2])
        return (r, -w, op(q, -d), op(v, b), op(r, -f), op(w, -e), op(q, -c), -op(v, a))

    def walsh(self, x, blocks):
        """Complex pairs. Return 2^-blocks Hx. Permutations and negations are free."""
        n = len(x)
        if n == 1:
            return x
        size = self.radix(n, blocks)
        step = n // size
        pieces = [
            self.walsh(x[j : j + step], blocks - int(bool(blocks))) for j in range(0, n, step)
        ]
        out = [None] * n
        for i, parts in enumerate(zip(*pieces, strict=True)):
            if blocks:
                a, b = zip(*parts, strict=True)
                values = zip(self.half(a), self.half(b), strict=True)
            else:
                values = self.butterfly(*parts)
            for j, y in enumerate(values):
                out[i + j * step] = y
        return out

    def leaf(self, x, n, g, level, e, blocks):
        c = self.constants
        results = self.walsh([v for row in x for v in row], blocks)
        out = []
        for j, z in enumerate(results):
            if e != blocks or (level == 4 and n == 2 and j % 2):
                z = self.pair_scale(z, c.power(blocks - e) / c.scale(level * n, j % n))
            out.append(z)
        return [out[j : j + n] for j in range(0, n * g, n)]

    def merge(self, n, k, level, e, local, odd, u, w, b, delta):
        """Combine one complex frequency quartet of scaled child outputs."""
        r = n // 4
        coef = self.constants
        co, si = coef.angle(n, k)
        z = (-delta[1], delta[0])
        add, times = self.pair_sum, self.pair_scale

        def neg(a):
            return -a[0], -a[1]

        if k == 0:
            p, q = b, z
            if level == 0 and local != odd:
                s = coef.power(odd - local)
                p, q = times(b, s), times(z, s)
        elif 8 * k == n:
            p, q = self.butterfly(z, b)
            if level == 0:
                s = co * coef.scale(r, k) * coef.power(odd - local)
                p, q = times(p, s), times(q, s)
        elif level == 0:
            a = coef.scale(r, k) * coef.power(odd - local)
            p = add(times(b, co * a), times(z, si * a))
            q = add(times(z, co * a), neg(times(b, si * a)))
        elif 8 * k < n:
            p = add(b, times(z, si / co))
            q = add(z, neg(times(b, si / co)))
        else:
            p = add(z, times(b, co / si))
            q = add(neg(b), times(z, co / si))
        if level == 2:
            a = coef.scale(n, k) * coef.power(odd - local)
            if k or odd != local:
                p = times(p, a / coef.scale(2 * n, k))
            q = times(q, a / coef.scale(2 * n, k + r))
        y0, y2 = self.butterfly(u, p)
        y1, y3 = self.butterfly(w, q)
        ys = [y0, y1, y2, y3]
        if level == 4:
            for j, y in enumerate(ys):
                l = k + j * r
                if l or e != local:
                    ys[j] = times(
                        y, coef.scale(n, l) * coef.power(local - e) / coef.scale(4 * n, l)
                    )
        return ys


def forward(values, method="move", *, sign=-1):
    """Return the DFT and charged gate counts, with either exponent sign."""
    if sign not in (-1, 1):
        raise ValueError("sign must be +1 or -1")
    n = len(values)
    if n < 1 or n & (n - 1):
        raise ValueError("expected a positive power-of-two length")
    total, dp = count(n, method)
    gates = Gates(Coefficients())
    out = build(gates, [(z.real, z.imag) for z in values], dp, sign)
    assert total == gates.total
    gates.constants.scale.cache_clear()
    return tuple(complex(a, b) for a, b in out), gates.adds, gates.mults


def build(gates, rows, dp, sign):
    def recurse(x, level, e):
        g, m = len(x), len(x[0])
        state = dp(m, g, level, e)
        start = gates.total
        if m <= 2:
            out = gates.leaf(x, m, g, level, e, state[1])
        else:
            _, local, odd = state
            r = m // 4
            a = recurse([row[::2] for row in x], {0: 0, 1: 2, 2: 4, 4: 2}[level], local)
            b = recurse(
                [row[1::4] for row in x] + [[row[4 * j - 1] for j in range(r)] for row in x], 1, odd
            )
            out = [[None] * m for _ in x]
            for i, row in enumerate(out):
                for k in range(r):
                    row[k::r] = gates.merge(
                        m, k, level, e, local, odd, a[i][k], a[i][k + r], b[i][k], b[i + g][k]
                    )
        assert gates.total - start == state[0], (m, g, level, e, gates.total - start, state[0])
        return out

    out = recurse([rows], 0, 0)[0]
    if sign < 0:
        out[1:] = out[:0:-1]
    return out
