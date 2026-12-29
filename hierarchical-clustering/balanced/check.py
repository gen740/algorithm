# SPDX-License-Identifier: Apache-2.0
"""Independent exact subset DP and checks of the two-colour gap identity."""

from functools import lru_cache
from math import comb, factorial, prod


def require(ok, message):
    if not ok:
        raise ValueError(message)


def trees(leaves):
    return prod(range(1, 2*leaves-2, 2))


def formula(k, t):
    n = k*t
    numerator = n*(k-1)*(n*n+k)
    require(numerator % (3*k) == 0, "non-integral cost")
    return numerator // (3*k), factorial(t)**(k-1) * trees(t) * trees(k)**t


def splits(mask):
    # The least label must be in the second child. Every unordered split occurs once.
    rest = mask & (mask-1)
    a = rest
    while a:
        yield a, mask ^ a
        a = (a-1) & rest


def induced_sizes(mask, colours):
    return tuple((mask & c).bit_count() for c in colours)


def direct(k, t):
    """Enumerate all splits of labelled sets. No use of the conjectured formula."""
    n = k*t
    colours = tuple(((1 << t)-1) << (i*t) for i in range(k))
    full = (1 << n) - 1
    # Count the graph edges inside each subset, one distinct label at a time.
    inside = [0] * (full + 1)
    for s in range(1, full + 1):
        i = (s & -s).bit_length()-1
        rest = s ^ (1 << i)
        inside[s] = inside[rest] + (rest & ~colours[i//t]).bit_count()

    @lru_cache(None)
    def solve(s):
        if s.bit_count() == 1:
            return 0, 1
        best, count = n**4, 0
        for a, b in splits(s):
            x, y = solve(a)
            z, w = solve(b)
            cost = x + z + s.bit_count() * (inside[s]-inside[a]-inside[b])
            if cost < best:
                best, count = cost, y*w
            elif cost == best:
                count += y*w
        return best, count

    # Check every optimal split reachable from the root after solving.
    @lru_cache(None)
    def inspect(s):
        if s.bit_count() == 1:
            return
        here = induced_sizes(s, colours)
        require(max(here) == 1 or len(set(here)) == 1, "mixed cluster")
        for a, b in splits(s):
            x, z = solve(a)[0], solve(b)[0]
            attained = x + z + s.bit_count()*(inside[s]-inside[a]-inside[b]) == solve(s)[0]
            expected = max(here) == 1 or len(set(induced_sizes(a, colours))) == 1
            require(attained == expected, "unexpected optimum split")
            if attained:
                inspect(a)
                inspect(b)

    ans = solve(full)
    inspect(full)
    return ans


def verify_gap(t):
    """Evaluate the slack on every labelled binary tree for two equal parts."""
    red = (1 << t) - 1

    @lru_cache(None)
    def profiles(s):
        if s.bit_count() == 1:
            return [(0, 0)]
        out = []
        for a, b in splits(s):
            u, v = a.bit_count(), b.bit_count()
            i, j = (a & red).bit_count(), (b & red).bit_count()
            cross = i*(v-j) + j*(u-i)
            gap = v*(2*i-u)**2 + u*(2*j-v)**2 - (u == 1) - (v == 1)
            for x, y in profiles(a):
                for z, w in profiles(b):
                    out.append((x+z+(u+v)*cross, y+w+gap))
        return out

    all_pairs = profiles((1 << (2*t))-1)
    require(len(all_pairs) == trees(2*t), "tree count")
    minimum = min(price for price, _ in all_pairs)
    require(all(4*(price-minimum) == gaps >= 0 for price, gaps in all_pairs), "gap identity")
    return len(all_pairs)


def main():
    cases = 0
    for k in range(1, 13):
        for t in range(1, 12//k + 1):
            cost, count = direct(k, t)
            require((cost, count) == formula(k, t), f"failed at {k} parts of size {t}")
            require(cost == comb(k, 2)*formula(2, t)[0] + 2*comb(k, 3)*t**3, "pair split")
            cases += 1
            if k*t == 12:
                print(f"k={k} t={t} minimum={cost} trees={count}")
    print("verified labelled optimum and all optimal splits:", cases, "cases")
    print("two-colour trees checked:", sum(verify_gap(t) for t in range(1, 5)))


if __name__ == "__main__":
    main()
