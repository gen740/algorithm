"""Check the unnormalized type-I cosine recursion and transposed gate counts."""

import argparse
import csv
import math
from pathlib import Path
from random import Random

from check_real import verify_tree
from transpose import dct1, iii_plan, price, published


def run(n, seen):
    assert price(n, "classical") == published(n)
    size = n // 2
    while size >= 2:
        _, e, dp = iii_plan(size, "move")
        verify_tree(size, 1, e, dp, seen)
        size //= 2
    rng = Random(n + 125)
    x = [rng.random() for _ in range(n + 1)]
    y, a, b = dct1(x)
    bins = range(n + 1) if n <= 256 else (0, 1, n // 2, n, *rng.sample(range(n), 20))
    error = max(
        abs(
            y[k]
            - sum(
                v * math.cos(math.pi * ((i * k) % (2 * n)) / n) * (1 if i in (0, n) else 2)
                for i, v in enumerate(x)
            )
        )
        for k in bins
    )
    assert error <= 1e-12 * n
    return n, published(n), price(n, "static"), a + b, a, b, len(seen), float(f"{error:.2g}")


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
        with Path(__file__).with_name("transpose.tsv").open("w") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(
                [
                    "n",
                    "conventional",
                    "normalized",
                    "dct1",
                    "adds",
                    "scalars",
                    "distinct_states",
                    "sample",
                ]
            )
            w.writerows(rows)
