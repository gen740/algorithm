"""Hermitian pruning of circuit.py and a unitary DCT-II output map."""

from circuit import Coefficients, Gates
from scale_dft import count


def conjugate(z):
    return z[0], -z[1]


class RealGates(Gates):
    def walsh_real(self, x, blocks):
        n = len(x)
        if n == 1:
            return x
        step = n // self.radix(n, blocks)
        pieces = [self.walsh_real(x[i : i + step], max(0, blocks - 1)) for i in range(0, n, step)]
        result = [None] * n
        for i, p in enumerate(zip(*pieces, strict=True)):
            if blocks:
                result[i::step] = self.half(p)
            else:
                a, b = p
                result[i::step] = self.add(a, b), self.add(a, -b)
        return result

    def leaf_real(self, x, n, g, level, e, blocks):
        c = self.constants
        values = self.walsh_real([v for row in x for v in row], blocks)
        out = []
        for j, z in enumerate(values):
            if e != blocks or (level == 4 and n == 2 and j % 2):
                z = self.scale(z, c.power(blocks - e) / c.scale(level * n, j % n))
            out.append((z, c.zero))
        return [out[j : j + n] for j in range(0, n * g, n)]

    def dc(self, n, level, e, local, odd, u, w, b, d):
        c = self.constants
        r = n // 4
        if level in (0, 2) and local != odd:
            b = self.scale(b, c.power(odd - local))
        if level == 2 or (level == 0 and local != odd):
            d = self.scale(d, c.power(odd - local) / c.scale(level * n, r))
        x, y = self.add(u, b), self.add(u, -b)
        if level == 4:
            a = c.power(local - e)
            if local != e:
                x = self.scale(x, a)
            y = self.scale(y, a / c.scale(4 * n, 2 * r))
            w, d = self.pair_scale((w, d), a / c.scale(4 * n, r))
        return (x, c.zero), (w, d), (y, c.zero)

    def diagonal(self, n, level, e, local, odd, u, b, d):
        c = self.constants
        k = n // 8
        p = (b, d)
        if level == 0:
            p = self.pair_scale(p, c.angle(n, k)[0] * c.scale(2 * k, k) * c.power(odd - local))
        if level == 2:
            p = self.pair_scale(p, c.scale(n, k) * c.power(odd - local) / c.scale(2 * n, k))
        a, b = self.butterfly(u, p)
        b = conjugate(b)
        if level == 4:
            m = c.power(local - e) * c.scale(n, k)
            a = self.pair_scale(a, m / c.scale(4 * n, k))
            b = self.pair_scale(b, m / c.scale(4 * n, 3 * k))
        return a, b

    def half_spectrum(self, n, level, e, local, odd, even, b, d):
        r = n // 4
        y = [None] * (2 * r + 1)
        y[0], y[r], y[2 * r] = self.dc(
            n, level, e, local, odd, even[0][0], even[r][0], b[0][0], d[0][0]
        )
        if r > 1:
            k = r // 2
            y[k], y[k + r] = self.diagonal(n, level, e, local, odd, even[k], b[k][0], d[k][0])
        for k in range(1, r // 2):
            p, q, v, t = self.merge(
                n, k, level, e, local, odd, even[k], conjugate(even[r - k]), b[k], d[k]
            )
            y[k], y[k + r], y[2 * r - k], y[r - k] = p, q, conjugate(v), conjugate(t)
        return y

    def fft(self, x, level, e, dp):
        g, n = len(x), len(x[0])
        state = dp(n, g, level, e)
        start = self.total
        if n <= 2:
            out = self.leaf_real(x, n, g, level, e, state[1])
        else:
            _, local, odd = state
            even = self.fft([row[::2] for row in x], {0: 0, 1: 2, 2: 4, 4: 2}[level], local, dp)
            mixed = self.fft(
                [row[1::4] for row in x] + [[row[4 * j - 1] for j in range(n // 4)] for row in x],
                1,
                odd,
                dp,
            )
            out = [
                self.half_spectrum(n, level, e, local, odd, even[i], mixed[i], mixed[i + g])
                for i in range(g)
            ]
        assert self.total - start == state[0] // 2 - max(n - 2, 0) * g
        return out


def real_dft(values, method="move"):
    """Unnormalized negative-exponent real FFT, frequencies 0 through N/2."""
    n = len(values)
    if n < 1 or n & (n - 1):
        raise ValueError("expected a positive power-of-two length")
    c = RealGates(Coefficients())
    _, dp = count(n, method)
    out = c.fft([values], 0, 0, dp)[0]
    c.constants.scale.cache_clear()
    return tuple(complex(a, -b) for a, b in out), c.adds, c.mults


def dct_plan(n, method):
    _, dp = count(n, method)
    m = n.bit_length() - 1
    exponents = range(m // 2 + 1) if method in ("move", "mixed") else (0,)
    cost, e = min((dp(n, 1, 1, e)[0] // 2 + 2 * n - 2 - 2 * (m == 2 * e), e) for e in exponents)
    return dp, cost, e


def rotate(c, a, b, u, v):
    """One real two-coordinate rotation, four real scales and two sums."""
    return c.add(c.scale(a, u), -c.scale(b, v)), c.add(c.scale(a, v), c.scale(b, u))


def dct2(values, method="move"):
    """Unitary DCT-II. Free permutation followed by a scaled real FFT and rotations."""
    n = len(values)
    if n < 2 or n & (n - 1):
        raise ValueError("expected a power-of-two length >=2")
    c = RealGates(Coefficients())
    out = ii(c, values, method)
    c.constants.scale.cache_clear()
    return tuple(out), c.adds, c.mults


def ii(c, values, method):
    n = len(values)
    m = n.bit_length() - 1
    dp, cost, e = dct_plan(n, method)
    y = c.fft([list(values[::2]) + list(values[-1::-2])], 1, e, dp)[0]
    out = [None] * n
    s = c.constants

    def norm(t):
        factor = s.power((t + 1) // 2)
        return factor * s.angle(8, 1)[0] if t % 2 else factor

    for k in (0, n // 2):
        out[k] = y[k][0] if n == 4**e else c.scale(y[k][0], norm(2 * e - m))
    for k in range(1, n // 2):
        t = norm(2 * e + 1 - m) * s.scale(n, k)
        a, b = s.angle(4 * n, k)
        out[k], out[n - k] = rotate(c, *y[k], t * a, t * b)
    assert c.total == cost
    return out
