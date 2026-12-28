"""Rational CP decompositions from affine cubes in a set partition formula."""
from __future__ import annotations
from collections import defaultdict
from itertools import combinations, permutations, product
from math import factorial, prod, lcm
from fractions import Fraction as Q




def pp(n):
    """A block of size one is implicit."""
    def extend(parts, todo):
        yield parts
        for m in range(2, len(todo)+1):
            for block in combinations(todo, m):
                if parts and parts[-1] >= block:
                    continue
                yield from extend(parts + (block,), tuple(i for i in todo if i not in block))
    yield from extend((), tuple(range(n)))


def coeff(parts):
    return (-1)**sum(len(a)+1 for a in parts) * factorial(len(parts))


def form(n, parts):
    used = {i:s for s in parts for i in s}
    return tuple(tuple(int(j in used[i] and j != i) if i in used else int(j == i or j in used)
                       for j in range(n)) for i in range(n))


def free(n, parts):
    return tuple(i for i in range(n) if all(i not in s for s in parts))


def parent(n):
    return {p: coeff(p) for p in pp(n)}


def compressed(n, parts):
    """Represent the complete alternating sum over all subsets of unused labels."""
    avail = free(n, parts)
    base = form(n, parts)
    for signs in product((1, -1), repeat=len(avail)-1):
        delta = dict(zip(avail, (1, *signs)))
        yield Q((-1)**len(avail)*prod(signs), 2**(len(avail)-1)), tuple(
            tuple(delta.get(j, 0) - delta[i]*((j not in delta) + 2*(j == i))
                  for j in range(n)) if i in delta else base[i]
            for i in range(n))


def plans(n, owners):
    slots = parent(n)
    savings = defaultdict(Q)
    for p in owners:
        avail = free(n, p)
        m = coeff(p)*(len(p)+1)
        for size in range(2, len(avail)+1):
            for b in combinations(avail, size):
                row = tuple(sorted((*p, b)))
                slots[row] -= m*(-1)**(size+1)
        slots[p] += m
        savings[p] -= m
    for p, c in slots.items():
        if c:
            yield Q(c), form(n, p)
    for p, m in savings.items():
        if m:
            for c, term in compressed(n, p):
                yield c*m, term


def anchored(n):
    return [()] + [p for p in pp(n) if len(p) == 1 and 0 in p[0] and len(free(n, p)) >= 4]


def as_algorithm(n, plan):
    """Expand sparse row products and compare against the Leibniz formula."""
    sums = defaultdict(Q)
    for c, rows in plan:
        choices = [[(i,x) for i,x in enumerate(row) if x] for row in rows]
        for terms in product(*choices):
            sums[tuple(i for i,x in terms)] += c * prod(x for i,x in terms)
    expected = {p: (-1)**sum(i > j for i,j in combinations(p,2))
                for p in permutations(range(n))}
    if {k:v for k,v in sums.items() if v} != expected:
        raise ValueError("wrong determinant")


def owner(n, p):
    if not p:
        return True
    avail = free(n, p)
    m = len(avail)
    if m < 4:
        return False
    front = all(a[0] < avail[0] for a in p)
    tail = (len(p) >= 2 and all(a[0] < avail[0] for a in p[:-2])
            and ((len(p[-1]) == 2 and p[-2][0] > avail[-2])
                 or (len(p[-1]) == 3 and p[-2][0] > avail[-1])))
    return front or tail


def general(n):
    return plans(n, [p for p in pp(n) if owner(n,p)])
