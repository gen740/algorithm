"""Synthesize a Walsh basis for the endpoint and interior forms of a DCT-IV."""

from collections import defaultdict

from circuit import Coefficients
from real_circuit import RealGates
from scale_cosine import plan


def negate(p):
    return tuple(-v for v in p)


def split(x, stride):
    # A type-III cosine, plus a type-III sine expressed as sign-reversed cosine.
    h = len(x) // stride
    gap = stride // 2
    offset = gap - 1
    w = [x[offset]]
    v = [x[-1]]
    for j in range(1, h):
        p = stride * j + offset
        q = len(x) - stride * j - 1
        w.append(x[p] + x[p - gap])
        v.append(x[q] + negate(x[q + gap]))
    return w, v


def identify(rows):
    """Find signed permutations D,P,Q,E with rows = DP H Q E, verify all signs."""
    ordered = sorted(abs(i) for i in rows[0])
    size = len(ordered)
    assert len(rows) == size and size & (size - 1) == 0
    assert all(sorted(abs(i) for i in row) == ordered for row in rows)

    def mask(row):
        return sum((entry < 0) << j for j, entry in enumerate(sorted(row, key=abs)))

    starter = mask(rows[0])
    v = [mask(row) ^ starter for row in rows]
    sign = [x & 1 for x in v]
    v = [x if not flag else x ^ ((1 << size) - 1) for x, flag in zip(v, sign, strict=True)]
    coords = {0: 0}
    basis = []
    for x in v:
        if x not in coords:
            next_bit = len(coords)
            coords.update({y ^ x: z | next_bit for y, z in coords.items()})
            basis.append(x)
    assert len(coords) == len(set(v)) == size
    columns = [sum(((b >> j) & 1) << k for k, b in enumerate(basis)) for j in range(size)]
    assert sorted(columns) == list(range(size))
    inputs = [None] * size
    for j, i in enumerate(columns):
        inputs[i] = ordered[j] * (-1 if (starter >> j) & 1 else 1)
    result = [(coords[z], bool(s)) for z, s in zip(v, sign, strict=True)]
    # Check each row in original input labels, independent of the recovered basis.
    for row, (j, flip) in zip(rows, result, strict=True):
        expect = [(-t if ((j & i).bit_count() + flip) % 2 else t) for i, t in enumerate(inputs)]
        assert sorted(expect) == sorted(row)
    return inputs, result


class CosineGates(RealGates):
    def gather(self, forms, values, blocks):
        groups = defaultdict(list)
        for j, row in enumerate(forms):
            groups[tuple(sorted(map(abs, row)))].append(j)
        out = [None] * len(forms)
        for group in groups.values():
            source, target = identify([forms[i] for i in group])
            x = [values[v - 1] if v > 0 else -values[-v - 1] for v in source]
            y = self.walsh_real(x, blocks)
            for j, (k, flip) in zip(group, target, strict=True):
                out[j] = -y[k] if flip else y[k]
        return out

    def finish(self, n, level, e, b0, b1, u, v):
        c = self.constants
        if n == 1:
            if level != 1 or b0 != e:
                u = self.scale(u, c.power(b0 - e) / c.scale(4 * level, 1))
            return [u]
        r = c.angle(8, 1)[0]
        if level == 1:
            u = self.scale(u, c.power(b0 - e) / r)
            if b1 != e:
                v = self.scale(v, c.power(b1 - e))
        elif level == 2:
            f = c.scale(16, 1)
            u = self.scale(u, c.power(b0 - e) / f)
            v = self.scale(v, c.power(b1 - e) * r / f)
        else:
            v = self.scale(v, c.power(b1 - b0) * r)
        a, b = self.add(u, v), self.add(u, -v)
        if level == 4:
            a = self.scale(a, c.power(b0 - e) / c.scale(32, 1))
            b = self.scale(b, c.power(b0 - e) / c.scale(32, 3))
        return [a, b]

    def combine(self, n, p, level, e, local, odd, u, w, b, d):
        c = self.constants
        co, si = c.angle(4 * n, p)
        if level == 2:
            a = c.scale(n, p) * c.power(odd - local) / c.scale(8 * n, p)
            z = c.scale(n, p) * c.power(odd - local) / c.scale(8 * n, n - p)
            x = self.add(self.scale(b, co * a), self.scale(d, si * a))
            y = self.add(self.scale(b, si * z), -self.scale(d, co * z))
        else:
            x = self.add(b, self.scale(d, si / co))
            y = self.add(self.scale(b, si / co), -d)
        outputs = [self.add(u, x), self.add(w, y), self.add(w, -y), self.add(u, -x)]
        if level == 4:
            a = c.scale(4 * n, p) * c.power(local - e)
            for j, k in enumerate((p, n - p, n + p, 2 * n - p)):
                outputs[j] = self.scale(outputs[j], a / c.scale(16 * n, k))
        return outputs

    def group(self, x, values, level, e, dp):
        n, g = len(x[0]), len(x)
        start = self.total
        cost, q, z = dp(n, g, level, e)
        if n <= 2:
            a = self.gather([row[0] for row in x], values, q)
            b = self.gather([row[1] for row in x], values, z) if n == 2 else [None] * g
            out = [self.finish(n, level, e, q, z, u, v) for u, v in zip(a, b, strict=True)]
        else:
            sub = [row[::2] for row in x]
            even = self.group(sub, values, 2 if level == 4 else 2 * level, q, dp)
            pieces = [t for row in x for t in split(row, 4)]
            odds = self.group(pieces, values, 1, z, dp)
            out = []
            for j, row in enumerate(even):
                y = [None] * n
                for k in range(n // 4):
                    m = n // 2 - k - 1
                    d = odds[2 * j + 1][k] * (-1 if k % 2 else 1)
                    y[k], y[m], y[n - 1 - m], y[n - 1 - k] = self.combine(
                        n, 2 * k + 1, level, e, q, z, row[k], row[m], odds[2 * j][k], d
                    )
                out.append(y)
        assert self.total - start == cost, (n, g, level, e, cost, self.total - start)
        return out

    def final(self, n, p, e, b, d):
        c = self.constants
        co, si = c.angle(8 * n, p)
        a = c.power(e) * c.scale(2 * n, p)
        return (
            self.add(self.scale(b, co * a), self.scale(d, si * a)),
            self.add(self.scale(b, si * a), -self.scale(d, co * a)),
        )

    def iv(self, values, method):
        n = len(values)
        if n < 2 or n & (n - 1):
            raise ValueError("expected a power-of-two length >=2")
        start = self.total
        cost, e, dp = plan(n, method)
        w, v = split([(j + 1,) for j in range(n)], 2)
        a, b = self.group([w, v], values, 1, e, dp)
        out = [None] * n
        for k, (u, t) in enumerate(zip(a, b, strict=True)):
            out[k], out[n - 1 - k] = self.final(n, 2 * k + 1, e, u, -t if k % 2 else t)
        self.constants.scale.cache_clear()
        assert self.total - start == cost
        return tuple(out)


def dct4(values, method="move"):
    c = CosineGates(Coefficients())
    out = c.iv(values, method)
    return out, c.adds, c.mults


def fold(c, values):
    n = len(values) // 2
    return [
        c.add(
            -values[3 * n // 2 + j] if j < n // 2 else values[j - n // 2],
            -values[3 * n // 2 - 1 - j],
        )
        for j in range(n)
    ]


def mdct(values, method="move"):
    if len(values) % 2:
        raise ValueError("expected 2N inputs")
    c = CosineGates(Coefficients())
    out = c.iv(fold(c, values), method)
    return out, c.adds, c.mults
