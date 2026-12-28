"""Count a type-IV cosine transform by grouping the type-III input sums."""

from functools import cache
from math import comb


def published(n):
    m = n.bit_length() - 1
    return (51 * n * m + 31 * n + (6 * m - 4) * (-1) ** m) // 27


def grouped_price(n):
    """Save every possible half layer in the leaf groups, with no search."""
    m = n.bit_length() - 1
    return published(n) - sum(
        (1 << (j - 1)) * (j // 3) * (2 * comb(m - 1 - j, j) + comb(m - 1 - j, j - 1))
        for j in range(3, m // 2 + 1)
    )


def plan(n, mode="move"):
    if n < 2 or n & (n - 1) or mode not in ("move", "static", "classical"):
        raise ValueError((n, mode))
    m = n.bit_length() - 1
    scales = range(m // 3 + 1) if mode == "move" else (0,)

    def leaf(g, charge, e):
        k = g.bit_length() - 1
        blocks = (0,) if mode == "classical" else range(k // 3 + 1)
        return min((g * (2 * k - b + 2 * (charge or b != e)) // 2, b) for b in blocks)

    @cache
    def dp(n, g, level, e):
        if n == 1:
            c, b = leaf(g // 2, level != 1, e)
            return 2 * c, b, 0
        if n == 2:
            c, b = leaf(g // 2, True, e)
            d, h = leaf(g, level != 1, e)
            return 2 * c + d + (2 + (level == 4)) * g, b, h
        best = []
        for local in scales if level == 4 else [e]:
            a = dp(n // 2, g, 2 if level == 4 else 2 * level, local)[0]
            for odd in scales if level == 2 else [local]:
                b = dp(n // 4, 2 * g, 1, odd)[0]
                best.append((a + b + n * g * {1: 4, 2: 5, 4: 6}[level] // 2, local, odd))
        return min(best)

    total, e = min((dp(n // 2, 2, 1, e)[0] + 3 * n, e) for e in scales)
    return total, e, dp
