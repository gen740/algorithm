"""Verify every distinct state in the finite DFT algorithms symbolically.

Use independent sine and cosine variables at generic angles. The local
proofs require only cos(0)=1, sin(0)=0 and equality of sine and cosine
at pi/4. No floating tolerance enters the coefficient checks.
"""

import argparse
import cmath
import csv
import math
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from random import Random

from circuit import Coefficients, Gates, forward
from scale_dft import count, merge, ordinary


class Polynomial(dict):
    """Sparse Laurent polynomial over Q. Division only by monomials."""

    def __neg__(self):
        return Polynomial({k: -v for k, v in self.items()})

    def __add__(self, b):
        out = Polynomial(self)
        for k, v in b.items():
            out[k] = out.get(k, 0) + v
            if not out[k]:
                del out[k]
        return out

    def __mul__(self, b):
        if not self or not b:
            return Polynomial()
        assert len(b) == 1
        ((y, v),) = b.items()
        return Polynomial({together(x, y): u * v for x, u in self.items()})

    def __truediv__(self, b):
        ((x, u),) = b.items()
        return self * Polynomial({tuple((k, -v) for k, v in x): Fraction(1, u)})


@lru_cache(maxsize=32768)
def together(x, y):
    if not y:
        return x
    if not x:
        return y
    z = dict(x)
    for k, v in y:
        z[k] = z.get(k, 0) + v
    return tuple(sorted((k, v) for k, v in z.items() if v))


def atom(i):
    return Polynomial({((i, 1),): 1})


class Symbols(Coefficients):
    one = Polynomial({(): 1})
    zero = Polynomial()

    @staticmethod
    def power(exponent):
        return Polynomial({(): Fraction(2) ** exponent})

    def angle(self, n, k):
        if k == 0:
            return self.one, self.zero
        c = atom(2 * (n + k))
        return c, c if 8 * k == n else atom(2 * (n + k) + 1)

    def divisor(self, n, k, level, e):
        return self.power(-e) / self.scale(n * level, k)


def pair(j, scale):
    return atom(-2 * j - 1) * scale, atom(-2 * j - 2) * scale


def check_leaf(n, g, level, e, blocks, cost):
    s = Symbols()
    c = Gates(s)
    x = [[pair(j * n + i, s.one) for i in range(n)] for j in range(g)]
    vals = c.leaf(x, n, g, level, e, blocks)
    assert cost == c.total
    for r in range(g):
        for k in range(n):
            for part in range(2):
                expected = Polynomial()
                for a in range(n * g):
                    coefficient = 1 - 2 * (((r * n + k) & a).bit_count() % 2)
                    expected[((-2 * a - part - 1, 1),)] = coefficient
                assert vals[r][k][part] == expected * s.divisor(n, k, level, e)
    s.scale.cache_clear()


def check_merge(n, level, e, local, odd):
    s = Symbols()
    c = Gates(s)
    r = n // 4
    child = {0: 0, 1: 2, 2: 4, 4: 2}[level]
    for k in range(r):
        u = pair(0, s.divisor(2 * r, k, child, local))
        w = pair(1, s.divisor(2 * r, k + r, child, local))
        b = pair(2, s.divisor(r, k, 1, odd))
        d = pair(3, s.divisor(r, k, 1, odd))
        actual = c.merge(n, k, level, e, local, odd, u, w, b, d)
        co, si = s.angle(n, k)
        # Rotate both odd residue classes by the corresponding output frequency.
        for j, (a, h) in enumerate(((co, si), (-si, co), (-co, -si), (si, -co))):
            out = s.divisor(n, k + j * r, level, e)
            re, im = pair(j % 2, s.one)
            target = (
                (re + atom(-5) * a + -(atom(-8) * h)) * out,
                (im + atom(-6) * a + atom(-7) * h) * out,
            )
            assert actual[j] == target, (n, k, level, e, local, odd, j)
    assert c.total == merge(n, level) + 2 * (e != local) + (2 if level == 2 else 4) * (local != odd)
    s.scale.cache_clear()


def symbolic(n, mode, seen):
    total, dp = count(n, mode)

    def check(node):
        m, g, level, e = node
        t = dp(*node)
        if m <= 2:
            address = (*node, t[1])
            if address not in seen:
                check_leaf(*node, t[1], t[0])
                seen.add(address)
            return
        _, local, odd = t
        address = (m, level, e, local, odd, "merge")
        if address not in seen:
            check_merge(m, level, e, local, odd)
            seen.add(address)
        check((m // 2, g, {0: 0, 1: 2, 2: 4, 4: 2}[level], local))
        check((m // 4, g * 2, 1, odd))

    check((n, 1, 0, 0))
    return total


def run(n, seen, method="move"):
    a, b, c = (symbolic(n, mode, seen) for mode in ("classical", "static", method))
    assert a == ordinary(n)
    rng = Random(971 + n)
    x = tuple(complex(rng.random(), rng.random()) for _ in range(n))
    y, adds, scales = forward(x, method)
    assert adds + scales == c
    bins = range(n) if n <= 256 else (0, 1, n // 2, *rng.sample(range(n), 21))
    error = max(
        abs(y[k] - sum(z * cmath.exp(-1j * math.tau * ((j * k) % n) / n) for j, z in enumerate(x)))
        for k in bins
    )
    assert error <= 1e-12 * n
    return n, a, b, c, adds, scales, len(seen), float(f"{error:.2g}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("n", nargs="?", type=int)
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    seen = set()
    rows = []
    for n in [args.n] if args.n else (2**m for m in range(3, 15)):
        rows.append(run(n, seen))
        print(*rows[-1], flush=True)
    if args.save and not args.n:
        with Path(__file__).with_name("fft.tsv").open("w") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(
                [
                    "n",
                    "conventional",
                    "normalized",
                    "movable",
                    "adds",
                    "scalars",
                    "distinct_states",
                    "sample_error",
                ]
            )
            w.writerows(rows)
