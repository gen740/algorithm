"""Synthesize a smaller universal plurality controller and its reserve rule.

A pivot-only restriction is useful for cheap synthesis but can hide a valid
program. Retry its failures using all 56 triples on the eight live balls.
"""

import argparse
import json
import lzma
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path

from compress_game import compact, result, solve
from plurality_family import orient, prefix, run

OUT = Path(__file__).resolve().parent / "queries/eight.json.xz"
HEAD = ((0, 1, 1), (0, 1, 2))
WORLDS = tuple(h + t for h in HEAD for t in product(range(3), repeat=5))


def normalize(r, w, h):
    p = min(8, h)
    return max(-6, p + min(8, r - h)), w, p


def weight_range():
    for w in (1, 2):
        for h in range(9):
            for r in range(-6, h + 9):
                yield r, w, h


def name(key):
    return ",".join(map(str, key))


def features():
    # Only the count of red balls a and total non-red weight T are
    # observed. Learn a statistic of (r,w,h) that is constant over every
    # possible choice of the reserve and hidden two-colour assignment.
    groups = []
    for m in (2, 4, 6):
        for s in range(m + 1):
            pieces = (1,) * s + (2,) * (m - s)
            cases = set()
            for i in range(m):
                rest = pieces[:i] + pieces[i + 1 :]
                for assignment in product((0, 1), repeat=m - 1):
                    B, C = sorted(
                        (
                            sum(v for v, c in zip(rest, assignment) if c == j)
                            for j in (0, 1)
                        ),
                        reverse=True,
                    )
                    cases.add((1 + s - C, pieces[i], B - C))
            groups.append(cases)
    survivors = []
    for x, y, z in product(range(1, 3), range(-2, 3), range(-2, 3)):
        if all(
            len({x * r + y * w + z * h for r, w, h in group}) == 1 for group in groups
        ):
            survivors.append((x, y, z))
    return survivors


def attempt(key, full):
    sizes = key + (1,) * 5 if full else key
    start = (0, sizes, WORLDS) if full else (5, sizes, HEAD)
    buf = StringIO()
    with redirect_stdout(buf):
        p = solve(sum(key) + 5, 4, start=start)
    calls = int(buf.getvalue().splitlines()[-1].split()[1])
    return compact(p) if p else None, calls


def train():
    coarse = fallback = 0
    by_goal = {}
    index, programs, missing, extra = {}, [], [], []
    for key in weight_range():
        goal = tuple(result(key + (1,) * 5, x) for x in WORLDS)
        if goal not in by_goal:
            program, used = attempt(key, False)
            coarse += used
            if not program:
                program, used = attempt(key, True)
                fallback += used
                if program:
                    extra.append(key)
            by_goal[goal] = None if not program else len(programs)
            if program:
                programs.append(program)
        pos = by_goal[goal]
        if pos is None:
            missing.append(key)
        else:
            index[name(key)] = pos
    # A missing state may only occur away from the clipping boundaries,
    # so each missing triple has a unique preimage under normalization.
    assert all(h < 8 and -6 < r < h + 8 for r, w, h in missing)
    (coeff,) = features()
    bad = {
        str(i): sorted(
            {sum(a * b for a, b in zip(coeff, key)) for key in missing if key[1] == i}
        )
        for i in (1, 2)
    }
    return {
        "index": index,
        "programs": programs,
        "missing": missing,
        "recovered": extra,
        "features": coeff,
        "forbidden": bad,
        "scans": [coarse, fallback],
    }


def read():
    with lzma.open(OUT, "rt") as f:
        return json.load(f)


def finish(n, ask, table, red, points):
    x, y, _ = table["features"]
    j = x * red + y * sum(weight for _, weight in points)
    w = next(
        w
        for w in (1, 2)
        if j not in table["forbidden"][str(w)] and any(v == w for _, v in points)
    )
    i = next(i for i, (_, v) in enumerate(points) if v == w)
    counts, reps = orient(points[:i] + points[i + 1 :], ask)
    side = int(counts[1] > counts[0])
    low = counts[1 - side]
    key = normalize(red - low, w, counts[side] - low)
    tree = table["programs"][table["index"][name(key)]]
    pins = [0, points[i][0], reps[side], *range(n - 5, n)]
    return run(tree, pins, ask)


def find(n, ask, table):
    """Use at most 3k triple questions for every n=4k+2, including n=10."""
    return prefix(n, ask, table, finish)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise ValueError("enable assertions")
    learned = train()
    data = json.dumps(learned, separators=(",", ":"))
    if args.write:
        with lzma.open(OUT, "wt", preset=3) as f:
            f.write(data)
    assert read() == json.loads(data)
    print("classes", len(learned["programs"]), "covered", len(learned["index"]))
    print({k: v for k, v in learned.items() if k not in ("index", "programs")})
