"""Verify deterministic plurality controllers independently of their search.

A state here includes all unasked pins. Colours are normalized by first
occurrence. Each reachable branch is weighted by its exact count of labelled
colourings. Pins may be dropped only with a proof of equality to a surviving
pin on every colouring of that branch.
"""

import argparse
import json
import lzma
from functools import cache
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent



def require(ok):
    if not ok:
        raise ValueError("invalid plurality certificate")


def labelled(rows):
    total = 0
    for row in rows:
        t = len(set(row) - {-1})
        total += (1, 3, 6, 6)[t] * 3 ** row.count(-1)
    return total


def canonical(x):
    names = {}
    return tuple(-1 if i < 0 else names.setdefault(i, len(names)) for i in x)


def terminal(pin, w, rows):
    require(pin is None or type(pin) == int and 0 <= pin < len(w))
    for row in rows:
        h = row.count(-1)
        scores = [0, 0, 0]
        for color, size in zip(row, w):
            if color == -1:
                require(size == 1)
            else:
                scores[color] += size
        choices = [None] if pin is None else [row[pin]]
        if choices == [-1]:
            choices = range(3)
            h -= 1
            scores = [0, 0, 0]
            for color, size in zip(row, w):
                if color >= 0:
                    scores[color] += size
        for c in choices:
            for a in range(h + 1):
                for b in range(h - a + 1):
                    full = [
                        m + v + int(i == c and row[pin] == -1)
                        for i, (m, v) in enumerate(zip(scores, (a, b, h - a - b)))
                    ]
                    top = max(full)
                    if pin is None:
                        require(full.count(top) > 1)
                    else:
                        require(full.count(top) == 1 and full[c] == top)


def verify(n, program):
    @cache
    def visit(index, w, rows):
        require(sum(w) == n and min(w) > 0)
        node = program[index]
        if node[0] == "out":
            _, pin = node
            terminal(pin, w, rows)
            return 0, labelled(rows)
        op, q, edges = node
        require(op == "ask" and len(q) == len(set(q)) == 3 and len(edges) == 5)
        require(all(type(i) == int and 0 <= i < len(w) for i in q))
        bins = [set() for _ in edges]
        for row in rows:
            fresh = [i for i in q if row[i] < 0]
            for colors in product(range(3), repeat=len(fresh)):
                x = list(row)
                for j, c in zip(fresh, colors):
                    x[j] = c
                answers = tuple(x[i] for i in q)
                counts = [answers.count(c) for c in answers]
                which = {
                    (3, 3, 3): 0,
                    (2, 2, 1): 1,
                    (2, 1, 2): 2,
                    (1, 2, 2): 3,
                    (1, 1, 1): 4,
                }[tuple(counts)]
                bins[which].add(canonical(x))
        total = cost = 0
        for branch, edge in zip(bins, edges):
            if not branch:
                continue
            keep, child = edge
            require(type(child) == int and 0 <= child < index)
            require(
                len(keep) == len(set(keep))
                and all(type(i) == int and 0 <= i < len(w) for i in keep)
            )
            changed = [w[i] for i in keep]
            for i, c in enumerate(w):
                if i in keep:
                    continue
                witness = next(
                    (
                        j
                        for j, k in enumerate(keep)
                        if all(row[i] == row[k] and row[i] >= 0 for row in branch)
                    ),
                    None,
                )
                require(witness is not None)
                changed[witness] += c
            rest = tuple(
                sorted({canonical(tuple(row[i] for i in keep)) for row in branch})
            )
            depth, size = visit(child, tuple(changed), rest)
            require(size == labelled(branch))
            total += size
            cost = max(cost, 1 + depth)
        require(total == labelled(rows))
        return cost, total

    answer = visit(len(program) - 1, (1,) * n, ((-1,) * n,))
    require(answer[1] == 3**n)
    entries = visit.cache_info().currsize
    visit.cache_clear()
    return (*answer, entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="*")
    a = parser.parse_args()
    files = a.paths or sorted(
        (HERE / "queries").glob(
            "game-*.json.xz"
        )
    )
    require(len(files) > 0)
    for path in files:
        n, d = map(int, path.name.split(".")[0].split("-")[1:])
        with lzma.open(path, "rt") as f:
            tree = json.load(f)
        res = verify(n, tree)
        require(d == res[0])
        print(
            path.name,
            len(tree),
            "nodes",
            res[0],
            "questions",
            res[1],
            "colourings",
            res[2],
            "contexts",
            flush=True,
        )
    for bad in ([["out", None]], [["out", 0]]):
        try:
            verify(3, bad)
        except ValueError:
            pass
        else:
            raise AssertionError("bad policy accepted")


if __name__ == "__main__":
    main()
