"""Type-I cosine transform by transposing counted real circuits."""

from circuit import Coefficients, Gates
from real_circuit import RealGates, rotate
from scale_dft import count, ordinary


def published(n):
    m = n.bit_length() - 1
    saving = 8 * n * (m + 1) - 12 * n + 8 - ordinary(2 * n)
    assert saving % 4 == 0
    return 2 * n * m - 3 * n + 2 * m + 5 - saving // 4


def iii_plan(n, mode):
    _, dp = count(n, mode)
    es = range((n.bit_length() - 1) // 3 + 1) if mode == "move" else [0]
    price, e = min((dp(n, 1, 1, e)[0] // 2 + 2 * n - 3 + int(e != 0), e) for e in es)
    return price, e, dp


def price(n, mode):
    if n <= 2:
        return 2 if n == 1 else 5
    return price(n // 2, mode) + iii_plan(n // 2, mode)[0] + n + 1


class Tape(RealGates):
    """Emit signed, one-based wires. Transpose by reversing every edge."""

    def __init__(self, n, constants):
        super().__init__(constants)
        self.nodes = [None] * (n + 1)
        self.n = n

    def add(self, a, b):
        assert a and b
        self.adds += 1
        self.nodes.append((a, b, None))
        return len(self.nodes) - 1

    def scale(self, x, k):
        assert x
        self.mults += 1
        self.nodes.append((x, None, k))
        return len(self.nodes) - 1

    def transpose(self, labels, values, c):
        n = self.n
        start = c.adds, c.mults
        accum = [None] * len(self.nodes)

        def put(i, value):
            a = abs(i)
            if i < 0:
                value = -value
            accum[a] = value if accum[a] is None else c.add(accum[a], value)

        for j, x in zip(labels, values, strict=True):
            put(j, x)
        for j in range(len(accum) - 1, n, -1):
            a, b, k = self.nodes[j]
            t = accum[j]
            assert t is not None
            if b is None:
                put(a, c.scale(t, k))
            else:
                put(a, t)
                put(b, t)
        assert all(v is not None for v in accum[1 : n + 1])
        assert c.adds - start[0] == self.adds and c.mults - start[1] == self.mults
        return accum[1 : n + 1]


def iii(c, x, mode):
    n = len(x)
    cost, e, dp = iii_plan(n, mode)
    s = c.constants
    t = Tape(n, s)
    variables = list(range(1, n + 1))
    y = t.fft([variables[::2] + variables[-1::-2]], 1, e, dp)[0]
    out = [None] * n
    out[0] = y[0][0] if not e else t.scale(y[0][0], s.power(e))
    out[n // 2] = t.scale(y[n // 2][0], s.power(1 + e) * s.angle(8, 1)[0])
    for k in range(1, n // 2):
        a, b = s.angle(4 * n, k)
        z = s.power(1 + e) * s.scale(n, k)
        out[k], out[n - k] = rotate(t, *y[k], z * a, z * b)
    assert t.total == cost
    return t.transpose(out, x, c)


def type_one(c, x, mode):
    n = len(x) - 1
    start = c.total
    out = [None] * (n + 1)
    if n == 1:
        out = [c.add(x[0], x[1]), c.add(x[0], -x[1])]
    else:
        a = [c.add(x[i], x[n - i]) for i in range(n // 2)]
        a.append(c.scale(x[n // 2], c.constants.power(1)))
        b = [c.add(x[i], -x[n - i]) for i in range(n // 2)]
        out[::2] = type_one(c, a, mode)
        out[1::2] = iii(c, b, mode) if n >= 4 else b
    assert c.total - start == price(n, mode)
    return out


def dct1(values, method="move"):
    n = len(values) - 1
    if n < 1 or n & (n - 1):
        raise ValueError("expected N+1 real values for a power of two N")
    c = Gates(Coefficients())
    y = type_one(c, values, method)
    c.constants.scale.cache_clear()
    return tuple(y), c.adds, c.mults
