"""Check the archived schedules against literal insertion and cyclic aggregation."""

from copy import deepcopy
from fractions import Fraction
from itertools import product
import json
from pathlib import Path

from cyclic import schedule, shuffle


def require(ok, message):
    if not ok:
        raise ValueError(message)


def reference(n):
    # Each insertion contributes once, even if the same word occurs again.
    result = {}
    for i, j, k in product(range(n), repeat=3):
        for pos in range(3):
            w = [i, j]
            w.insert(pos, k)
            w = min(w, w[1:] + w[:1], w[2:] + w[:2])
            row = result.setdefault(tuple(w), [0] * n**3)
            row[(i*n + j)*n + k] += 1
    return result


def rank(rows):
    pivots = {}
    for row in rows:
        v = list(map(Fraction, row))
        for j in range(len(v)):
            if not v[j]:
                continue
            if j not in pivots:
                pivots[j] = [x / v[j] for x in v]
                break
            v = [x - v[j]*y for x, y in zip(v, pivots[j])]
    return len(pivots)


def check(plan):
    n, scale, terms = plan["n"], plan["scale"], plan["products"]
    require(type(n) is int and n in (2, 3, 4), "alphabet")
    require(type(scale) is int and scale > 0, "scale")
    require(len(terms) == {2: 4, 3: 13, 4: 29}[n], "count")
    expected = reference(n)
    require(plan["words"] == [list(w) for w in sorted(expected)], "output order")
    actual = [[0] * n**3 for _ in expected]
    for a, b, c in terms:
        require((len(a), len(b), len(c)) == (n*n, n, len(expected)), "shape")
        require(all(type(x) is int for x in a+b+c), "noninteger weight")
        for h, x in enumerate(a):
            for k, y in enumerate(b):
                for r, z in enumerate(c):
                    actual[r][h*n + k] += x*y*z
    for row, w in zip(actual, sorted(expected)):
        require(row == [scale*x for x in expected[w]], "coefficient mismatch")

    # Symmetric totals and orientation differences in the lower-bound argument.
    totals, differences = {}, []
    for w, row in expected.items():
        key = tuple(sorted(w))
        t = totals.setdefault(key, [0] * n**3)
        totals[key] = [x+y for x, y in zip(t, row)]
        i, j, k = w
        if i < j < k:
            diff = [x-y for x, y in zip(row, expected[i, k, j])]
            for a, b, c in product(range(n), repeat=3):
                sign = int((a, b, c) in ((i, j, k), (j, k, i), (k, i, j)))
                sign -= int((a, b, c) in ((i, k, j), (k, j, i), (j, i, k)))
                require(diff[(a*n+b)*n+c] == sign, "wedge coefficient")
            differences.append(diff)
    m = n*(n+1)*(n+2)//6
    require(rank(totals.values()) == m, "dependent symmetric totals")
    require(rank(expected.values()) == m + len(differences), "output rank")
    for row in totals.values():
        for i, j, k in product(range(n), repeat=3):
            require(row[(i*n+j)*n+k] == row[(j*n+i)*n+k], "left symmetry")

    # Exercise the public API independently on nonsymmetric signed inputs.
    a = [[Fraction(5*i-3*j+1, 2+j) for j in range(n)] for i in range(n)]
    b = [Fraction(i-3, i+2) for i in range(n)]
    flat = [a[i][j]*b[k] for i, j, k in product(range(n), repeat=3)]
    require(shuffle(a, b) == {w: sum(s*t for s, t in zip(row, flat))
                              for w, row in expected.items()}, "rational inputs")
    return n**3 * len(expected)


if __name__ == "__main__":
    plans = json.loads(Path(__file__).with_name("plans.json").read_text())
    require([p["n"] for p in plans] == [2, 3, 4], "missing or duplicate alphabet")
    for p in plans:
        count = check(p)
        require(p == schedule(p["n"]), "generated schedule changed")
        bad = deepcopy(p)
        bad["products"][-1][2][0] += 1
        try:
            check(bad)
        except ValueError as err:
            require(str(err) == "coefficient mismatch", "unexpected rejection")
        else:
            raise AssertionError("corrupted schedule passed")
        print(p["n"], "letters,", len(p["products"]), "products,", count,
              "coefficients checked, corrupted output rejected")
