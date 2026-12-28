"""Verify the real FFT by exact restriction of the complex split, then DCT-II."""

import argparse
import cmath
import csv
import math
from pathlib import Path
from random import Random

from check_fft import Gates, Symbols, atom, check_leaf, check_merge, pair
from real_circuit import RealGates, conjugate, dct2, dct_plan, real_dft, rotate
from scale_dft import count, merge, ordinary


class Symmetric(Symbols):
    def angle(self, n, k):
        # Complementary angles in a quadrant have exchanged sine and cosine.
        if 8 * k > n:
            s, c = super().angle(n, n // 4 - k)
            return c, s
        return super().angle(n, k)


def make_inputs(s, n, level, e, tag):
    data = []
    for k in range(n // 2 + 1):
        a, b = pair(10 * k + tag, s.divisor(n, k, level, e))
        data.append((a, s.zero if k == 0 or 2 * k == n else b))
    return data


def get(data, n, k):
    return data[k] if k <= n // 2 else conjugate(data[n - k])


def compare(n, level, e, local, odd):
    check_merge(n, level, e, local, odd)
    s = Symmetric()
    c = RealGates(s)
    ref = Gates(s)
    r = n // 4
    child = {0: 0, 1: 2, 2: 4, 4: 2}[level]
    a = make_inputs(s, 2 * r, child, local, 0)
    b = make_inputs(s, r, 1, odd, 1)
    d = make_inputs(s, r, 1, odd, 2)
    actual = c.half_spectrum(n, level, e, local, odd, a, b, d)
    for k in range(r):
        quartet = ref.merge(
            n, k, level, e, local, odd, a[k], get(a, 2 * r, k + r), get(b, r, k), get(d, r, k)
        )
        for j, y in enumerate(quartet):
            assert y == get(actual, n, k + j * r), (n, k, j, level, e, local, odd)
    assert ref.total == merge(n, level) + 2 * (e != local) + (2 if level == 2 else 4) * (
        local != odd
    )
    assert c.total == ref.total // 2 - (2 if n == 4 else 4)
    s.scale.cache_clear()


def base(n, g, level, e, blocks, cost):
    check_leaf(n, g, level, e, blocks, cost)
    s = Symmetric()
    c = RealGates(s)
    ref = Gates(s)
    x = [[atom(-j * n - k - 1) for k in range(n)] for j in range(g)]
    z = [[(v, s.zero) for v in row] for row in x]
    a = c.leaf_real(x, n, g, level, e, blocks)
    b = ref.leaf(z, n, g, level, e, blocks)
    assert a == b and c.total * 2 == ref.total == cost
    s.scale.cache_clear()


def verify_tree(n, level, e, dp, seen):
    def visit(m, g, level, e):
        t = dp(m, g, level, e)
        if m <= 2:
            key = (m, g, level, e, t[1])
            if key not in seen:
                base(*key, t[0])
                seen.add(key)
            return
        _, local, odd = t
        key = (m, level, e, local, odd)
        if key not in seen:
            compare(*key)
            seen.add(key)
        visit(m // 2, g, {0: 0, 1: 2, 2: 4, 4: 2}[level], local)
        visit(m // 4, g * 2, 1, odd)

    visit(n, 1, level, e)


def check_dct(n, e):
    s = Symmetric()
    c = RealGates(s)
    assert s.divisor(n, n // 2, 1, e) == s.divisor(n, 0, 1, e) == s.power(-e)
    for k in range(1, n // 2):
        # u and v include the final unitary normalization.
        u, v = atom(-10), atom(-11)
        factor = s.power(e) * s.scale(n, k)
        a, b = pair(0, s.divisor(n, k, 1, e))
        x, y = rotate(c, a, b, u * factor, v * factor)
        assert x == atom(-1) * u + -(atom(-2) * v)
        assert y == atom(-1) * v + atom(-2) * u
    assert c.total == 6 * (n // 2 - 1)
    s.scale.cache_clear()


def run(n, seen, method="move"):
    total, dp = count(n, method)
    verify_tree(n, 0, 0, dp, seen)
    dct, price, e = dct_plan(n, method)
    verify_tree(n, 1, e, dct, seen)
    check_dct(n, e)
    rng = Random(35 + n)
    x = [rng.random() for _ in range(n)]
    y, a, b = real_dft(x, method)
    z, u, v = dct2(x, method)
    assert total // 2 - n + 2 == a + b and price == u + v
    bins = range(n // 2 + 1) if n <= 256 else (0, 1, n // 2, *rng.sample(range(n // 2), 21))
    ef = max(
        abs(y[k] - sum(t * cmath.exp(-1j * math.tau * ((k * j) % n) / n) for j, t in enumerate(x)))
        for k in bins
    )
    bins = range(n) if n <= 256 else (0, 1, n // 2, *rng.sample(range(n), 21))
    ed = max(
        abs(
            z[k]
            - math.sqrt((2 if k else 1) / n)
            * sum(
                t * math.cos(math.pi * (((2 * j + 1) * k) % (4 * n)) / (2 * n))
                for j, t in enumerate(x)
            )
        )
        for k in bins
    )
    assert ef <= 1e-12 * n and ed <= 1e-12 * n
    return (
        n,
        ordinary(n) // 2 - n + 2,
        a + b,
        a,
        b,
        dct_plan(n, "classical")[1],
        price,
        u,
        v,
        e,
        len(seen),
        float(f"{ef:.2g}"),
        float(f"{ed:.2g}"),
    )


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
        with Path(__file__).with_name("real.tsv").open("w") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(
                [
                    "n",
                    "conventional_real",
                    "real",
                    "adds",
                    "scalars",
                    "conventional_dct2",
                    "dct2",
                    "dct_adds",
                    "dct_scalars",
                    "exponent",
                    "distinct_states",
                    "fft_sample",
                    "dct_sample",
                ]
            )
            w.writerows(rows)
