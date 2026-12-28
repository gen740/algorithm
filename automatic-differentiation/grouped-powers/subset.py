"""Exact subset convolution in (n+5) * 2**(n-2) ordered products, n >= 1.

An entry is an entire coefficient (e.g. a rectangular matrix). Only mm(left,
right) may combine the two inputs. All other operations are integer linear.
See experiments/discovery/subset_products for the derivation and checks.
"""

from math import factorial, lcm, prod
from operator import mul


def product_count(n):
    if type(n) is not int or n < 0:
        raise ValueError("expected a nonnegative number of directions")
    return 1 if not n else ((n + 5) << (n - 1)) // 2


def _bits(s):
    while s:
        i = s & -s
        yield i
        s ^= i


def _sums(values, count, factor):
    """In-place subset transform, restricted to an initial ideal by weight."""
    bit = 1
    while bit < len(values):
        for start in range(bit, len(values), 2 * bit):
            for s in range(start, start + bit):
                if count[s] < 0:
                    continue
                values[s] = values[s] + factor * values[s ^ bit]
        bit <<= 1


def _shifts(data, half, sign):
    out = []
    for i in range(half):
        h = data[half + i]
        for bit in _bits(half - 1 - i):
            h = h + sign * data[i + bit]
        out.append(h)
    return out


def _input(d, shifts, half, sign, t):
    return [((-2 * sign) ** i.bit_count()) * (t * d[i] + shifts[i]) for i in range(half)]


def _weights(n, nodes):
    # Nested sets of consecutive integer nodes, opposite-side tails excluded.
    # Use the leading value A[0]B[0] as a final projective node only
    # on the empty row. This removes the factor n+1 from that row.
    den = lcm(factorial(n), *(factorial(n + 1 - r) << r for r in range(1, n)))
    row = []
    for r in range(n):
        points = nodes[: n + 2 - r]
        total = sum(points)
        entries = []
        for t in points:
            factor = prod(t - y for y in points if y != t) << r
            first = den // factor
            entries.append((first, first * (t - total)) if r else (0, first))
        row.append(entries)
    row[0].append((den, -den * sum(nodes)))
    return den, row


def scaled(left, right, mm=mul):
    """Return (denominator, numerators) for all masks, empty subset first.

    Integer inputs should use unbounded integers. For matrix inputs supply
    the ordered product as mm and allow addition, subtraction and integer
    scaling. No divisions, floating point operations or transposes are needed.
    """
    size = len(left)
    if size != len(right) or not size or size & (size - 1):
        raise ValueError("two arrays of the same positive power-of-two size required")
    if size == 1:
        return 1, [mm(left[0], right[0])]
    half = size >> 1
    n = half.bit_length()
    nodes = [((k + 1) // 2) * (-1 if k % 2 == 0 else 1) for k in range(n + 1)]
    den, weight = _weights(n, nodes)
    a = _shifts(left, half, -1)
    b = _shifts(right, half, 1)
    answer = [None] * size
    # The two transforms use complementary rows. Each active set is an
    # initial ideal, so computing differences never reads an inactive product.
    full = [0] * half
    for k, t in enumerate(nodes):
        cap = n + 1 - k
        active = [cap - s.bit_count() for s in range(half)]
        u = _input(left, a, half, -1, t)
        v = _input(right, b, half, 1, t)
        _sums(u, active, t)
        _sums(v, full, t)
        products = [mm(u[s], v[half - 1 - s]) if active[s] >= 0 else None for s in range(half)]
        _sums(products, active, -1)
        for s, p in enumerate(products):
            if active[s] < 0:
                continue
            c, d = weight[s.bit_count()][k]
            if not k:
                answer[s], answer[s + half] = c * p, d * p
            else:
                answer[s] = answer[s] + c * p
                answer[s + half] = answer[s + half] + d * p

    c, d = weight[0][-1]
    top = mm(left[0], right[0])
    answer[0] = c * top
    answer[half] = answer[half] + d * top
    for s in range(half):
        for bit in _bits(half - 1 - s):
            answer[s + half] = answer[s + half] + answer[s + bit]
    return den, answer


def plan(n):
    """Materialize the three integer factors of each product for small n.

    Vector orders are left input, right input, actual output. Use scaled()
    for direct execution with O(2**n) coefficient storage.
    """
    length = product_count(n)
    size = 1 << n

    class Vector(tuple):
        def __add__(self, other):
            return Vector(x + y for x, y in zip(self, other, strict=True))

        def __rmul__(self, a):
            return Vector(a * x for x in self)

    def unit(i, width):
        return Vector(int(i == k) for k in range(width))

    pairs = []

    def record(x, y):
        pairs.append((tuple(x), tuple(y)))
        return unit(len(pairs) - 1, length)

    basis = [unit(i, size) for i in range(size)]
    den, out = scaled(basis, basis, record)
    if len(pairs) != length:
        raise ArithmeticError("product count mismatch")
    terms = [(a, b, tuple(v[i] for v in out)) for i, (a, b) in enumerate(pairs)]
    return den, tuple(terms)
