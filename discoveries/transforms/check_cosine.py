"""Check exact local gates, counts and numerical samples for DCT-IV and MDCT."""

import argparse
import csv
import math
from pathlib import Path
from random import Random

from check_fft import atom
from check_real import Symmetric
from cosine import CosineGates, dct4, fold, mdct, split
from scale_cosine import grouped_price, plan, published


def leaf(n, g, level, e, b0, b1):
    s = Symmetric()
    c = CosineGates(s)
    u, v = atom(-1), atom(-2)
    actual = c.finish(n, level, e, b0, b1, u * s.power(-b0), v * s.power(-b1))
    r = s.angle(8, 1)[0]
    for k, x in enumerate(actual):
        expect = u if n == 1 else u + (v if not k else -v) * r
        assert x == expect * s.divisor(4 * n, 2 * k + 1, level, e)
    for size, b in [(g // 2, b0)] + ([(g, b1)] if n == 2 else []):
        y = c.walsh_real([atom(-j - 1) for j in range(size)], b)
        for j, val in enumerate(y):
            t = s.zero
            for i in range(size):
                v = atom(-i - 1)
                t = t + (-v if (j & i).bit_count() % 2 else v)
            assert val == t * s.power(-b)
    s.scale.cache_clear()


def merge(n, level, e, local, odd):
    s = Symmetric()
    c = CosineGates(s)
    U, W, B, D = (atom(-j) for j in range(1, 5))
    child = 2 if level == 4 else 2 * level
    for p in range(1, n // 2, 2):
        u = U * s.divisor(2 * n, p, child, local)
        w = W * s.divisor(2 * n, n - p, child, local)
        a = s.divisor(n, p, 1, odd)
        all_y = c.combine(n, p, level, e, local, odd, u, w, B * a, D * a)
        co, si = s.angle(4 * n, p)
        z = B * co + D * si
        h = B * si + -(D * co)
        for m, y, target in zip(
            (p, n - p, n + p, 2 * n - p), all_y, (U + z, W + h, W + -h, U + -z), strict=True
        ):
            assert y == target * s.divisor(4 * n, m, level, e)
    assert c.total == n * {1: 4, 2: 5, 4: 6}[level] // 2
    s.scale.cache_clear()


def outer(n, e):
    s = Symmetric()
    c = CosineGates(s)
    b, d = atom(-1), atom(-2)
    for p in range(1, n, 2):
        q = s.divisor(2 * n, p, 1, e)
        x, y = c.final(n, p, e, b * q, d * q)
        co, si = s.angle(8 * n, p)
        assert x == b * co + d * si
        assert y == b * si + -(d * co)
    assert c.total == 3 * n
    # Fold input indices with the exact signs of the half-period.
    expected = [s.zero] * n
    data = [atom(-j - 1) for j in range(2 * n)]
    for j, z in enumerate(data):
        i = j + n // 2
        r = min(i % (2 * n), 2 * n - 1 - i % (2 * n))
        expected[r] = expected[r] + (z if i < n else -z)
    assert fold(c, data) == expected
    s.scale.cache_clear()


def split_check(n, stride):
    a, b = split([(i + 1,) for i in range(n)], stride)
    # Both cases reduce to the cosine at index 2t+1, t=0,...,2h-1.
    # For t=2j and 2j-1, sum with cos(4jθ) and difference with sin(4jθ).
    h = n // stride
    indices = range(n) if stride == 2 else range(1, n, 2)
    A = [[] for _ in range(h)]
    B = [[] for _ in range(h)]
    for t, x in enumerate(indices):
        j = (t + 1) // 2
        if j < h:
            A[j].append(x + 1)
        if j:
            B[h - j].append(x + 1 if t % 2 else -(x + 1))
    assert all(sorted(r) == sorted(s) for r, s in zip(a + b, A + B, strict=True))


def symbolic(n, seen):
    cost, e, dp = plan(n)
    assert plan(n, "classical")[0] == published(n)
    assert cost == grouped_price(n)
    outer(n, e)
    split_check(n, 2)

    def visit(n, g, level, e):
        _, a, b = dp(n, g, level, e)
        key = (n, g if n <= 2 else 0, level, e, a, b)
        if key not in seen:
            if n <= 2:
                leaf(n, g, level, e, a, b)
            else:
                split_check(n, 4)
                merge(n, level, e, a, b)
            seen.add(key)
        if n > 2:
            visit(n // 2, g, 2 if level == 4 else 2 * level, a)
            visit(n // 4, g * 2, 1, b)

    visit(n // 2, 2, 1, e)
    return cost, e


def run(n, seen):
    cost, e = symbolic(n, seen)
    rng = Random(129 + n)
    x = [rng.random() for _ in range(2 * n)]
    y, a, b = dct4(x[:n])
    z, u, v = mdct(x)
    assert a + b == cost == u + v - n and b == v
    bins = range(n) if n <= 256 else (0, 1, n // 2, *rng.sample(range(n), 21))

    def direct(k, shift):
        q = math.pi / (4 * n)
        return sum(
            t * math.cos(q * (((2 * j + 1 + shift) * (2 * k + 1)) % (8 * n)))
            for j, t in enumerate(x[: n + shift])
        )

    ef = max(abs(y[k] - direct(k, 0)) for k in bins)
    ed = max(abs(z[k] - direct(k, n)) for k in bins)
    assert ef <= 1e-12 * n and ed <= 1e-12 * n
    return (
        n,
        published(n),
        plan(n, "static")[0],
        cost,
        a,
        b,
        cost + n,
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
        with Path(__file__).with_name("cosine.tsv").open("w") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(
                [
                    "n",
                    "conventional",
                    "normalized",
                    "dct4",
                    "adds",
                    "scalars",
                    "mdct",
                    "exponent",
                    "distinct_states",
                    "dct_sample",
                    "mdct_sample",
                ]
            )
            w.writerows(rows)
