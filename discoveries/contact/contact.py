"""An independent contact contraction and a simultaneous low-monomial minor.

Uses the published center and free variables. The preconditioner and all
rigorous error bounds are recomputed here using only Python integers.
"""

import argparse
import json
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = 320
ONE = 1 << P
RADIUS = 1 << (P - 160)
UNIT = (ONE, 0, 0)
ZERO = (0, 0, 0)
HASH = "16dad41d72f6283eeff211a6ad7ad6fd4f1d96e10e11c1bd699c1bc8d6093e1c"


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def negate(a):
    return (-a[0], -a[1], a[2])


def mul(a, b):
    if a == ZERO or b == ZERO:
        return ZERO
    x, y, e = a
    u, v, f = b
    # L1 on C is submultiplicative. Each center truncation loses <1 unit.
    err = e * (abs(u) + abs(v)) + f * (abs(x) + abs(y)) + e * f
    return ((x * u - y * v) >> P, (x * v + y * u) >> P, 2 + ((err + ONE - 1) >> P))


def dot(values):
    s = ZERO
    for a, b in values:
        s = add(s, mul(a, b))
    return s


def extract(path):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == HASH
    cert = json.loads(data)
    assert cert["m"] == 13 and cert["d"] == 167
    assert cert["P_bits"] == 320 and cert["R_shift"] == 100
    rows = [None] * 195
    for stem, key in [("u0", "free_indices"), ("fixed", "fixed_indices")]:
        for j, index in enumerate(cert[key]):
            rows[index] = [int(stem == "u0")] + [
                int(cert[stem + "_" + lane][j]) for lane in ("re", "im")
            ]
    return rows


def jets(data):
    z = iter((a, b, t * RADIUS) for t, a, b in data[:154])
    q = [[UNIT if i == j else ZERO for j in range(14)] for i in range(3)]
    for k in range(3, 14):

        def form(k=k):
            w = [next(z) for _ in range(k - 1)]
            return [dot((w[j - 1], q[j][d]) for j in range(1, k)) for d in range(14)]

        a, b = form(), form()
        q.append([dot((a[i], b[d - i]) for i in range(d + 1)) for d in range(14)])
    assert next(z, None) is None
    return [row[3:] for row in q[3:]]


def minor(a):
    n = len(a)
    dp = [UNIT]
    for mask in range(1, 1 << n):
        k = mask.bit_count() - 1
        s = ZERO
        for j, v in enumerate(a[k]):
            if mask >> j & 1:
                t = mul(v, dp[mask ^ (1 << j)])
                s = add(s, negate(t) if (mask >> (j + 1)).bit_count() % 2 else t)
        dp.append(s)
    return dp[-1]


def coverage(m):
    """Achievable ambient degree using the published 13-product contact."""
    if m < 13:
        raise ValueError(m)
    if m == 13:
        return 167
    if m == 14:
        return 167 + 13
    return 167 + 26 * (m - 14)


def check_dense(k, b=13):
    """Explicit coefficient Jacobian, omitting no residue classes.

    Substitute S = f_1, f_j = x^(2b) - j*x^b. Check the full coefficient
    rank of the map (S, A, B, C) -> G_k+C over the rationals via a prime.
    """
    width = 2 * b * k + 1
    basis = {}
    modulus = 101

    def add_shifts(poly, order):
        for index in range(order + 1):
            row = {index + d: c % modulus for d, c in poly.items() if c % modulus}
            assert not row or max(row) < width
            while row:
                pivot = max(row)
                if pivot not in basis:
                    factor = pow(row[pivot], -1, modulus)
                    basis[pivot] = {j: (v * factor) % modulus for j, v in row.items()}
                    break
                factor = row[pivot]
                for j, v in basis[pivot].items():
                    w = (row.get(j, 0) - v * factor) % modulus
                    if w:
                        row[j] = w
                    else:
                        row.pop(j, None)

    def prod(indices):
        out = {0: 1}
        for j in indices:
            new = {}
            for i, v in out.items():
                new[i + b] = new.get(i + b, 0) - v * j
                new[i + 2 * b] = new.get(i + 2 * b, 0) + v
            out = new
        return out

    add_shifts({0: 1}, b)
    ds = {}
    for j in range(1, k + 1):
        p = prod(i for i in range(1, k + 1) if i != j)
        for i, v in p.items():
            ds[i] = ds.get(i, 0) + v
        if j > 1:
            add_shifts(p, b)
            add_shifts(prod(range(j, k + 1)), b)
    add_shifts(ds, 2 * b)
    assert len(basis) == width
    return len(basis)


def norm(w):
    a, b, r = w
    return abs(a) + abs(b) + r


def evaluate(rows, radius):
    """Compute the contact residual and columns of its truncated derivative."""
    n = 168
    xs = [(a, b, t * radius) for t, a, b in rows]
    inputs = iter(xs)
    q = [[UNIT if i == j else ZERO for j in range(n)] for i in range(3)]
    layers = {}

    def combine(weights, polys):
        return [dot(zip(weights, coeffs, strict=True)) for coeffs in zip(*polys, strict=True)]

    def product(f, g):
        return [dot((f[j], g[d - j]) for j in range(d + 1)) for d in range(n)]

    for k in range(3, 15):
        a, b = ([next(inputs) for _ in range(k - 1)] for _ in range(2))
        l, r = combine(a, q[1:]), combine(b, q[1:])
        layers[k] = (a, b, l, r)
        q.append(product(l, r))
    c = list(inputs)
    assert len(c) == 15
    residual = combine(c, q)
    residual[-1] = add(residual[-1], negate(UNIT))
    if not radius:
        return residual
    # Adjoint with respect to each q is itself an element of C[x]/(x^168).
    adj = [[w] + [ZERO] * (n - 1) for w in c]
    cols = list(q)
    for k in reversed(range(3, 15)):
        a, b, l, r = layers[k]
        dl = product(adj[k], r)
        dr = product(adj[k], l)
        cols = [product(p, q[j]) for p in (dl, dr) for j in range(1, k)] + cols
        for j in range(1, k):
            adj[j] = combine([UNIT, a[j - 1], b[j - 1]], [adj[j], dl, dr])
    jac = [col for row, col in zip(rows, cols, strict=True) if row[0]]
    assert len(jac) == n
    return jac


def inverse(cols):
    """Untrusted approximate inverse. Validation uses mul, never this arithmetic."""

    def times(a, b):
        x, y, _ = a
        u, v, _ = b
        return ((x * u - y * v) >> P, (x * v + y * u) >> P, 0)

    def reciprocal(a):
        x, y, _ = a
        d = x * x + y * y
        return ((x << (2 * P)) // d, (-y << (2 * P)) // d, 0)

    n = len(cols)
    a = [
        list(row) + [UNIT if i == j else ZERO for j in range(n)]
        for i, row in enumerate(zip(*cols, strict=True))
    ]
    for i in range(n):
        p = max(range(i, n), key=lambda h: sum(abs(v) for v in a[h][i][:2]))
        a[p], a[i] = a[i], a[p]
        t = reciprocal(a[i][i])
        a[i][i:] = [times(t, x) for x in a[i][i:]]
        for j in range(n):
            if i == j:
                continue
            v = negate(a[j][i])
            a[j][i:] = [add(x, times(v, y)) for x, y in zip(a[j][i:], a[i][i:], strict=True)]
    return [row[n:] for row in a]


def certify(rows):
    assert len(rows) == 195 and all(t in (0, 1) for t, a, b in rows)
    residual = evaluate(rows, 0)
    print("center residual bit length", max(map(norm, residual)).bit_length() - P, flush=True)
    assert max(map(norm, residual)) < RADIUS
    jac = evaluate(rows, RADIUS)
    eta = kappa = 0
    for i, row in enumerate(inverse(jac)):
        eta = max(eta, norm(dot(zip(row, residual, strict=True))))
        total = 0
        for j, col in enumerate(jac):
            v = dot(zip(row, col, strict=True))
            total += norm(add(v, negate(UNIT)) if i == j else v)
        kappa = max(kappa, total)
    print("eta", eta, "kappa", kappa, "unit", ONE, flush=True)
    assert kappa < ONE and eta * ONE < (ONE - kappa) * RADIUS


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--original", type=Path, help="optional pinned cert_m13_d167.json")
    opt = p.parse_args()
    rows = [list(map(int, line.split())) for line in (HERE / "box13.tsv").read_text().splitlines()]
    if opt.original:
        assert rows == extract(opt.original)
    x, y, r = minor(jets(rows))
    print("Re Im L1 radius in units of 2^-320", x, y, r, flush=True)
    assert abs(x) + abs(y) > r
    certify(rows)
    for m in range(14, 21):
        d = coverage(m)
        assert d <= m * m - 2
        rank = check_dense(m - 14) if m > 14 else 14
        assert 167 + rank - 1 == d
        print("m", m, "auxiliary dimension", rank, "coverage", d, "upper", m * m - 2)
