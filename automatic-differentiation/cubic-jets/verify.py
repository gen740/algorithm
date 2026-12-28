"""Portable integer checker. No dependency on algobnn, project data or NumPy."""

import json
import lzma
from collections import defaultdict
from itertools import combinations_with_replacement
from math import comb
from pathlib import Path


def basis(n, d):
    return [
        tuple(w.count(i) for i in range(n))
        for j in range(d + 1)
        for w in combinations_with_replacement(range(n), j)
    ]


def verify(n, d, p, q, scale, terms):
    left, right, out = [basis(n, s) for s in (p, q, d)]
    if type(scale) is not int or scale <= 0:
        raise ValueError("positive integer denominator required")
    if len(terms) != len(out) + (p + q - d) * comb(n + d - 1, d):
        raise ValueError("wrong number of products")
    index = {v: i for i, v in enumerate(out)}
    residual = defaultdict(int)
    for a, b, c in terms:
        if tuple(map(len, (a, b, c))) != tuple(map(len, (left, right, out))):
            raise ValueError("wrong lengths")
        if any(type(e) is not int for v in (a, b, c) for e in v):
            raise ValueError("noninteger coefficient")
        cols = [(k, t) for k, t in enumerate(c) if t]
        for i, x in enumerate(a):
            if not x:
                continue
            for j, y in enumerate(b):
                if not y:
                    continue
                for k, t in cols:
                    residual[i, j, k] += x * y * t
    for i, u in enumerate(left):
        for j, v in enumerate(right):
            w = tuple(x + y for x, y in zip(u, v, strict=True))
            if w in index:
                residual[i, j, index[w]] -= scale
    if any(residual.values()):
        raise ValueError("coefficient mismatch")
    return len(left) * len(right) * len(out)


def main():
    with lzma.open(Path(__file__).with_name("data") / "jets.json.xz", "rt") as f:
        records = json.load(f)
    expected = [(2, 3, 3, 3, 22), (3, 3, 3, 3, 50)]
    if [(r["n"], r["d"], r["p"], r["q"], len(r["terms"])) for r in records] != expected:
        raise ValueError("unexpected cubic plans")
    for record in records:
        cells = verify(**record)
        print(tuple(record[k] for k in ("n", "d", "p", "q")), len(record["terms"]), cells, "OK")
    sample = records[0]
    sample["terms"][0][2][0] += 1
    try:
        verify(**sample)
    except ValueError:
        print("damaged certificate rejected")
    else:
        raise ValueError("damaged certificate passed")


if __name__ == "__main__":
    main()
