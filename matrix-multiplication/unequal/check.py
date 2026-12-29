"""Independent check on every pair of matrix units. Pure Python integers."""

from hashlib import sha256
import gzip
import json
from pathlib import Path

M, K, N = 8, 32, 19
RANK = 2876
DIGEST = "55e8bd2e516871891f2323a3d81c87828cd1dba384d5a9cdc1de8de47fc39702"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load():
    data = gzip.decompress(Path(__file__).with_name("program.json.gz").read_bytes())
    require(sha256(data).hexdigest() == DIGEST, "program bytes")
    item = json.loads(data)
    terms = item["terms"]
    require(item["n"] == [M, K, N] and item["denominator"] == 1, "format")
    require(item["rank"] == RANK == len(terms), "term count")
    for left, right, out in terms:
        for form, dim in zip((left, right, out), (M * K, K * N, N * M)):
            require(len(form) > 0, "empty linear form")
            previous = -1
            for pos, v in form:
                require(type(pos) is int and previous < pos < dim, "sparse position")
                require(type(v) is int and 0 < abs(v) <= 3, "integer coefficient")
                previous = pos
    return terms


def multiply(a, b, terms):
    """Row-major flattened arguments and result. Supports exact scalars."""
    c = [0] * (M * N)
    for left, right, out in terms:
        p = sum(a[i] * x for i, x in left) * sum(b[j] * y for j, y in right)
        for k, z in out:
            c[(k % M) * N + k // M] += z * p
    return c


def verify(terms):
    columns = [[] for _ in range(M * K)]
    for left, right, out in terms:
        for i, x in left:
            columns[i].append((x, right, out))
    for i, col in enumerate(columns):
        row, inner = divmod(i, K)
        # For A = E(row,inner) compute the exact linear operator on B.
        values = [[0] * (N * M) for _ in range(K * N)]
        for x, right, out in col:
            for j, y in right:
                v = values[j]
                for k, z in out:
                    v[k] += x * y * z
        for j in range(N):
            values[inner * N + j][j * M + row] -= 1
        for j, v in enumerate(values):
            if any(v):
                k = next(k for k, val in enumerate(v) if val)
                raise ValueError((i, j, k, v[k]))
    return (M * K * N) ** 2


if __name__ == "__main__":
    terms = load()
    count = verify(terms)
    a = list(range(M * K))
    b = [i % 37 - 18 for i in range(K * N)]
    require(
        multiply(a, b, terms) == [
            sum(a[i * K + k] * b[k * N + j] for k in range(K))
            for i in range(M) for j in range(N)
        ],
        "public application",
    )
    print(f"{len(terms)} ordered products, {count} integer coefficients match")
