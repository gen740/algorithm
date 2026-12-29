"""Check a second split in either part of a graph-state expansion."""
from check import expand, graph, require, target, transform
import csv
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent

WIDTH = 11


def read(path):
    with (HERE / path).open() as src:
        yield from csv.DictReader(src, delimiter="\t")


def plus(v, mask, n):
    x, z = mask & ((1 << WIDTH)-1), mask >> WIDTH
    require(0 < mask and max(x, z) < 1 << n, mask)
    a, b = v
    ra, rb = a.copy(), b.copy()
    for j, (u, w) in enumerate(zip(a, b)):
        # (I + i^(number of Y) X^x Z^z) on a source ket.
        t = ((x & z).bit_count() + 2 * (z & j).bit_count()) % 4
        if t % 2:
            u, w = -w, u
        if t >> 1:
            u, w = -u, -w
        ra[j ^ x] += u
        rb[j ^ x] += w
    return ra, rb


def split(v, p, q, n):
    a = plus(plus(v, p, n), q, n)
    b = tuple([2*u-w for u, w in zip(src, delta)] for src, delta in zip(v, a))
    return a, b


def convert(pair, axes, n):
    require(len(axes) == n and set(axes) <= set("XYZ"), axes)
    a, b = pair
    transform(a, b, axes, False)
    return [((u << axes.count("Z"), v << axes.count("Z")), axes, x)
            for x, (u, v) in enumerate(zip(a, b)) if u or v]


def readout(pair, r, k, n):
    p, q, a, b = [r[k + j] for j in ("p", "q", "1", "2")]
    if b == "-":
        require(int(p) == int(q) == 0, r)
        terms = convert(tuple([2*w for w in u] for u in pair), a, n)
    else:
        left, right = split(pair, int(p), int(q), n)
        terms = convert(left, a, n) + convert(right, b, n)
    require(len(terms) == int(r[k.upper()]), r)
    return terms


def expression(r):
    n = int(r["n"])
    t = target(graph(n, int(r["key"])))
    left, right = split((t, [0]*len(t)), int(r["p"]), int(r["q"]), n)
    terms = readout(left, r, "a", n) + readout(right, r, "b", n)
    require(len(terms) == int(r["cost"]), r)
    den = 4 << n
    a, b = expand(n, terms)
    require(not any(b) and a == [den * x for x in t], r)
    return den, terms



def verify(baseline):
    """Use only the already checked rows from the first decomposition."""
    best = {}
    total = 0
    for r in read("restricted.tsv"):
        i = int(r["id"])
        base = baseline[i]
        if (int(r["n"]), int(r["key"]), int(r["start"])) != (base["n"], base["key"], base["cost"]):
            raise ValueError(("wrong baseline", i))
        cost, step = int(r["cost"]), int(r["step"])
        old, when = best.get(i, (base["cost"], 0))
        if not (base["lo"] <= cost < old and when < step):
            raise ValueError(("invalid progress", i))
        expression(r)
        total += 1 << base["n"]
        best[i] = cost, step
    changes = Counter((baseline[i]["cost"], cost) for i, (cost, _) in best.items())
    if changes != {(48,44): 12, (48,40): 10, (64,48): 1}:
        raise ValueError(changes)
    print("Nested splits:", len(best), "graphs,", total, "coefficients,", dict(changes))
