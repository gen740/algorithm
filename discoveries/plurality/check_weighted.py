"""Verify the constant weighted endgame in the 4k+2 plurality strategy.

The proof of the reduction and its operation count is in PLURALITY.md.
The finite remainder is checked here by all 535 x 1,944 assignments.
"""

import json
import lzma
import sys
from itertools import product
from pathlib import Path
from random import Random

DIR = Path(__file__).resolve().parent


def require(x):
    if not x:
        raise ValueError("plurality verification failed")


def response(a, b, c):
    # The different-colour case has no equalities, else count the
    # three pair indicators. Lookup order is independent of search.
    return (4, 1, 2, None, 3, None, None, 0)[(a == b) + 2 * (a == c) + 4 * (b == c)]


def endgame(table):
    total = 0
    maxq = 0
    required = set()
    for t in range(4):
        for h in range(13):
            if t < 3 and h < 12 and not h % 2:
                continue
            for r in range(-6 if t == 3 else h + 4 - t, h + 13):
                key = f"{t},{r},{h}"
                required.add(key)
                tree = table[key]
                # Verify acyclic transitions and the output type.
                for index, node in enumerate(tree):
                    if node[0] == "out":
                        require(
                            len(node) == 2
                            and (
                                node[1] is None or type(node[1]) == int and node[1] >= 0
                            )
                        )
                        continue
                    require(node[0] == "ask" and len(node) == 3 and len(node[2]) == 5)
                    require(
                        len(set(node[1])) == len(node[1]) == 3
                        and all(type(i) == int and i >= 0 for i in node[1])
                    )
                    for edge in node[2]:
                        if edge is None:
                            continue
                        pins, child = edge
                        require(
                            len(set(pins)) == len(pins)
                            and all(type(i) == int and i >= 0 for i in pins)
                        )
                        require(type(child) == int and 0 <= child < index)
                # Red is colour 0, the first retained non-red is colour 1.
                masses = (r,) + (2,) * t + (1,) * (3 - t) + (h,) + (1,) * 5
                for head in product((1, 2), repeat=3):
                    for tail in product((0, 1, 2), repeat=5):
                        world = (0, 1, *head, *tail)
                        total += 1
                        slots = world
                        node = tree[-1]
                        q = 0
                        while node[0] == "ask":
                            i, j, k = node[1]
                            branch = response(slots[i], slots[j], slots[k])
                            pins, child = node[2][branch]
                            node = tree[child]
                            slots = tuple(slots[v] for v in pins)
                            q += 1
                        maxq = max(maxq, q)
                        score = [0, 0, 0]
                        for a, m in zip(world, masses):
                            score[a] += m
                        top = max(score)
                        if score.count(top) > 1:
                            require(node[1] is None)
                        else:
                            require(
                                node[1] is not None and score[slots[node[1]]] == top
                            )
    require(required == set(table) and total == 535 * 1944 and maxq == 5)
    print(len(required), "weighted cases", total, "assignments", maxq, "questions")


def integrate(table, find=None):
    # Supplemental executions of the actual protocol on uncompressed
    # labels. The arbitrary-size part is justified structurally.
    sys.path.insert(0, str(DIR))
    if find is None:
        from plurality_family import find

    rng = Random(832754)
    samples = 0
    for k in (2, 3, 4, 5, 6, 7, 12, 24, 80, 130):
        n = 4 * k + 2
        for mode in range(3):
            for _ in range(125):
                labels = [rng.randrange(3) for _ in range(n)]
                if mode:
                    labels[0] = 0
                    for i in range(1, n - 5, 2):
                        x = rng.choice((1, 2))
                        labels[i : i + 2] = (
                            rng.choice(([0, x], [x, 0], [x, x]))
                            if mode == 1
                            else [x, x]
                        )
                used = 0

                def oracle(i, j, h, n=n, labels=labels):
                    nonlocal used
                    require(
                        len({i, j, h}) == 3 and min(i, j, h) >= 0 and max(i, j, h) < n
                    )
                    used += 1
                    return response(labels[i], labels[j], labels[h])

                ans = find(n, oracle, table)
                counts = list(map(labels.count, range(3)))
                high = max(counts)
                require(used <= 3 * k)
                if counts.count(high) > 1:
                    require(ans is None)
                else:
                    require(ans is not None and counts[labels[ans]] == high)
                samples += 1
    print(samples, "protocol executions")


if __name__ == "__main__":
    with lzma.open(DIR / "queries/weighted.json.xz", "rt") as f:
        table = json.load(f)
    endgame(table)
    integrate(table)
