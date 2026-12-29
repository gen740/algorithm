"""Verify the expressions entry by entry, with no search dependencies."""
import csv
import itertools
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name="witness.tsv"):
    with (HERE / name).open(encoding="ascii") as source:
        for record in csv.DictReader(source, delimiter="\t"):
            yield {k: v if k in ("first", "second") else int(v)
                   for k, v in record.items()}


def require(pass_test, detail):
    if not pass_test:
        raise ValueError(detail)


def graph(n, key):
    edges = [0] * n
    require(0 <= key < 1 << (n*(n-1)//2), key)
    for i, j in itertools.combinations(range(n), 2):
        if key & 1:
            edges[i] |= 1 << j
            edges[j] |= 1 << i
        key >>= 1
    return edges


def lower(edges):
    """Exhibit a matrix cut by counting distinct restricted characters."""
    best, witness = 1, 0
    n = len(edges)
    for size in range(n//2, 0, -1):
        if best >= (1 << size):
            break
        for indices in itertools.combinations(range(n), size):
            mask = sum(1 << i for i in indices)
            characters = {0}
            for j in indices:
                a = edges[j] & ~mask
                characters |= {a ^ b for b in characters}
            if len(characters) > best:
                best, witness = len(characters), mask
                if best == 1 << size:
                    return best, witness
    return best, witness


def target(edges):
    return [(-1)**sum((edges[i] & x & ((1 << i) - 1)).bit_count()
                      for i in range(len(edges)) if x >> i & 1)
            for x in range(1 << len(edges))]


def transform(real, imag, axes, inverse):
    """Unnormalized. A local Y read is (u-iv,u+iv), a write (u+v,i(u-v))."""
    for j, axis in enumerate(axes):
        if axis == "Z":
            continue
        stride = 1 << j
        for i in range(len(real)):
            if i & stride:
                continue
            k = i + stride
            a, b, c, d = real[i], imag[i], real[k], imag[k]
            if axis == "Y" and not inverse:
                c, d = d, -c
            real[i], imag[i] = a+c, b+d
            if axis == "Y" and inverse:
                real[k], imag[k] = d-b, a-c
            else:
                real[k], imag[k] = a-c, b-d


def expression(r):
    """Return (denominator, list of ((integer, integer), frame, word))."""
    n, p, q = r["n"], r["p"], r["q"]
    require(2 <= n <= 16 and 0 < p < 1 << n and 0 < q < 1 << n
            and p != q, r)
    t = target(graph(n, r["key"]))
    parts = []
    for which, sign in (("first", 1), ("second", -1)):
        axes = r[which]
        require(len(axes) == n and set(axes) <= set("XYZ"), r)
        a, b = t.copy(), [0] * len(t)
        for k, mask in zip("abc", [p, q, p ^ q]):
            require(0 <= r[k] <= 3, r)
            v = sign * (-1)**(r[k] // 2)
            out = b if r[k] % 2 else a
            for x, coeff in enumerate(t):
                out[x] += v * coeff * (1 - 2*((x & mask).bit_count() % 2))
        transform(a, b, axes, False)
        parts.extend(((u << axes.count("Z"), v << axes.count("Z")), axes, x)
                     for x, (u, v) in enumerate(zip(a, b)) if u or v)
    return 2 << n, parts


def expand(n, terms):
    """Evaluate a sum of groups of products. No knowledge of the split."""
    size = 1 << n
    ar, ai = [0] * size, [0] * size
    for axes, group in itertools.groupby(terms, lambda part: part[1]):
        require(len(axes) == n and set(axes) <= set("XYZ"), axes)
        a, b = [0] * size, [0] * size
        for (u, v), _, k in group:
            require(0 <= k < size, k)
            a[k] += u
            b[k] += v
        transform(a, b, axes, True)
        for x in range(size):
            ar[x] += a[x]
            ai[x] += b[x]
    return ar, ai


def check(r):
    den, terms = expression(r)
    n, cost = r["n"], r["cost"]
    require(len(terms) == cost < r["hi"], r)
    a, b = expand(n, terms)
    edges = graph(n, r["key"])
    expected = target(edges)
    require(not any(b) and a == [den * t for t in expected], r)
    floor, mask = lower(edges)
    require(floor == r["lo"] <= cost, (floor, r))
    return mask


if __name__ == "__main__":
    summary, seen = Counter(), {}
    total = 0
    for row in rows():
        require(row["id"] not in seen, row)
        seen[row["id"]] = row
        check(row)
        total += 1 << row["n"]
        summary[row["n"], row["lo"], row["hi"], row["cost"]] += 1
    require(len(seen) == 751, len(seen))
    print(len(seen), "witnesses,", total, "coefficients")
    for key, v in sorted(summary.items()):
        print(key, v)
    from nested import verify
    verify(seen)
