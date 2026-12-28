"""Search three-colour plurality strategies, compressing equal known classes.

Early questions introduce two new balls at once with one old pivot. After
that, distinctions are made within the remaining finite family of colourings.
This restricted search can certify a win but cannot certify a refutation.
"""

import json
import lzma
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from time import process_time


def normalize(row):
    q = {}
    return tuple(q.setdefault(c, len(q)) for c in row)


def unique(rows):
    return tuple(sorted(set(map(normalize, rows))))


def merge(sizes, worlds):
    # Distinct labels within one class can be represented by its first
    # member. All future comparisons admit that substitution.
    columns = {}
    masses = []
    refs = []
    for i, c in enumerate(zip(*worlds)):
        if c not in columns:
            columns[c] = len(masses)
            masses.append(0)
            refs.append(i)
        masses[columns[c]] += sizes[i]
    if not masses:
        return (), (), ()
    keys = list(columns)

    def label(i):
        u = keys[i]
        return (
            -masses[i],
            sorted(
                (masses[j], sum(x == y for x, y in zip(u, v)))
                for j, v in enumerate(keys)
            ),
        )

    order = sorted(range(len(masses)), key=label)
    keep = tuple(refs[i] for i in order)
    rows = unique(tuple(row[i] for i in keep) for row in worlds)
    return tuple(masses[i] for i in order), rows, keep


def reply(a, b, c):
    if a == b:
        return 0 if a == c else 1
    return 2 if a == c else 3 if b == c else 4


def branches(worlds, q):
    kids = [[] for _ in range(5)]
    i, j, k = q
    for x in worlds:
        kids[reply(x[i], x[j], x[k])].append(x)
    return kids


def result(sizes, row):
    w = [0, 0, 0]
    for x, c in zip(sizes, row):
        w[c] += x
    h = max(w)
    if w.count(h) > 1:
        return 1 << len(row)
    return sum(1 << i for i, c in enumerate(row) if w[c] == h)


def solve(n, limit, pivots=0, cap=50000, start=None):
    count = queries = 0

    @lru_cache(15000)
    def state(u, w, worlds, d):
        nonlocal count, queries
        count += 1
        if count > cap:
            raise TimeoutError
        k = len(w)
        if count % 5000 == 0:
            print("expanding", count, queries, round(process_time(), 2), flush=True)
        if min(w) >= 0 and w[0] * 2 > n:
            return ("out", 0)
        if u:
            if d <= 0:
                return None
            if u == 1:
                return state(
                    0,
                    w + (1,),
                    unique(row + (c,) for row in worlds for c in range(3)),
                    d,
                )
            pool = unique(
                row + a for row in worlds for a in product(range(3), repeat=2)
            )
            options = []
            tried = set()
            for i in range(k):
                if n - u < 2 * pivots + 1 and i != 0:
                    continue
                q = (i, k, k + 1)
                kids = branches(pool, q)
                queries += 1
                signature = tuple(tuple(k) for k in kids)
                if signature in tried:
                    continue
                tried.add(signature)
                options.append((max(map(len, kids)), q, kids))
            for _, q, kids in sorted(options):
                ans = [None] * 5
                for j in sorted(range(5), key=lambda j: -len(kids[j])):
                    if not kids[j]:
                        continue
                    weights, rows, keep = merge(w + (1, 1), kids[j])
                    child = state(u - 2, weights, rows, d - 1)
                    if child is None:
                        break
                    ans[j] = keep + (tuple(range(k + 2, k + u))), child
                else:
                    return ("ask", q, ans)
            return None
        terminal = (1 << (k + 1)) - 1
        for x in worlds:
            terminal &= result(w, x)
            if not terminal:
                break
        if terminal:
            pin = (terminal & -terminal).bit_length() - 1
            return ("out", None if pin == k else pin)
        if not d:
            return None
        # At this point all balls have been introduced. Cache questions
        # as bit partitions, and postpone relabelling until after selection.
        allowed = [result(w, x) for x in worlds]

        def common(mask):
            answer = (1 << (k + 1)) - 1
            while mask:
                b = mask & -mask
                answer &= allowed[b.bit_length() - 1]
                if answer == 0:
                    return None
                mask -= b
            pin = (answer & -answer).bit_length() - 1
            return ("out", None if pin == k else pin)

        questions = []
        seen = set()
        for q in combinations(range(k), 3) if k > 2 else [(0, 0, 1)]:
            i, j, h = q
            parts = [0] * 5
            for idx, row in enumerate(worlds):
                parts[reply(row[i], row[j], row[h])] |= 1 << idx
            group = tuple(sorted(parts))
            if not group[-2] or group in seen:
                continue
            seen.add(group)
            questions.append((q, parts))

        @lru_cache(None)
        def finish(live, budget):
            nonlocal queries
            t = common(live)
            if t or not budget:
                return t
            choices = []
            signatures = set()
            for q, parts in questions:
                sub = [live & p for p in parts]
                sig = tuple(sorted(sub))
                queries += 1
                if sig[-1] == live or sig in signatures:
                    continue
                signatures.add(sig)
                choices.append((max(v.bit_count() for v in sig), q, sub))
            for _, q, sub in sorted(choices):
                kids = [None] * 5
                for j in sorted(range(5), key=lambda j: -sub[j].bit_count()):
                    if not sub[j]:
                        continue
                    subtree = finish(sub[j], budget - 1)
                    if subtree is None:
                        break
                    kids[j] = (tuple(range(k)), subtree)
                else:
                    return ("ask", q, kids)
            return None

        plan = finish((1 << len(worlds)) - 1, d)
        finish.cache_clear()
        return plan

    try:
        return (
            state(n - 1, (1,), ((0,),), limit)
            if start is None
            else state(*start, limit)
        )
    finally:
        print(count, queries, state.cache_info(), flush=True)
        state.cache_clear()


def unpack(node, pins, n):
    if node[0] == "out":
        return ["out", None if node[1] is None else pins[node[1]]]
    _, qs, kids = node
    indices = [pins[i] for i in qs]
    if len(set(indices)) != 3:
        raise ValueError("two-class state needs a repeated ball representative")
    res = ["ask", indices]
    for kid in kids:
        if kid is None:
            res.append([])
        else:
            keep, sub = kid
            res.append(unpack(sub, tuple(pins[i] for i in keep), n))
    return res


def compact(plan):
    table = []
    index = {}
    assigned = {}

    def add(node):
        if id(node) in assigned:
            return assigned[id(node)]
        if node[0] == "out":
            key = node
        else:
            _, q, children = node
            key = (
                "ask",
                q,
                tuple(None if c is None else (c[0], add(c[1])) for c in children),
            )
        if key not in index:
            index[key] = len(table)
            table.append(key)
        assigned[id(node)] = index[key]
        return index[key]

    assert add(plan) == len(table) - 1
    return table


if __name__ == "__main__":
    import sys

    n, pivots, limit = map(int, sys.argv[1:])
    d = (3 * n - 2) // 4 - 1
    a = solve(n, d, pivots, limit)
    print(n, d, pivots, bool(a), process_time(), flush=True)
    if a:
        out = compact(a)
        path = Path(f"queries/game-{n}-{d}.json.xz")
        with lzma.open(path, "wt", preset=3) as f:
            json.dump(out, f, separators=(",", ":"))
