"""Count the implicit determinant decompositions, without listing Bell(n) terms."""
from functools import cache
from math import comb


@cache
def blocks(k, h, t):
    """No singleton blocks, and every block contains one of the first t positions."""
    ways = {(0, 0): 1}
    for i in range(k):
        nxt = {}
        for (single, mature), count in ways.items():
            def add(key, v):
                nxt[key] = nxt.get(key, 0) + v*count
            if i < t and single+mature < h:
                add((single+1, mature), 1)
            if single:
                add((single-1, mature+1), single)
            if mature:
                add((single, mature), mature)
        ways = nxt
    return ways.get((0, h), 0)


def bell(n):
    return sum(comb(n, k)*blocks(k, h, k) for k in range(n+1) for h in range(k//2+1))


def published(n):
    return bell(n) - 2**(n-1) + n + 1


@cache
def tailblocks(k, h):
    # t earlier active rows precede the last block, which has size two.
    return sum((k-t-1)*blocks(k-2, h-1, t) for t in range(h-1, k-1))


@cache
def frontcount(n, m, h):
    k = n-m
    return sum(comb(n-t-1, m-1)*blocks(k, h, t) for t in range(h, k+1))


@cache
def splitcount(n, m, h):
    if h < 2:
        return 0
    return sum(frontcount(n, m+t, h-2)*((t+1)*tailblocks(t, 2) + (comb(t-1, 3) if t >= 5 else 0))
               for t in range(4, n-m-2*(h-2)+1))


def counts(n):
    """All blocks early, or all but the two late blocks early."""
    for k in range(2, n-3):
        m = n-k
        for h in range(1, k//2+1):
            front = frontcount(n,m,h)
            tail = splitcount(n,m,h)
            nested = sum(comb(m+b-1,b-1)*splitcount(n,m+b,h-1)
                         for b in range(2, k-2*(h-1)+1)) if h >= 3 else 0
            yield m, h, front, tail, nested


def cost(n):
    return published(n) - sum((front+tail)*(2**(m-1)-m-1) - front - nested
                              for m, h, front, tail, nested in counts(n))



GREEDY = {6:168, 7:737, 8:3479, 9:17903, 10:98510, 11:576975, 12:3581891}
