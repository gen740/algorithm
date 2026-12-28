"""Compute disjoint schedules from fixed-port masks without materializing targets."""
from itertools import combinations
from reblock import free, pp


def eligible(n):
    # Largest savings first, then lexicographically earliest fixed rows.
    for k in range(n-3):
        shapes = [p for p in pp(k) if sum(map(len,p)) == k]
        for mask in combinations(range(n), k):
            for p in shapes:
                yield tuple(tuple(mask[j] for j in a) for a in p)


def accept(index, p):
    """Two stars share a child iff they exchange two disjoint blocks."""
    additions = []
    for i, b in enumerate(p):
        core = p[:i]+p[i+1:]
        mask = sum(1 << j for j in b)
        if any(not (v & mask) for v in index.get(core, ())):
            return False
        additions.append((core, mask))
    for core, mask in additions:
        index.setdefault(core, []).append(mask)
    return True


def choose(n):
    index = {}
    return [p for p in eligible(n) if accept(index, p)]


def count(n, options, b):
    enabled = set(options)
    answer = b
    for p in options:
        m = len(free(n, p))
        removed = any(p[:j]+p[j+1:] in enabled for j in range(len(p)))
        answer -= 2**(m-1)-m-1-removed
    return answer
