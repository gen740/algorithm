"""Exact witnesses for the 18 coefficient permutations and the local test."""
import csv
from collections import defaultdict
from fractions import Fraction as Q
from itertools import permutations, product
from pathlib import Path


def square(w, i, j):
    return Q(w[i, j]*w[i-1, j-1], w[i-1, j]*w[i, j-1])


def violations(w, n):
    return [(i, j) for i in range(1, n) for j in range(2, n-i)
            if square(w, i, j) != square(w, i+1, j-1)]


def factors(w, n):
    z = [Q(1), Q(1)]
    for k in range(2, n):
        z.append(square(w, 1, k-1)*z[-1]**2/z[-2])
    x = [w[i, 0]/z[i] for i in range(n)]
    y = [w[0, j]/z[j]/x[0] for j in range(n)]
    return x, y, z


def interpolate(points, n):
    out = [Q(0)]*n
    for t, value in enumerate(points):
        p = [value]
        for u in range(len(points)):
            if t == u:
                continue
            p = [(x-u*y)*Q(1, t-u) for x, y in zip([0]+p, p+[0])][:n]
        out = [a+b for a, b in zip(out, p)]
    return out


def program(w, n, a, b, mul):
    x, y, z = factors(w, n)
    def evaluate(v, scale, t):
        return sum(r*s*t**i for i, (r, s) in enumerate(zip(v, scale)))
    c = interpolate([mul(evaluate(a, x, t), evaluate(b, y, t))
                     for t in range(2*n-1)], n)
    c = [r*s for r, s in zip(c, z)]
    for (i, j), v in w.items():
        diff = v - x[i]*y[j]*z[i+j]
        if diff:
            c[i+j] += diff*mul(a[i], b[j])
    return c


def integer_eight(w, a, b, mul):
    p = [mul(x, y) for x, y in zip(a, b)]

    def pair(i, j):
        x, y = w[j, i], w[i, j]
        return mul(a[i]+x*a[j], b[i]+y*b[j])-p[i]-x*y*p[j]
    return [w[0, 0]*p[0], pair(0, 1), pair(0, 2)+w[1, 1]*p[1],
            pair(0, 3)+pair(1, 2)]


def test(program, w, n, expected):
    basis = [[int(i == j) for j in range(n)] for i in range(n)]
    for i, j in product(range(n), repeat=2):
        calls = 0
        def mul(x, y):
            nonlocal calls
            calls += 1
            return x*y
        c = program(w, basis[i], basis[j], mul)
        assert calls == expected and len(c) == n
        assert all(val == (w[i, j] if i+j == k else 0) for k, val in enumerate(c))


with Path(__file__).with_name("stress.tsv").open() as source:
    rows = list(csv.DictReader(source, delimiter="\t"))
orders = set(product(set(permutations("121")), set(permutations("1331"))))
assert len(rows) == len(orders) == 18
assert {(tuple(r["order2"]), tuple(r["order3"])) for r in rows} == orders
ranks = []
for row in rows:
    w = {(i, k-i): int(v) for k, entry in enumerate(("1", "11", row["order2"], row["order3"]))
         for i, v in enumerate(entry)}
    bad = bool(violations(w, 4))
    assert bad == (row["passes_cycle"] == "0") == (row["accepted"] == "0")
    ranks.append(7+bad)
    test(lambda w, a, b, op: program(w, 4, a, b, op), w, 4, ranks[-1])
    test(integer_eight, w, 4, 8)
assert ranks.count(7) == 2 and ranks.count(8) == 16
print("18 archived cases: exact upper witnesses and local criterion OK (2/16)")

# Check the cycle criterion against a second test via reconstructed factors.
for n in (4, 5, 6):
    indices = [(i, j) for i in range(1, n) for j in range(1, n-i)]
    passed = 0
    for signs in product((1, -1), repeat=len(indices)):
        w = {(i, j): 1 for i in range(n) for j in range(n-i)}
        w.update(zip(indices, signs))
        x, y, z = factors(w, n)
        ok = all(x[i]*y[j]*z[i+j] == s for (i, j), s in w.items())
        assert ok == (not violations(w, n))
        passed += ok
    assert passed == 2**(n-2)
    print("n =", n, "sign patterns", passed, "/", 2**len(indices))

def projective(n):
    for i in range(n):
        for rest in product(range(3), repeat=n-i-1):
            yield (0,)*i + (1,) + rest


def direction(v):
    s = next((x for x in v if x % 3), 0)
    return tuple(s*x % 3 for x in v)  # inverse of 1 or 2 in F3 is itself


def dimension(rows):
    basis = {}
    for v in rows:
        for i in range(len(v)):
            if not v[i] % 3:
                continue
            if i not in basis:
                basis[i] = direction(v)
                break
            v = [(x-v[i]*y) % 3 for x, y in zip(v, basis[i])]
    return len(basis)


def finite_check():
    # Enumerate all possible 5-spaces containing the four residual slices
    # for A=1,B=2 over F3. Left/right transposition covers the reverse case.
    matrices = [tuple(x*y for x, y in product(u, v))
                for u in projective(3) for v in projective(3)]
    assert len(matrices) == 169
    tested = worst = crowded = 0
    for c, u, v in product(range(3), repeat=3):
        fibers = defaultdict(list)
        for matrix in matrices:
            _, b, d, e, f, g, h, i, j = matrix
            # The quotient by C0,C1,C2,C3 has dimension 5.
            fibers[direction((e-b-c*g, d-f-u*g, h-f-v*g, i-2*g, j))].append(matrix)
        zero = fibers[(0,)*5]
        for line in projective(5):
            members = zero + fibers[line]
            count = dimension(members)
            assert count < 5
            if len(members) >= 5:
                assert line[-2:] == (0, 0) and count == 3
                crowded += 1
            tested += 1
            worst = max(worst, count)
    assert tested == 3267 and crowded == 27
    print("F3: all", tested, "residual extensions, at most", worst, "independent rank-one directions")


finite_check()
