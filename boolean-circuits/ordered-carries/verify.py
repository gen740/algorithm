"""Independent check against thresholds on the original variables by reduced ordered BDDs."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def require(b, why):
    if not b:
        raise ValueError(why)


class BDD:
    """Node 1 is True. A negative ID negates a node; the low edge is always positive."""

    def __init__(self, n):
        self.n = n
        self.nodes = [None, (n, 1, 1)]
        self.unique = {}
        self.both = {}

    def make(self, var, a, b):
        if a == b:
            return a
        if a < 0:
            return -self.make(var, -a, -b)
        node = var, a, b
        if node not in self.unique:
            require(len(self.nodes) < 1200000, "BDD allocation guard")
            self.unique[node] = len(self.nodes)
            self.nodes.append(node)
        return self.unique[node]

    def branch(self, idx):
        v, a, b = self.nodes[abs(idx)]
        return (v, a, b) if idx > 0 else (v, -a, -b)

    def product(self, i, j):
        if i == 1 or i == j:
            return j
        if j == 1:
            return i
        if i == -1 or j == -1 or i == -j:
            return -1
        key = (i, j) if i < j else (j, i)
        if key not in self.both:
            v, low, high = self.branch(i)
            w, left, right = self.branch(j)
            if v < w:
                left = right = j
            if w < v:
                low = high = i
            self.both[key] = self.make(
                min(v, w), self.product(low, left), self.product(high, right)
            )
        return self.both[key]

    def thresholds(self):
        # Direct combinatorial specification: T(j,k) on x[j:n] branches
        # to T(j+1,k) and T(j+1,k-1). It does not use the gate generator.
        table = [1] + [-1] * self.n
        for v in range(self.n - 1, -1, -1):
            table = [1] + [self.make(v, table[k], table[k - 1]) for k in range(1, self.n + 1)]
        return table


def check(circuit, family, n, expected=None):
    require(
        type(n) is int and n >= 2 and type(circuit["n"]) is int and circuit["n"] == n, "wrong width"
    )
    gates = circuit["ands"]
    if expected is not None:
        require(len(gates) == expected, "size mismatch")
    d = BDD(n)
    table = d.thresholds()
    target = {
        "sort": table[:0:-1],
        "majority": [table[n // 2 + 1]],
    }[family]
    vals = [None] + [d.make(i, -1, 1) for i in range(n)]
    levels = [0] * (n + 1)

    def read(k):
        require(type(k) is int and 0 < abs(k) < len(vals), "bad literal or cycle")
        return vals[k] if k > 0 else -vals[-k]

    for a, b in gates:
        vals.append(d.product(read(a), read(b)))
        levels.append(max(levels[abs(a)], levels[abs(b)]) + 1)
    require([read(k) for k in circuit["outputs"]] == target, f"{family}({n}) does not match")
    used = {abs(k) for k in circuit["outputs"]}
    for i in range(len(gates) - 1, -1, -1):
        require(i + n + 1 in used, "dead gate")
        used.update(map(abs, gates[i]))
    require(set(range(1, n + 1)).issubset(used), "unused input")
    return len(gates), max(levels), len(d.nodes) - 2


def audit(examples):
    missing = {(f, n) for f in ("majority", "sort") for n in range(2, 64)}
    for row in examples:
        key = row["family"], row["n"]
        require(key in missing, "duplicate or unexpected record")
        missing.remove(key)
        _size, depth, nodes = check(row["circuit"], row["family"], row["n"], row["size"])
        require((depth, nodes) == (row["depth"], row["nodes"]), "changed audit counts")
    require(not missing, "missing records")


if __name__ == "__main__":
    examples = json.loads(Path(sys.argv[1]).read_text())
    audit(examples)
    print("Verified", len(examples), "circuits")
