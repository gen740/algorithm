"""Scalar enumeration and deliberate corruptions of the saved circuit format."""

import copy
import json
import unittest
from itertools import product

from generate import ROOT
from verify import audit, check


def evaluate(circuit, bits):
    signals = [None, *bits]

    def read(lit):
        return signals[abs(lit)] ^ int(lit < 0)

    for left, right in circuit["ands"]:
        signals.append(read(left) & read(right))
    return [read(lit) for lit in circuit["outputs"]]


class Wires(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads((ROOT / "circuits.json").read_text())

    def test_enumerate(self):
        for r in self.rows:
            n = r["n"]
            if n > 11:
                continue
            for x in product((0, 1), repeat=n):
                target = sorted(x) if r["family"] == "sort" else [2 * sum(x) > n]
                self.assertEqual(evaluate(r["circuit"], x), target)

    def test_reject(self):
        sample = next(r["circuit"] for r in self.rows if r["n"] == 8 and r["family"] == "sort")
        bad = []
        for i in (0, -9, 10, True):
            g = copy.deepcopy(sample)
            g["ands"][0][0] = i
            bad.append(g)
        bad.append(dict(sample, n=9))
        bad.append(dict(sample, ands=sample["ands"] + [[1, 2]]))
        bad.append(dict(sample, outputs=sample["outputs"][:-1]))
        bad.append(dict(sample, outputs=sample["outputs"][::-1]))
        bad.append(dict(sample, outputs=[-x for x in sample["outputs"]]))
        for g in bad:
            with self.assertRaises(ValueError):
                check(g, "sort", 8)
        with self.assertRaises(ValueError):
            check(sample, "sort", 8, expected=1)
        with self.assertRaises(ValueError):
            audit([])
        with self.assertRaises(ValueError):
            audit(self.rows[:1] * 2)


if __name__ == "__main__":
    unittest.main()
