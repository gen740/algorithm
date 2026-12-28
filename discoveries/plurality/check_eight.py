"""Verify the eight-ball variant on all its weights and all ten-ball inputs.

The logic coupling exceptional weight triples to an observable scalar is
proved for arbitrarily many balls in PLURALITY.md.
"""

import json
import lzma
import sys
from itertools import product

from check_weighted import DIR, integrate, require, response


def small(table):
    require(table["features"] == [2, -1, -1])
    require(table["forbidden"] == {"1": [0], "2": [2, 3]})
    excluded = {(1, 1, 1), (3, 2, 2), (4, 2, 3)}
    require(set(map(tuple, table["missing"])) == excluded)
    programs = table["programs"]
    index = table["index"]
    expected = {
        (r, w, h) for h in range(9) for w in (1, 2) for r in range(-6, h + 9)
    } - excluded
    require({",".join(map(str, k)) for k in expected} == set(index))
    require(len(programs) == 163 and set(index.values()) == set(range(len(programs))))
    for tree in programs:
        for idx, node in enumerate(tree):
            if node[0] == "out":
                require(
                    len(node) == 2
                    and (node[1] is None or type(node[1]) == int and node[1] >= 0)
                )
                continue
            require(len(node) == 3 and node[0] == "ask" and len(node[2]) == 5)
            require(
                len(node[1]) == len(set(node[1])) == 3
                and all(type(i) == int and i >= 0 for i in node[1])
            )
            for edge in node[2]:
                if edge is None:
                    continue
                keep, child = edge
                require(
                    type(child) == int
                    and 0 <= child < idx
                    and len(keep) == len(set(keep))
                )
                require(all(type(i) == int and i >= 0 for i in keep))
    count = longest = 0
    for r, w, h in sorted(expected):
        tree = programs[index[f"{r},{w},{h}"]]
        for c in (1, 2):
            for xs in product(range(3), repeat=5):
                world = (0, 1, c) + xs
                scores = [xs.count(0) + r, xs.count(1) + w, xs.count(2)]
                scores[c] += h
                winner = (
                    None if scores.count(max(scores)) > 1 else scores.index(max(scores))
                )
                slots = tuple(range(8))
                node = tree[-1]
                q = 0
                while node[0] == "ask":
                    i, j, k = (slots[x] for x in node[1])
                    reply = response(world[i], world[j], world[k])
                    keep, ad = node[2][reply]
                    slots = tuple(slots[x] for x in keep)
                    node = tree[ad]
                    q += 1
                require(q <= 4)
                longest = max(q, longest)
                answer = None if node[1] is None else world[slots[node[1]]]
                require(answer == winner)
                count += 1
    require(count == 339 * 486 and longest == 4)
    print(
        len(programs),
        "programs,",
        len(index),
        "weights,",
        count,
        "assignments,",
        longest,
        "questions",
    )


def base(table, find):
    cost = count = 0
    for row in product(range(3), repeat=10):
        q = 0

        def ask(i, j, h, row=row):
            nonlocal q
            require(len({i, j, h}) == 3 and 0 <= min(i, j, h) <= max(i, j, h) < 10)
            q += 1
            return response(row[i], row[j], row[h])

        answer = find(10, ask, table)
        tally = [row.count(c) for c in range(3)]
        if tally.count(max(tally)) == 1:
            require(
                type(answer) == int
                and 0 <= answer < 10
                and tally[row[answer]] == max(tally)
            )
        else:
            require(answer is None)
        cost = max(cost, q)
        count += 1
    require(cost == 6 and count == 59049)
    print("eight-ball method,", count, "ten-ball colourings,", cost, "questions")


if __name__ == "__main__":
    with lzma.open(DIR / "queries/eight.json.xz", "rt") as f:
        table = json.load(f)
    small(table)
    sys.path.insert(0, str(DIR))
    from short_end import find

    base(table, find)
    integrate(table, find)
