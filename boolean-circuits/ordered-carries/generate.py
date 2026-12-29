"""Comparator terminals and exact binary carry recurrences on the non-XOR basis."""

from __future__ import annotations

import csv
import json
from functools import cache
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEEDS = json.loads((ROOT / "seeds.json").read_text())
REF = {
    int(row["n"]): {k: int(v) for k, v in row.items()}
    for row in csv.DictReader((ROOT / "references.csv").read_text().splitlines())
}


class Net:
    """Signed literals, 1-indexed. Constants and buffers disappear during construction."""

    def __init__(self, n):
        self.n = n
        self.counts = {}
        self.gates = []
        self.origin = list(range(1, n + 1))

    def land(self, a, b):
        if a is False or b is False:
            return False
        if a is True or b is True:
            return b if a is True else a
        if a == b:
            return a
        if a == -b:
            return False
        ab = min(a, b), max(a, b)
        if ab not in self.counts:
            self.gates.append(ab)
            self.counts[ab] = self.n + len(self.gates)
        return self.counts[ab]

    def lor(self, a, b):
        return inv(self.land(inv(a), inv(b)))

    def cmp(self, a, b, ordered=False):
        if ordered:
            return a, b
        return self.land(a, b), self.lor(a, b)

    def fa(self, a, b, c, ordered=False):
        # (c + (a xor b)) mod 2 and its carry, plus the carry of a+b.
        lo, hi = self.cmp(a, b, ordered)
        p = self.land(-lo, hi)
        carry, any_one = self.cmp(p, c)
        return self.land(-carry, any_one), self.lor(lo, carry)

    def pack(self, targets):
        # Strip every gate whose output is not read, then renumber.
        live = set(map(abs, targets))
        for i in range(len(self.gates) - 1, -1, -1):
            if self.n + i + 1 in live:
                live.update(map(abs, self.gates[i]))
        ids = self.origin + [
            k for k in range(self.n + 1, self.n + len(self.gates) + 1) if k in live
        ]
        translate = {old: new for new, old in enumerate(ids, 1)}

        def rename(lit):
            assert type(lit) is int and lit
            return translate[lit] if lit > 0 else -translate[-lit]

        gates = [
            [rename(a), rename(b)] for i, (a, b) in enumerate(self.gates, self.n + 1) if i in live
        ]
        return {"n": self.n, "ands": gates, "outputs": [rename(o) for o in targets]}

    def instantiate(self, topology, args):
        assert len(args) == topology["n"]
        bank = [None] + list(args)

        def fetch(i):
            return bank[i] if i > 0 else inv(bank[-i])

        for a, b in topology["ands"]:
            bank.append(self.land(fetch(a), fetch(b)))
        return [fetch(o) for o in topology["outputs"]]


def inv(x):
    return not x if type(x) is bool else -x


def level(g):
    times = [0] * (g["n"] + 1)
    for a, b in g["ands"]:
        times.append(1 + max(times[abs(a)], times[abs(b)]))
    return max(times)


def price(g):
    return len(g["ands"]), level(g)


def tournament(g, args, ops, ordered):
    vals = list(args)
    for i, j in ops:
        fixed_pair = (
            ordered
            and type(vals[i]) is int
            and type(vals[j]) is int
            and (vals[i], vals[j]) == (1, 2)
        )
        vals[i], vals[j] = g.cmp(vals[i], vals[j], fixed_pair)
    return vals


@cache
def terminal(n, ordered):
    """Try the direct odd network and at most two pinned inputs."""
    assert 1 <= n <= 17
    if n == 1:
        return {"n": 1, "ands": [], "outputs": [1]}, "one"
    if n == 2:
        g = Net(n)
        return g.pack([g.cmp(1, 2, ordered)[0]]), "two"
    choices = []
    for key, t in SEEDS["median"].items():
        total = t["n"]
        if total < n or total > n + 2:
            continue
        for fixed in permutations(range(total), total - n):
            # n even: extend by 0. n odd: add 0,1.
            args = [None] * total
            for k, i in enumerate(fixed):
                args[i] = bool(k)
            pair = []
            if ordered:
                pair = list(next((op for op in t["ops"] if not set(op).intersection(fixed)), []))
            perm = pair + [i for i in range(total) if i not in fixed and i not in pair]
            for wire, i in enumerate(perm, 1):
                args[i] = wire
            g = Net(n)
            y = tournament(g, args, t["ops"], ordered)
            out = g.pack([y[total // 2]])
            if not ordered and not fixed:
                assert len(out["ands"]) == t["cost"]
            choices.append((out, key + "".join(f" x{i}={k}" for k, i in enumerate(fixed))))
    return min(choices, key=lambda item: price(item[0]))


def reduce_fas(g, args, count, ordered=False):
    """Keep the parity of each triple among the low bits, packing two per full adder."""
    carries = []

    def split(bits, groups, pre):
        ordinary, extra = divmod((len(bits) - groups) // 2, groups)
        ans = []
        for i in range(groups):
            length = 2 * (ordinary + (i < extra)) + 1
            chunk = bits[:length]
            bits = bits[length:]
            if length == 1:
                ans.append(chunk[0])
                continue
            pieces = split(chunk, 3, pre and not i)
            p, c = g.fa(*pieces, ordered=pre and i == 0 and length == 3)
            ans.append(p)
            carries.append(c)
        return ans

    low = split(args, len(args) - 2 * count, ordered)
    return low, carries, ordered and not count


def compress_maj(g, args, presorted, force_order):
    """For strict majority, choose floor or ceiling that makes the next threshold strict."""
    n = len(args)
    m = n // 2
    if n % 2 == 0 and not force_order:
        low, high, _ = reduce_fas(g, args, m - 1, presorted)
        # One carry, rounded up for n divisible by four.
        high.append(g.lor(*low) if m % 2 == 0 else g.land(*low))
        return high, False

    left = 3 if n % 2 else 4
    low, high, presorted = reduce_fas(g, args, (n - left) // 2, presorted)
    a, b = g.cmp(*low[:2], presorted)
    if n % 4 == 3:
        # Floor of the sum of the last triple divided by 2.
        high.append(g.lor(a, g.land(b, low[2])))
        return high, False
    if n % 4 == 1:
        # Ceiling on three bits. The two carries are already sorted.
        u, v = g.land(a, low[2]), g.lor(b, low[2])
    else:
        c, d = g.cmp(*low[2:])
        if n % 4 == 2:
            # Thresholds 4 and 2 of the four bits.
            u = g.land(a, c)
            v = g.lor(g.lor(a, c), g.land(b, d))
        else:
            # Thresholds 3 and 1.
            u = g.land(g.land(b, d), g.lor(a, c))
            v = g.lor(b, d)
    return [u, v] + high, True


@cache
def majority(n, ordered=False, preserve=True, compare=True, four=True):
    choices = []
    if n <= 3 or (compare and n <= 17):
        choices.append(terminal(n, ordered))
    if n >= 4:
        g = Net(n)
        high, sorted_carry = compress_maj(g, g.origin, ordered, preserve and four)
        sub, plan = majority(len(high), sorted_carry and preserve, preserve, compare, four)
        out = g.pack(g.instantiate(sub, high))
        choices.append((out, f"{n}" + ("*" if sorted_carry and preserve else "") + " " + plan))
    return min(choices, key=lambda item: price(item[0]))


@cache
def sorter(n, comparisons=True):
    choices = []
    if n == 1:
        return {"n": 1, "ands": [], "outputs": [1]}, "one"
    if n == 2:
        return {"n": 2, "ands": [[1, 2], [-2, -1]], "outputs": [3, -4]}, "two"
    if n <= 8 and comparisons:
        g = Net(n)
        choices.append((g.pack(tournament(g, g.origin, SEEDS["sort"][str(n)], False)), f"sort{n}"))
    g = Net(n)
    low, high, _ = reduce_fas(g, g.origin, (n - 1) // 2)
    if len(low) == 2:
        carry, any_one = g.cmp(*low)
        parity = g.land(any_one, -carry)
        high.append(carry)
    else:
        (parity,) = low
    sub, plan = sorter(len(high), comparisons)
    # H[j] says the number of carries is at least j.
    h = [True] + g.instantiate(sub, high)[::-1] + [False]
    targets = [
        h[i // 2] if i % 2 == 0 else g.lor(h[i // 2 + 1], g.land(parity, h[i // 2]))
        for i in range(n, 0, -1)
    ]
    choices.append((g.pack(targets), f"{n} " + plan))
    return min(choices, key=lambda item: price(item[0]))


if __name__ == "__main__":
    for n, row in REF.items():
        print(
            n,
            row["majority_u2"],
            *(price(majority(n, preserve=flag)[0])[0] for flag in [False, True]),
            row["sort_u2"],
            price(sorter(n)[0])[0],
            majority(n)[1],
            sorter(n)[1],
        )
