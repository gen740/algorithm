# SPDX-License-Identifier: Apache-2.0
"""Decode the two endpoint trees and mix their instructions at equal subproblems."""

from collections import Counter, defaultdict
from functools import lru_cache
from math import factorial
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = (0,) * 12
TOTAL = 13852146688


def require(test):
    if not test:
        raise ValueError("invalid sorting tree or spectrum")


def transpose(rows):
    return tuple(sum(1 << i for i, row in enumerate(rows) if row >> j & 1)
                 for j in range(len(rows)))


def size(bits):
    return bin(bits).count("1")


@lru_cache(None)
def child(rows, x, y):
    # Every predecessor of x now precedes y and every successor of y.
    high = tuple(v | rows[y] | (1 << y) if i == x or v >> x & 1 else v
                 for i, v in enumerate(rows))
    low = transpose(high)
    require(all(not h & l for h, l in zip(high, low)))
    if sum(size(h)**2 - size(l)**2 for h, l in zip(high, low)) > 0:
        high, low = low, high

    def key(i):
        return (size(low[i]), -size(high[i]),
                sum(size(v) for v in high if v >> i & 1),
                sum(size(low[j]) for j in range(len(rows)) if high[i] >> j & 1), i)

    keep = sorted((i for i in range(len(rows))
                   if size(high[i] | low[i]) != len(rows)-1), key=key)
    return tuple(sum(1 << j for j, b in enumerate(keep) if high[a] >> b & 1)
                 for a in keep)


def read(path, choices):
    stream = iter(bytes.fromhex(path.read_text(encoding="ascii")))

    @lru_cache(None)
    def visit(rows):
        if not rows:
            return (1,)
        pair = next(stream, None)
        require(pair is not None)
        x, y = divmod(pair, 16)
        require(x < len(rows) and y < len(rows) and x != y)
        require(not ((rows[x] >> y | rows[y] >> x) & 1))
        edges = child(rows, x, y), child(rows, y, x)
        choices[rows].add(edges)
        a, b = map(visit, edges)
        hist = [0] * (1 + max(len(a), len(b)))
        for part in (a, b):
            for d, count in enumerate(part, 1):
                hist[d] += count
        return tuple(hist)

    hist = visit(ROOT)
    require(next(stream, None) is None and sum(hist) == factorial(12))
    require(sum(d * count for d, count in enumerate(hist)) == TOTAL)
    return hist


# Seven additional legal comparisons from the equality cases. In each row
# bit j in entry i means that key i has already been shown smaller than j.
EXTRA = [
    ((424, 336, 448, 416, 0, 384, 256, 256, 0), 6, 4),
    ((508, 64, 432, 192, 256, 256, 0, 0, 0), 4, 5),
    ((252, 160, 208, 224, 128, 128, 0, 0), 4, 5),
    ((56, 52, 32, 0, 32, 0), 1, 0),
    ((124, 96, 80, 32, 64, 0, 0), 1, 2),
    ((252, 224, 208, 0, 192, 128, 128, 0), 3, 5),
    ((252, 32, 208, 160, 64, 0, 0, 0), 5, 6),
]


def switches(early, late, occurrences):
    # Stop on the *first* difference, so the resulting occurrences
    # correspond to mutually disjoint parts of the unfolded tree.
    @lru_cache(None)
    def first(rows, d):
        if not rows:
            return Counter()
        if early[rows] != late[rows]:
            return Counter({(rows, d): 1})
        a, b = next(iter(early[rows]))
        return first(a, d+1) + first(b, d+1)

    occurrences.update(first(ROOT, 0))
    graph = defaultdict(set)
    for source in (early, late):
        for rows, pairs in source.items():
            graph[rows].update(pairs)
    extra = set()
    for rows, i, j in EXTRA:
        require(0 <= i < len(rows) and 0 <= j < len(rows) and i != j)
        require(not ((rows[i] >> j | rows[j] >> i) & 1))
        edge = child(rows, i, j), child(rows, j, i)
        graph[rows].add(edge)
        extra.add((rows, edge))

    def distributions(table):
        @lru_cache(None)
        def run(rows, depth):
            if not rows:
                require(27 <= depth <= 31)
                return {tuple(int(j == depth) for j in range(27, 32))}
            outcomes = set()
            for edge in table[rows]:
                extra.discard((rows, edge))
                left, right = edge
                for a in run(left, depth+1):
                    for b in run(right, depth+1):
                        outcomes.add(tuple(i+j for i, j in zip(a, b)))
            require(outcomes)
            return outcomes
        return run

    base, mixed = distributions(early), distributions(graph)
    options = []
    for (rows, depth), n in occurrences.items():
        ref, = base(rows, depth)
        shifts = set()
        for hist in mixed(rows, depth):
            a = ref[0] - hist[0]
            b = (hist[4] - ref[4]) // 2
            delta = (-a, 4*a-b, -5*a+4*b, 2*a-5*b, 2*b)
            require(tuple(y-x for y, x in zip(hist, ref)) == delta)
            require(a >= 0 and b >= 0)
            shifts.add((a, b))
        options.append((n, shifts))
    require(not extra)
    return options


def main():
    early, late = defaultdict(set), defaultdict(set)
    h = read(HERE / "programs/12early.hex", early)
    j = read(HERE / "programs/12late.hex", late)
    require(len(h) == 31 and h[27:] == (269312, 75761664, 365570048, 37400576))
    require(len(j) == 32 and j[27:] == (237568, 75878400, 365452288, 37412864, 20480))
    occ = Counter()
    options = switches(early, late, occ)
    print("first differences", len(occ), sum(occ.values()))
    sets = [1, 1]  # bit i marks an attainable sum of i
    for n, shifts in sorted(options, key=lambda x: (x[0], sorted(x[1]))):
        print(n, sorted(shifts))
        A, B = (sorted({p[k] for p in shifts}) for k in (0, 1))
        require(len(A)*len(B) == len(shifts))  # each local set is Cartesian
        for k, choices in enumerate((A, B)):
            for _ in range(n):
                before = sets[k]
                after = 0
                for v in choices:
                    after |= before << v
                sets[k] = after
    require(sets[0] == ((1 << 31745)-1) ^ (1 << 31743))
    require(sets[1] == (1 << 10241)-1)
    print("achieved histograms", size(sets[0])*size(sets[1]))


if __name__ == "__main__":
    main()
