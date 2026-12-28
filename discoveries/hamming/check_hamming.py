"""Independent reader for subset-count and Hamming question tables.

Input rows consist of + and - for Hamming questions and possibly 0 for
auxiliary count questions. The certificate proves that the answer vector is
injective on all binary strings. Leaves are checked by exact finite enumeration.
"""

import argparse
import csv
import json
from functools import cache
from pathlib import Path

DIR = Path(__file__).resolve().parent / "queries"


def require(b):
    if not b:
        raise ValueError("invalid distance certificate")


def decode(rows):
    require(type(rows) == list and 1 <= len(rows) and 1 <= len(rows[0]))
    m = len(rows[0])
    require(
        all(isinstance(s, str) and set(s) <= set("+-0") and len(s) == m for s in rows)
    )
    return tuple(tuple({"+": 1, "-": -1, "0": 0}[v] for v in row) for row in rows)


@cache
def truth(mat):
    # Independent tuple arithmetic. For an additional bit, old signatures
    # and the translated signatures must be disjoint. No packed hashing.
    rows = {(0,) * len(mat)}
    for column in zip(*mat):
        translated = {tuple(x + y for x, y in zip(column, word)) for word in rows}
        require(len(rows) == len(translated) and rows.isdisjoint(translated))
        rows.update(translated)
    return len(rows)


def sign_lift(a, t, out):
    n = len(a)
    b = len(t)
    w = len(a[0])
    require(b <= n and len(out) == n + b and len(out[0]) == w + len(t[0]))
    require(all(0 not in row for row in a + out))
    for j, row in enumerate(out):
        require(row[:w] == a[j % n])
        if j < n:
            continue
        # Paired differences recover all t measurements. The corresponding
        # bits then contribute known offsets, leaving the a measurements.
        diff = tuple(x - y for x, y in zip(out[j - n][w:], row[w:]))
        require(diff == tuple(2 * x for x in t[j - n]))


def parity_lift(a, out):
    n = len(a)
    w = len(a[0])
    require(len(out) == n and len(out[0]) == w + n - 1)
    require(all(0 not in row for row in a))
    # Every a response has the same parity. Subtract the last
    # response modulo two to recover the n-1 appended bits.
    for i, row in enumerate(out):
        require(row[:w] == a[i])
        require(row[w:] == tuple(int(i == j) for j in range(n - 1)))


def double_lift(a, t, out):
    b, n = len(t), len(a)
    w, v = len(a[0]), len(t[0])
    require(n >= b and len(out) == n + b and len(out[0]) == w + v + b)
    for i, row in enumerate(out):
        require(row[:w] == a[i % n])
        if i < n:
            continue
        # The paired difference is exactly twice t's answer plus the
        # individual appended bit. First read these bits by parity,
        # then recover t's input. Subtract both parts to read a.
        diff = tuple(x - y for x, y in zip(out[i - n][w:], row[w:]))
        require(diff[:v] == tuple(2 * x for x in t[i - n]))
        require(diff[v:] == tuple(int(i - n == j) for j in range(b)))


def verify(proof):
    values = {}
    for name, node in proof.items():
        parents = node["parents"]
        sub = [values[k] for k in parents]
        out = decode(node["rows"])
        require(name in (f"s{len(out)}", f"t{len(out)}"))
        if name.startswith("s"):
            require(all(0 not in r for r in out))
        rule = node["rule"]
        if rule == "leaf":
            require(not sub and truth(out) == 1 << len(out[0]))
        else:
            require((rule == "sign") == name.startswith("s"))
            {"parity": parity_lift, "sign": sign_lift, "double": double_lift}[rule](
                *sub, out
            )
        values[name] = out
    return values


def capacities(end, extra):
    # Check the maximum reached by the *specified* three transformations,
    # including their closure. This is not an unrestricted lower bound.
    s = {1: 1, 9: 15, 10: 18}
    t = {1: 1, 5: 11, 6: 14}
    if extra:
        t[7] = 17
    for total in range(2, end + 1):
        for a in range(1, total):
            b = total - a
            if b > a:
                continue
            t[total] = max(t.get(total, 0), t[a] + t[b] + b)
            s[total] = max(s.get(total, 0), s[a] + t[b])
        t[total] = max(t[total], s[total] + total - 1)
    return s, t


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=DIR / "lifts.json")
    a = parser.parse_args()
    proof = json.loads(a.path.read_text())
    checked = verify(proof)
    s, t = capacities(32, False)
    p, r = capacities(32, True)
    wins = {
        decode(q["rows"])
        for q in json.loads((DIR / "probe_runs.json").read_text())
        if not q["unresolved_patterns"]
    }
    require(len(wins) == 2 and checked["t7"] in wins)
    for x in wins:
        require(truth(x) == 131072)
    print("Both 7-by-17 seeds and component lifts verified")

    with (DIR / "capacity.tsv").open() as f:
        saved = list(csv.reader(f, delimiter="\t"))[1:]
    require(
        [list(map(int, row)) for row in saved]
        == [[i, s[i], p[i], t[i], r[i]] for i in range(1, 33)]
    )
    example = json.loads((DIR / "ask-30-15.json").read_text())
    left = decode(example["left"])
    right = decode(example["right"])
    require(truth(left) == 8192 and truth(right) == 131072)
    sign_lift(left, right, decode(example["full"]))
    require(right == checked["t7"])
    for n in range(1, 33):
        if s[n] != p[n]:
            mat = checked[f"s{n}"]
            require(len(mat) == n and len(mat[0]) == p[n])
            print(n, "queries,", s[n], "->", p[n], "bits")
    # A corrupted seed and a wrong row pairing cannot be accepted.
    for fun in (
        lambda: truth(((1, 1),)),
        lambda: sign_lift(left, right, decode(example["full"][:-1])),
    ):
        try:
            fun()
        except ValueError:
            pass
        else:
            raise AssertionError("corrupt witness accepted")


if __name__ == "__main__":
    main()
