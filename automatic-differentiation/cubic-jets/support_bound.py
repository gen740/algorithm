"""Small integer obstruction for full through-cubic Taylor products."""

from itertools import combinations_with_replacement
from math import comb


def growing(r):
    """Maximum number of cubic coefficients supported on r quadratic directions."""
    h = 1
    while comb(h + 1, 2) <= r:
        h += 1
    b = r - comb(h, 2)
    return comb(h + 1, 3) + comb(b + 1, 2)


def partitions(total, minimum=1):
    if total == 0:
        yield ()
    for v in range(minimum, total + 1):
        for xs in partitions(total - v, v):
            yield (v, *xs)


def feasible(n, k, e, *, stats=None):
    W = comb(n + 1, 2)
    C = comb(n + 2, 3)
    target = C + e
    for blocks in partitions(k):
        if stats is not None:
            stats["partitions"] += 1
        for p, q in combinations_with_replacement(range(e + 1), 2):
            if stats is not None:
                stats["roots"] += 1
            states = {(0, 0): 0, (W, 0): p, (0, W): q, (W, W): p + q}
            yield from search(W, C, e, blocks, p, q, (), target - p - q, states, stats)


def search(W, C, e, blocks, p, q, prefix, need, states, stats):
    if stats is not None:
        stats["prefixes"] += 1
    if need <= 0:
        yield p, q, prefix
        return
    if not blocks:
        return
    # Every unassigned block has two support dimensions r,l>=1 with r+l<=size+1.
    # For pruning, augment to equality whenever possible. Larger supports relax.
    if need > sum(growing(min(W, (b + 1) // 2)) + e for b in blocks):
        return
    k = blocks[0]
    for r in range(max(1, k + 1 - W), min(k, W) + 1):
        l = k + 1 - r
        if prefix and k == prefix[-1][0] and r < prefix[-1][1]:
            continue
        quota = min(
            need, min(growing(min(W, r + x, l + y)) + e - v for (x, y), v in states.items())
        )
        if prefix and (k, r) == prefix[-1][:2]:
            quota = min(quota, prefix[-1][2])
        for m in reversed(range(quota + 1)):
            after = dict(states)
            for (x, y), v in states.items():
                key = min(W, x + r), min(W, y + l)
                after[key] = max(after.get(key, 0), v + m)
            yield from search(
                W, C, e, blocks[1:], p, q, prefix + ((k, r, m),), need - m, after, stats
            )


if __name__ == "__main__":
    from collections import Counter

    for n in (2, 3):
        C = comb(n + 2, 3)
        tries = Counter()
        for k in reversed(range(C)):
            for e in range(C - k):
                a = next(feasible(n, k, e, stats=tries), None)
                if a is not None:
                    print("candidate", n, k, e, a, flush=True)
        print(n, tries, flush=True)
