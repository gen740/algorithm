"""Check the finite mixed-block obstruction without a rank solver or NumPy."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product


def shadow(n):
    """For each r count the most cubics with every quadratic divisor in r monomials."""
    quadratic = list(combinations_with_replacement(range(n), 2))
    offsets = {w: i for i, w in enumerate(quadratic)}
    masks = []
    for w in combinations_with_replacement(range(n), 3):
        bits = {offsets[q] for q in combinations(w, 2)}
        masks.append(sum(1 << b for b in bits))
    envelope = [0] * (len(quadratic) + 1)
    for mask in range(1 << len(quadratic)):
        m = sum((q & mask) == q for q in masks)
        envelope[mask.bit_count()] = max(m, envelope[mask.bit_count()])
    return envelope


def valid(group, h, j, maximum):
    a, b, z = map(sum, zip(*group, strict=True))
    w = len(maximum) - 1
    return z <= min(maximum[min(w, a)] + h, maximum[min(w, b)] + j)


def obstruction(n, *, limit=None, all_cuts=True):
    maximum = shadow(n)
    W, C = len(maximum) - 1, maximum[-1]
    budget = C - 1 if limit is None else limit
    stats = Counter()

    def descend(prefix, left, start, excess):
        stats["prefixes"] += 1
        if excess > h + j:
            return h, j, prefix
        for index in range(start, len(options)):
            a, b, z = options[index]
            price = a + b - 1
            if price > left:
                continue
            stats["extensions"] += 1
            sizes = range(1, len(prefix) + 1) if all_cuts else (len(prefix),)
            if any(
                not valid((*prev, (a, b, z)), h, j, maximum)
                for size in sizes
                for prev in combinations(prefix, size)
            ):
                continue
            hit = descend((*prefix, (a, b, z)), left - price, index, excess + z - price)
            if hit:
                return hit
        return None

    for h, j in product(range(budget + 1), repeat=2):
        stats["pairs"] += 1
        available = budget - max(h, j)
        options = [
            (a, b, z)
            for a, b in product(range(1, W + 1), repeat=2)
            if a + b - 1 <= available
            for z in range(a + b, min(h + maximum[a], j + maximum[b]) + 1)
        ]
        stats["types"] += len(options)
        hit = descend((), available, 0, 0)
        if hit:
            return hit, stats
    return None, stats


if __name__ == "__main__":
    for n in (1, 2, 3, 4):
        print(n, shadow(n), obstruction(n), flush=True)
