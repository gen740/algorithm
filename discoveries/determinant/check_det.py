"""Verify deterministic determinant plans, independently count implicit ones."""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import os
import subprocess

from detcost import GREEDY, bell, cost, published
from reblock import as_algorithm, free, owner, plans, pp
from schedules import choose, count


HERE = Path(__file__).resolve().parent


def require(pass_, what):
    if not pass_:
        raise ValueError(what)


def certificate(n, plan):
    d = 1 << (n-1)
    yield f"{n} {len(plan)} {d}\n"
    for c, term in plan:
        v = c*d
        require(v.denominator == 1 and len(term) == n, "nonintegral term")
        yield " ".join(map(str, [int(v)] + [x for row in term for x in row]))+"\n"


def expansion(n, executable, save=False):
    plan = list(plans(n, choose(n)))
    require(len(plan) == GREEDY[n], "explicit count")
    if n <= 6:
        as_algorithm(n, plan)
    cert = "".join(certificate(n, plan))
    path = HERE/"data"/f"det{n}.cp"
    if save:
        path.parent.mkdir(exist_ok=True)
        path.write_text(cert)
    require(path.read_text() == cert, f"plan mismatch {n}")
    subprocess.run([executable], input=cert, text=True, check=True)


def subsets(n):
    # Independent count: label each term by one ordinary set partition
    # and explicitly debit its replacement. No numerical linear algebra.
    written = Counter()
    selected = []
    for p in pp(n):
        if not owner(n, p):
            continue
        selected.append(p)
        unused = free(n, p)
        for s in range(2, len(unused)+1):
            for b in combinations(unused, s):
                written[tuple(sorted((*p, b)))] += 1
    require(max(written.values()) == 1, f"double use {n}")
    total = bell(n)-len(written)
    for p in selected:
        total += (p in written) + 2**(len(free(n, p))-1)
    require(total == cost(n), f"implicit count {n}")


def independent_counts(n):
    # Enumerate words by number of unused positions, singleton and mature
    # blocks. Remember when the first unused position interrupted the word.
    layers = Counter({(0, 0, 0, 0): 1})
    for i in range(n):
        nxt = Counter()
        for (m, single, mature, late), weight in layers.items():
            nxt[m+1, single, mature, late] += weight
            nxt[m, single+1, mature, late+int(m != 0)] += weight
            if single:
                nxt[m, single-1, mature+1, late] += weight * single
            if mature:
                nxt[m, single, mature, late] += weight * mature
        layers = nxt
    require(sum(v for (m, s, _, _), v in layers.items() if not s) == bell(n),
            "ordinary partition count")
    front = {m: sum(v for (g, s, _, ell), v in layers.items() if g == m and not s and not ell)
             for m in range(4, n+1)}
    saved = sum(v*(2**(m-1)-m-2) for m, v in front.items())
    # Root case: its own coefficient remains, unlike non-root front owners.
    saved += 1
    # For two late blocks on t letters the last is a pair or a triple
    # avoiding the first letter. Interleave at most one hole for a pair.
    def pair_options(t):
        return (t+1)*comb(t-1, 2) + (comb(t-1, 3) if t >= 5 else 0)
    for m in range(4, n-3):
        for t in range(4, n-m+1):
            ways = front[m+t] * pair_options(t)
            saved += ways*(2**(m-1)-m-1)
            # A tail owner with an early parent block deleted from it.
            for b in range(2, n-m-t+1):
                saved -= comb(m+b-1, b-1)*front[m+t+b]*pair_options(t)
    require(bell(n)-saved == cost(n), f"independent word count {n}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true")
    parser.add_argument("--no-compiler", action="store_true")
    args = parser.parse_args()
    if not args.no_compiler:
        with TemporaryDirectory(dir=HERE) as scratch:
            exe = Path(scratch)/"gram"
            subprocess.run([os.environ.get("CXX", "c++"), "-std=c++20", "-O3",
                            str(HERE/"gram.cpp"), "-o", str(exe)], check=True)
            for n in range(6, 10):
                expansion(n, exe, args.save)
    # Bell's recurrence by fixing the block containing letter #1.
    values = [1]
    for n in range(1, 21):
        values.append(sum(comb(n-1, i)*values[i] for i in range(n)))
        require(values[n] == bell(n), "Bell recurrence")
        if n < 5:
            continue
        if n <= 10:
            subsets(n)
        if n in GREEDY:
            require(count(n, choose(n), values[n]) == GREEDY[n], "greedy count")
        independent_counts(n)
        print(n, published(n), GREEDY.get(n, cost(n)), cost(n), cost(n) << (n-1))


if __name__ == "__main__":
    main()
