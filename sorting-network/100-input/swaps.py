"""Independent verification of swap counts, relabeling lower bounds, and depth."""

import json, sys, subprocess
from circuits import ROOT, read
from fractions import Fraction as F
from math import comb


def marked(n, groups, edges):
    assert sorted(i for g in groups for i in g) == list(range(n))
    data = [(n, len(groups), len(edges)), *((len(g), *g) for g in groups), *edges]
    text = "\n".join(" ".join(map(str, d)) for d in data)
    raw = subprocess.check_output([sys.argv[1]], text=True, input=text)
    coverage, *hist = [list(map(int, line.split())) for line in raw.splitlines()]
    assert coverage == [n * comb(n - 1, k) for k in range(n)]
    assert len(hist) == len(edges)
    return [sum(F(a, b) for a, b in zip(row, coverage, strict=True)) for row in hist]


def check(depth, alt):
    candidate = json.loads(alt.read_text())
    orig = read(depth)
    net = candidate["nw"]
    w = (len(net) - 505) // 4
    assert candidate.keys() == {"N", "L", "D", "nw"}
    assert (
        100 == candidate["N"]
        and len(net) == len(orig) == candidate["L"]
    )
    pins = list(map(int, alt.with_suffix(".perm").read_text().split()))
    assert sorted(pins) == list(range(100))
    times = [0] * 100
    dirs = []
    for (i, j), (a, b) in zip(orig, net, strict=True):
        assert 0 <= a < b < 100 and [a, b] == sorted([pins[i], pins[j]])
        dirs.append(pins[i] > pins[j])
        pins[i], pins[j] = a, b
        times[a] = times[b] = max(times[a], times[b]) + 1
    assert pins == list(range(100)) and max(times) == depth == candidate["D"]
    # Collect probabilities directly on the new graph.
    cols = []
    measured = []
    cache = {}
    for start in range(0, 4 * w, w):
        segment = net[start : start + w]
        col = sorted({i for e in segment for i in e})
        cols.append(col)
        assert len(col) == 25
        local = tuple((col.index(a), col.index(b)) for a, b in segment)
        pairs = local[:12]
        free = sorted(set(range(25)) - {i for p in pairs for i in p})
        if local not in cache:
            cache[local] = [F(1, 2)] * 12 + marked(25, [*pairs, free], local[12:])
        measured.extend(cache[local])
    measured.extend(marked(100, cols, net[4 * w :]))
    p = [1 - v if d else v for d, v in zip(dirs, measured, strict=True)]

    # In each independent column the ending labels must be increasing.
    # Trace the two labels of a reversed pair back to these endpoints.
    # At least one direction on these two paths must deviate from its
    # cheapest orientation. The four columns have disjoint gate sets.
    lower = sum(min(x, 1 - x) for x in p)
    charges = []
    for start in range(0, 4 * w, w):
        pv = list(range(100))
        paths = [set() for _ in pv]
        for k in reversed(range(start, start + w)):
            a, b = orig[k]
            if pv[a] > pv[b]:
                support = paths[a] | paths[b]
                delta, gate = min((abs(2 * p[t] - 1), t) for t in support)
                assert delta > 0
                lower += delta
                charges.append((k, gate, float(delta)))
                break
            if p[k] > F(1, 2):
                pv[a], pv[b] = pv[b], pv[a]
                paths[a], paths[b] = paths[b], paths[a]
            paths[a].add(k)
            paths[b].add(k)
    assert len(charges) == 4
    total = sum(measured)
    assert total == lower
    print(alt.name, "verified", len(net), max(times), "conflicts", charges)
    print(
        "initial",
        float(sum(p)),
        "minimum",
        total,
        float(total),
        "decrease %",
        float(100 * (1 - total / sum(p))),
    )
    print("span", sum(b - a for a, b in orig), sum(b - a for a, b in net))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        sys.exit("run with assertions enabled and the path of the ternary executable")
    for depth in (28, 26):
        check(depth, ROOT / f"perm{len(read(depth))}.json")
