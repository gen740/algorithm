"""A constant-size learned endgame yields a strategy for every n=4k+2, k>=3."""

import json
import lzma
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path

from compress_game import compact, solve

OUT = Path(__file__).resolve().parent / "queries/weighted.json.xz"


def normalize(r, h):
    return max(-6, min(12, r - h) + min(12, h)), min(12, h)


def cases():
    for t in range(4):
        for h in range(13):
            if t < 3 and h % 2 == 0 and h != 12:
                continue
            low = h + 4 - t if t < 3 else -6
            for r in range(low, h + 13):
                yield t, r, h


def train():
    table = {}
    calls = 0
    for t, r, h in cases():
        sizes = (r,) + (2,) * t + (1,) * (3 - t) + (h,)
        init = tuple((0, 1) + a for a in product((1, 2), repeat=3))
        log = StringIO()
        with redirect_stdout(log):
            answer = solve(sum(sizes) + 5, 5, start=(5, sizes, init))
        calls += int(log.getvalue().splitlines()[-1].split()[1])
        if not answer:
            print("FAILED", t, r, h, flush=True)
            continue
        table[f"{t},{r},{h}"] = compact(answer)
        if len(table) % 40 == 0:
            print("ready", len(table), calls, flush=True)
    print("total", len(table), calls, flush=True)
    if len(table) == len(list(cases())):
        with lzma.open(OUT, "wt", preset=3) as f:
            json.dump(table, f, separators=(",", ":"))


def read():
    with lzma.open(OUT, "rt") as f:
        return json.load(f)


def run(program, pins, ask):
    state = len(program) - 1
    while True:
        node = program[state]
        if node[0] == "out":
            return None if node[1] is None else pins[node[1]]
        _, q, edges = node
        answer = ask(*(pins[i] for i in q))
        keep, state = edges[answer]
        pins = [pins[i] for i in keep]


def orient(points, ask):
    """Use one triple per two new components, relative to the first."""
    a, _ = points[0]
    counts = [0, 0]
    reps = [a, None]
    counts[0] = points[0][1]
    for i in range(1, len(points), 2):
        p, m = points[i]
        v, y = points[i + 1] if i + 1 < len(points) else (0, 0)
        ans = ask(a, p, v)
        j = int(ans not in (0, 1))
        counts[j] += m
        reps[j] = p
        if y:
            j = int(ans not in (0, 2))
            counts[j] += y
            reps[j] = v
    return counts, reps


def find(n, ask, table):
    """Find a plurality ball of 4k+2, with at most 3k questions (k>=2).

    A question ask(i,j,k) returns 0 for monochrome, 1,2,3 for just
    i=j, i=k or j=k respectively, and 4 for three different colours.
    Return an input index or None on a tie.
    """
    if n < 10 or n % 4 != 2:
        raise ValueError("expected 4k+2 with k>=2")
    if n == 10:
        with lzma.open(OUT.with_name("game-10-6.json.xz"), "rt") as f:
            return run(json.load(f), list(range(n)), ask)
    return prefix(n, ask, table, finish_three)


def prefix(n, ask, table, finish):
    """The two constructions share the easy branch and differ on all-active pairs."""
    if n < 10 or n % 4 != 2:
        raise ValueError("expected 4k+2 with k>=2")
    k = n // 4
    red = 1
    opposite = []
    points = []

    def pair(i):
        nonlocal red
        q = ask(0, i, i + 1)
        if q == 0:
            red += 2
        elif q in (1, 2):
            red += 1
            points.append((i + (q == 1), 1))
        elif q == 3:
            points.append((i, 2))
        elif q == 4:
            opposite.append(i)
        else:
            raise ValueError(q)

    for i in range(1, n - 5, 2):
        pair(i)
    if len(points) < 2 * k - 2:
        pair(n - 5)
        pair(n - 3)
        if not points and not opposite:
            return 0
        counts, reps = orient(points or [(opposite[0], 0)], ask)
        q = ask(0, reps[0], n - 1)
        z = {2: 0, 3: 1, 4: 2}[q]
        rep = [0, *reps]
        rep[z] = n - 1
        tally = [red, counts[0] + len(opposite), counts[1] + len(opposite)]
        tally[z] += 1
        h = max(tally)
        return None if tally.count(h) > 1 else rep[tally.index(h)]
    return finish(n, ask, table, red, points)


def finish_three(n, ask, table, red, points):
    points.sort(key=lambda v: -v[1])
    kept = points[:3]
    counts, reps = orient(points[3:], ask)
    side = int(counts[1] > counts[0])
    high = counts[side]
    low = counts[1 - side]
    t = sum(size == 2 for _, size in kept)
    r, h = normalize(red - low, high - low)
    program = table[f"{t},{r},{h}"]
    pins = [0, *(p for p, _ in kept), reps[side], *range(n - 5, n)]
    return run(program, pins, ask)


if __name__ == "__main__":
    train()
