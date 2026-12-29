"""Finite dimension check for grouped W^4, Python standard library only.

Run python3 -B -S w4.py from this directory. The linear algebra reducing a
hypothetical 35-term algorithm to this check is in W4.md.
"""

from collections import Counter
from itertools import combinations, product


def envelope():
    vertices = range(4)
    edges = list(combinations(vertices, 2))
    triangles = [set(combinations(t, 2)) for t in combinations(vertices, 3)]
    return tuple(
        max(
            sum(t.issubset(chosen) for t in triangles)
            for chosen in map(set, combinations(edges, r))
        )
        for r in range(7)
    )


M = envelope()


def partitions(k):
    """All ordered lists of positive ranks of the mixed components."""
    if k == 0:
        yield ()
    for size in range(1, k + 1):
        for rest in partitions(k - size):
            yield (size, *rest)


def supports(size):
    """left and right support dimensions of a rank-size component."""
    return [
        (a, b)
        for a in range(1, min(6, size) + 1)
        for b in range(1, min(6, size) + 1)
        if a + b <= size + 1
    ]


def lift(rows, used, e, target):
    # Subset sums (left support cap, right support cap, number of basis vectors).
    # Do not round the supports down except by the ambient dimension 6.
    if not rows:
        if target == 0:
            yield ()
        return
    a, b = rows[0]
    remaining = rows[1:]
    lo = max(0, target - sum(e + M[min(i, j)] for i, j in remaining))
    hi = min(target, min(e + M[min(6, a + x, b + y)] - z for x, y, z in used))
    for m in range(lo, hi + 1):
        extra = {(min(6, x + a), min(6, y + b), z + m) for x, y, z in used}
        for tail in lift(remaining, used | extra, e, target - m):
            yield (m, *tail)


def possibilities():
    stats = Counter()
    solutions = set()
    for k in range(6, 11):
        for partition in partitions(k):
            if k + len(partition) < 12:
                continue
            for shapes in product(*map(supports, partition)):
                if min(map(sum, zip(*shapes, strict=True))) < 6:
                    continue
                stats["supports"] += 1
                for e in range(11 - k):
                    if sum(e + M[min(a, b)] for a, b in shapes) + 2 * e < 4 + e:
                        continue
                    for p, q in product(range(e + 1), repeat=2):
                        stats["pure_choices"] += 1
                        used = {(0, 0, 0), (6, 0, p), (0, 6, q), (6, 6, p + q)}
                        for mult in lift(shapes, used, e, 4 + e - p - q):
                            entries = tuple(zip(partition, shapes, mult, strict=True))
                            solutions.add((k, e, p, q, entries))
    return solutions, stats


def wanted():
    return {
        (6, 4, 4, 4, ((1, (1, 1), 0),) * 6),
        (6, 4, 1, 1, ((1, (1, 1), 1),) * 6),
        (7, 3, 0, 0, ((1, (1, 1), 1),) * 7),
    }


def check_symmetry_and_exchange(found):
    for k, e, p, q, entries in found:
        assert (k, e, q, p, tuple((r, (b, a), m) for r, (a, b), m in entries)) in found
        for i in range(len(entries) - 1):
            order = list(entries)
            order[i], order[i + 1] = order[i + 1], order[i]
            assert (k, e, p, q, tuple(order)) in found
        for u, v, x, y, other in found:
            if (u, v) != (k, e) or other == entries and (x, y) == (p, q):
                continue
            if [t[:2] for t in other] != [t[:2] for t in entries]:
                continue
            dist = (
                abs(p - x)
                + abs(q - y)
                + sum(abs(a[2] - b[2]) for a, b in zip(entries, other, strict=True))
            )
            assert dist > 2


if __name__ == "__main__":
    found, counts = possibilities()
    check_symmetry_and_exchange(found)
    print("shadow", M, "steps", counts)
    for row in sorted(found):
        print(row)
    if M != (0, 0, 0, 1, 1, 2, 4) or found != wanted():
        raise SystemExit("review dimensions")
