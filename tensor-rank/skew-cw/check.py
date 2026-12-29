# SPDX-License-Identifier: Apache-2.0
"""Generate ordered products for alternating stars and an extra slice."""

from collections import defaultdict
from itertools import product
import sys


def terms(q, k=None):
    """Return a list of (left, right, outputs), all integer tuples.

    Coordinate 0 is the center on both input ports. Output i-1 is the
    (0,i) minor. For k>0 the last coordinate is the sum of (1,2), ...,
    (k-1,k) minors. Default k=q. Linear recombination is free.
    """
    if k is None:
        k = q
    if not (0 <= k <= q and q > 0 and k % 2 == 0):
        raise ValueError("need q positive and k even between 0 and q")
    n = q + 1
    m = q + int(k != 0)
    plan = []

    # Indices in forms use the coordinate names, including 0 for the
    # final output. A pair of lists specifies positive and negative terms.
    def form(plus, minus=()):
        return tuple(plus.count(i) - minus.count(i) for i in range(n))

    def emit(left, right, *, plus=(), minus=()):
        coeff = [0] * m
        for i in plus:
            coeff[i - 1] += 1
        for i in minus:
            coeff[i - 1] -= 1
        plan.append((left, right, tuple(coeff)))

    c = form([0])
    start = 1
    while start + 5 <= k:
        a, b, d, f, r, s = range(start, start + 6)
        for x, y, z in ((a, b, r), (d, f, s)):
            # The two triple calculations share the last output.
            emit(form([x]), form([z], [y]), minus=[x, z, 0])
            emit(form([x, 0]), form([z], [y, 0]), plus=[x, z])
            emit(form([y]), form([z], [x]), plus=[0], minus=[y, z])
            emit(form([y, 0]), form([z], [x, 0]), plus=[y, z])
            g = form([x, y, 0], [z])
            emit(c, g, plus=[x, y, z])
            emit(g, c, plus=[z])
        emit(form([s, b], [a]), form([r]), minus=[0])
        emit(form([f], [r, d]), form([s]), minus=[0])
        start += 6

    for x in range(start, k + 1, 2):
        y = x + 1
        emit(form([x]), form([x], [0]), plus=[x], minus=[0])
        emit(form([0], [x]), form([x]), plus=[x])
        emit(form([y]), form([y], [0]), plus=[y, 0])
        emit(form([0], [y]), form([y]), plus=[y])
        emit(form([x], [y]), form([x, y], [0]), plus=[0])

    for i in range(k + 1, n):
        emit(c, form([i]), plus=[i])
        emit(form([i]), c, minus=[i])
    return plan


def verify(q, k, plan):
    n = q + 1
    m = q + int(k != 0)
    if len(plan) != 2*q + (k+2)//3:
        raise ValueError("product count")
    got = defaultdict(int)
    for term in plan:
        if tuple(map(len, term)) != (n, n, m):
            raise ValueError("port sizes")
        nz = [[(i, x) for i, x in enumerate(v) if x] for v in term]
        for (i, a), (j, b), (h, c) in product(*nz):
            got[i, j, h] += a*b*c
    # Direct specification, independent of the grouping into bundles.
    for i, j, h in product(range(n), range(n), range(m)):
        if h < q:
            want = int(i == 0 and j == h+1) - int(j == 0 and i == h+1)
        else:
            want = int(i % 2 == 1 and i+1 == j <= k) - int(j % 2 == 1 and j+1 == i <= k)
        if got.get((i, j, h), 0) != want:
            raise ValueError((q, k, i, j, h))
    return n*n*m


def main():
    cases = count = full = 0
    for q in range(1, 31):
        for k in range(0, q+1, 2):
            size = verify(q, k, terms(q, k))
            cases += 1
            count += size
            if k == q:
                full += size
    bad = terms(6)
    a, b, c = bad[-1]
    bad[-1] = a, b, c[:-1] + (1,)
    try:
        verify(6, 6, bad)
    except ValueError:
        pass
    else:
        sys.exit("accepted a flipped sign")
    print(f"{cases} cases, {count} coefficients ({full} full-rank), rejected a sign error")


if __name__ == "__main__":
    main()
