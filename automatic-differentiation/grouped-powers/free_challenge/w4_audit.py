"""Check the dimension bottleneck from the basis counts alone.

This is a second, deliberately weaker relaxation than w4.py. Charge each
nonempty mixed group only a+b-1, pay only the minimum possible remaining
rank required by the left and right support deficits. Enumerate positive count compositions first.
"""

from itertools import combinations, product

M = (0, 0, 0, 1, 1, 2, 4)


def compositions(total):
    if not total:
        yield ()
    for j in range(1, total + 1):
        for tail in compositions(total - j):
            yield (j, *tail)


def groups(counts, p, q, e, left, solution=()):
    if not counts:
        yield solution
        return
    m, *tail = counts
    for a, b in product(range(1, 7), repeat=2):
        price = a + b - 1
        if price + len(tail) > left:
            continue
        passed = True
        for subsize in range(len(solution) + 1):
            for subset in combinations(solution, subsize):
                r = a + sum(x for x, y, z in subset)
                s = b + sum(y for x, y, z in subset)
                total = m + sum(z for x, y, z in subset)
                if total + p > e + M[min(6, s)] or total + q > e + M[min(6, r)]:
                    passed = False
                    break
            if not passed:
                break
        if passed:
            yield from groups(tail, p, q, e, left - price, solution + ((a, b, m),))


def audit():
    for e in range(5):
        for p, q in product(range(e + 1), repeat=2):
            for ms in compositions(4 + e - p - q):
                for found in groups(ms, p, q, e, 10 - e):
                    cost = sum(x + y - 1 for x, y, z in found)
                    deficit = max(
                        0, 6 - sum(x for x, y, z in found), 6 - sum(y for x, y, z in found)
                    )
                    if cost + deficit <= 10 - e:
                        yield e, p, q, found


if __name__ == "__main__":
    for candidate in audit():
        print(candidate)
