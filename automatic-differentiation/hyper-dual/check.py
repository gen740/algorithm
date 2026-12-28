"""Verify identities and count scalar operations on the actual schedule (stdlib)."""
import csv
import json
from pathlib import Path
from fractions import Fraction as F
from itertools import product

from formulas import seven_graph, nine_graph


def identity():
    # Each ordered monomial has one left and one right variable. No swaps.
    basis = [tuple(F(i == j) for i in range(4)) for j in range(4)]
    def gemm(a, b, acc=0):
        return a*b + acc

    for i, j in product(range(4), repeat=2):
        args = basis[i] + basis[j]
        expected = (0,)*4 if i & j else basis[i | j]
        assert nine_graph(args, gemm) == expected
        for sx, sy in [(F(1), F(1)), (F(1, 8), F(16)), (F(7, 3), F(5, 9))]:
            for center in (False, True):
                got = seven_graph(args, sx, sy, lambda u, x, v, y: x*u+y*v, gemm,
                                  centered=center)
                assert got == expected


def operations(m, k, n, seven, centered=False):
    # Disjoint totals: GEMMs, bilinear products, constant scales, additions.
    totals = [0]*4
    class Block:
        def __init__(self, r, c):
            self.shape = (r, c)

        def __add__(self, other):
            assert self.shape == other.shape
            r, c = self.shape
            totals[3] += r*c
            return self

        __sub__ = __add__

    def mix(u, x, v, y):
        r, c = u.shape
        totals[2] += 2*r*c
        return u+v

    def gemm(u, v, acc=None):
        r, inner = u.shape
        assert inner == v.shape[0]
        c = v.shape[1]
        totals[0] += 1
        totals[1] += r*c*inner
        totals[3] += r*c*(inner-1)
        out = Block(r, c)
        return out if acc is None else out+acc

    args = [Block(m, k) for _ in range(4)] + [Block(k, n) for _ in range(4)]
    if seven:
        seven_graph(args, 1., 1., mix, gemm, centered=centered)
    else:
        nine_graph(args, gemm)
    return totals


def counts():
    for m, k, n in product((1, 2, 7, 13, 1024), repeat=3):
        vol, area, faces = m*k*n, m*n, m*k+k*n
        base = operations(m, k, n, False)
        new = operations(m, k, n, True)
        assert base == [9, 9*vol, 0, 9*vol-4*area]
        assert new == [7, 7*vol, 4*faces+6*area, 7*vol+4*faces+area]
        assert operations(m, k, n, True, True) == new[:3] + [new[3]+area]
        assert sum(base[1:])-sum(new[1:]) == 4*vol-8*faces-11*area
    for side in (6, 7, 1024):
        base, new = [sum(operations(side, side, side, s)[1:]) for s in (False, True)]
        assert (new < base) == (side >= 7)
        print(f'n={side}: {base} -> {new} arithmetic ops, excluding scale selection')


def audit():
    folder = Path(__file__).resolve().parent / "results"
    for name in ("default", "limited", "repeat"):
        cases = json.loads((folder / f"{name}.json").read_text())["cases"]
        assert len(cases) == (2 if name == "repeat" else 6)
        with (folder / f"{name}.csv").open() as f:
            rows = list(csv.DictReader(f))
        methods = {"torch_ad", "torch7", "jax_ad", "jax7", "autograd", "nine",
                   "seven", "adaptive"}
        if name == "repeat":
            methods.add("centered")
        for key, case in cases.items():
            n, kind = key.split(":")
            for family, count in (("ad", 9), ("7", 7)):
                suffix = "_ad" if family == "ad" else "7"
                assert len(case["jax"+suffix]["hlo"]) == count
                assert len(case["torch"+suffix]["ops"]) == count
            subset = [r for r in rows if (r["n"], r["case"]) == (n, kind)]
            assert {r["method"] for r in subset} == methods
            for method in methods:
                series = [r for r in subset if r["method"] == method]
                assert len(series) == 15 == len({(r["seed"], r["rep"]) for r in series})
                error = max(float(r["error"]) for r in series)
                rejected = kind in ("rows", "inner") and method in ("seven", "jax7", "torch7")
                assert (error > 1e-10) == rejected
        print(name, len(rows), "measurements checked")


if __name__ == '__main__':
    identity()
    counts()
    audit()
