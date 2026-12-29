"""Independent integer feasibility check for a hypothetical rank <= 35.

A mixed component is (rank of 22 span, left support, right support,
number chosen in a basis of the 12+21 image of 22-relations). Do not
round any support to an upper bound or identify the two sides.
"""

from collections import Counter
from itertools import product
from math import comb


def layouts(k, start=(1, 1, 1)):
    if not k:
        yield ()
        return
    for rank in range(start[0], k + 1):
        for a, b in product(range(1, min(rank, 6) + 1), repeat=2):
            h = (rank, a, b)
            if a + b <= rank + 1 and rank <= a * b and h >= start:
                for tail in layouts(k - rank, h):
                    yield (h, *tail)


def envelope(t):
    return max(d for d in range(5) if t >= 6 - comb(4 - d, 2))


def schedule(layout, e):
    # Include the two wings as distinguishable blocks, in fixed order.
    groups = [(6, 0), (0, 6)] + [h[1:] for h in layout]
    masks = [[(0, 0, 0)]]

    def extend(prefix, remaining):
        if len(prefix) == len(groups):
            if not remaining:
                yield prefix
            return
        a, b = groups[len(prefix)]
        cuts = masks[-1]
        budget = min(remaining, min(e + envelope(min(a + r, b + l)) - t for r, l, t in cuts))
        for count in range(budget + 1):
            masks.append(cuts + [(r + a, l + b, t + count) for r, l, t in cuts])
            yield from extend(prefix + (count,), remaining - count)
            masks.pop()

    yield from extend((), 4 + e)


def check():
    sizes = Counter()
    tables = Counter()
    for k in range(6, 11):
        for p in layouts(k):
            if min(sum(h[j] for h in p) for j in (1, 2)) < 6:
                continue
            for e in range(11 - k):
                sizes[k, e] += 1
                for counts in schedule(p, e):
                    key = (k, e, p, counts)
                    tables[key] += 1
    expected = {
        (6, 4, ((1, 1, 1),) * 6, (4, 4) + (0,) * 6),
        (6, 4, ((1, 1, 1),) * 6, (1, 1) + (1,) * 6),
        (7, 3, ((1, 1, 1),) * 7, (0, 0) + (1,) * 7),
    }
    print("admissible supports", sorted(sizes.items()))
    for record in tables:
        print(record)
    if set(tables) != expected:
        raise ArithmeticError("check surviving cases")
    return tables


if __name__ == "__main__":
    check()
