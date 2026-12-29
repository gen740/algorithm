"""Two distinct constructions and one small edit certificate. Stdlib only."""

import json, sys
from itertools import combinations
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(rows, h=21, w=24):
    if len(rows) != h or any(type(r) is not int or r < 0 or r >> w for r in rows):
        raise ValueError("wrong bit matrix")
    if any((a & b & c).bit_count() >= 3 for a, b, c in combinations(rows, 3)):
        raise ValueError("three rows contain a common triple")
    return sum(r.bit_count() for r in rows)


def independent(rows, h=21, w=24):
    # All column triples, counting how many row supports contain each one.
    if len(rows) != h or any(type(x) is not int or not 0 <= x < 2**w for x in rows):
        raise ValueError("shape")
    seen = Counter()
    total = 0
    for x in rows:
        cols = [j for j, v in enumerate(format(x, f"0{w}b")) if v == "1"]
        seen.update(combinations(cols, 3))
        total += len(cols)
    if max(seen.values(), default=0) > 2:
        raise ValueError("column witness")
    return total


def certificates():
    reps = []
    for line in (HERE / "certificates.jsonl").read_text().splitlines():
        a = json.loads(line)
        x = a["rows"]
        if a["target"] != [21, 24] or check(x) != 212 or independent(x) != 212 or a["value"] != 212:
            raise ValueError(line)
        reps.append(x)
    # Independent row and column permutations preserve sorted row weights.
    if len(reps) != 2 or len({tuple(sorted(x.bit_count() for x in p)) for p in reps}) != 2:
        raise ValueError("different degrees expected")
    return reps


def projection(src):
    if check(src, 25, 25) != 252 or independent(src, 25, 25) != 252:
        raise ValueError("donor")
    for raw in (src, [sum(((x >> i) & 1) << j for j, x in enumerate(src)) for i in range(25)]):
        for drop in range(25):
            part = [(x & ((1 << drop) - 1)) | ((x >> (drop + 1)) << drop) for x in raw]
            sizes = [x.bit_count() for x in part]
            threshold = sorted(sizes)[4]
            if sum(sorted(sizes)[4:]) > 211:
                raise ValueError("stronger restriction")
            if sum(sorted(sizes)[4:]) == 211:
                larger = [j for j, z in enumerate(sizes) if z > threshold]
                tied = [j for j, z in enumerate(sizes) if z == threshold]
                for extra in combinations(tied, 21 - len(larger)):
                    yield [part[i] for i in larger + list(extra)]


def local(data):
    # A single additional 1 at (i,j) conflicts with two other rows
    # containing j iff they also contain some two common old entries of i.
    for i, x in enumerate(data):
        for j in range(24):
            if x >> j & 1:
                continue
            if not any(
                (x & a & b).bit_count() >= 2
                for a, b in combinations([y for y in data if y >> j & 1], 2)
            ):
                raise ValueError((i, j, "unexpected extension"))
    return True


def edit(data):
    z = [(x & 4095) | ((x >> 13) << 12) for i, x in enumerate(data) if i not in (8, 20, 22, 23)]
    if check(z) != 209:
        raise ValueError("unexpected deletion")
    z[0] |= 1 << 15
    z[-1] |= 1 | (1 << 9)
    if sorted(z) not in certificates():
        raise ValueError("unexpected construction")
    return z


def donor(path):
    import re, hashlib

    raw = Path(path).read_bytes()
    if (
        hashlib.sha256(raw).hexdigest()
        != "3041c5951e2666cf417a38894ee4643e06fad08c9ba0d347eae3bea4b5ec8d1c"
    ):
        raise ValueError("wrong public witness")
    return [int(x, 2) for x in re.findall(rb"^    ([01]{25})$", raw, re.M)]


if __name__ == "__main__":
    for c in certificates():
        print(
            "ones", check(c), "row weights", dict(sorted(Counter(x.bit_count() for x in c).items()))
        )
    if sys.argv[1:]:
        src = donor(sys.argv[1])
        options = list(projection(src))
        if len(options) != 72 or not all(local(a) for a in options):
            raise ValueError("unaccounted")
        print(len(options), "maximum restrictions at 211, none admits one more entry")
        print("from a restriction with 209", independent(edit(src)))
