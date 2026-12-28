"""Exact non-FMA operation counts for delayed Walsh transforms with movable powers of two."""

from functools import cache


def ordinary(n):
    m = n.bit_length() - 1
    return (102 * n * m - 124 * n - 54 * m + (16 - 6 * m) * (-1) ** m) // 27 + 8


def merge(n, level):
    """Operations in one complex split-radix merge, before boundary scale changes."""
    r = n // 4
    plain = 8 + (16 if r > 1 else 0) + 20 * max(0, r - 2)
    if level == 0:
        return plain
    if level == 4:
        return merge(n, 1) + 2 * (n - 1)
    if level == 1:
        return 8 + (12 if r > 1 else 0) + 16 * max(0, r - 2)
    if level == 2:
        return 10 + (16 if r > 1 else 0) + 20 * max(0, r - 2)
    raise ValueError(level)


def count(n, mode="move"):
    """Each subproblem produces 2^(-e) times its usual modified split-radix output."""
    if n < 1 or n & (n - 1) or mode not in ("move", "mixed", "static", "classical"):
        raise ValueError((n, mode))
    bits = 2 if mode == "mixed" else 3
    limit = (n.bit_length() - 1) // bits if mode in ("move", "mixed") else 0

    @cache
    def dp(size, group, level, e):
        if size <= 2:
            length = size * group
            k = length.bit_length() - 1
            special = group if level == 4 and size == 2 else 0
            candidates = [0] if mode == "classical" else range(k // bits + 1)
            # For b halvings use as many triples as fit after reserving
            # two address bits per halving. Only triples save local work.
            return min(
                (length * (2 * k - min(b, k - 2 * b)) + 2 * (special if b == e else length), b)
                for b in candidates
            )
        h = {0: 0, 1: 2, 2: 4, 4: 2}[level]
        possible = range(limit + 1)
        trials = []
        for local in possible if level == 4 else [e]:
            a = dp(size // 2, group, h, local)[0]
            for odd in [local] if level in (1, 4) else possible:
                b = dp(size // 4, 2 * group, 1, odd)[0]
                extra = 2 * int(e != local) + (2 if level == 2 else 4) * int(odd != local)
                trials.append((a + b + group * (merge(size, level) + extra), local, odd))
        return min(trials)

    return dp(n, 1, 0, 0)[0], dp


if __name__ == "__main__":
    for m in range(3, 19):
        n = 2**m
        a, b, c = (count(n, name)[0] for name in ("classical", "static", "move"))
        print(n, ordinary(n), a, b, c, a - c)
