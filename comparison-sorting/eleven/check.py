# SPDX-License-Identifier: Apache-2.0
"""Rebuild and check the decision trees using only a local C++20 compiler."""
import argparse
from fractions import Fraction
from math import factorial
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
# Keys, height limit (-1 means unrestricted), search budget above the binary
# tree bound, expected external path length, actual maximum depth of witness.
CASES = [
    (2, -1, 0, 2, 1),
    (3, -1, 0, 16, 3),
    (4, -1, 0, 112, 5),
    (5, -1, 0, 832, 7),
    (6, -1, 0, 6896, 10),
    (7, -1, 48, 62416, 13),
    (8, -1, 384, 620160, 16),
    (9, -1, 0, 6733312, 19),
    (10, -1, 0, 79268096, 22),
    (11, -1, 2289664, 1011271936, 27),
    (11, 26, 2289664, 1011283712, 26),
]


def run(*cmd, reject=False):
    result = subprocess.run(list(map(str, cmd)), capture_output=True, text=True)
    if reject:
        if result.returncode != 1 or "invalid comparison certificate" not in result.stderr:
            raise RuntimeError(f"malformed certificate not rejected as expected: {cmd}")
        return
    if result.returncode:
        raise RuntimeError(f"{cmd}: {result.stderr}")
    print(result.stdout, end="", flush=True)
    return result.stdout.strip()


def require(value, why):
    if not value:
        raise ValueError(why)


def check(work, proof, all_orders):
    for tool in ("upper", "exact", "lower"):
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++20", "-O3",
                        "-Wall", "-Wextra", ROOT / (tool + ".cpp"), "-o", work / tool],
                       check=True)
    upper, exact, lower = (work / name for name in ("upper", "exact", "lower"))
    hints = work / "lower.bin"
    tree = work / "generated.hex"
    for n, h, cap, total, high in CASES:
        ref = ROOT / "programs" / (f"{n}.hex" if h < 0 else f"{n}h{h}.hex")
        result = run(upper, n, total, ref, h, *(["all"] if all_orders else [])).split()
        hist = dict(tuple(map(int, row.split("="))) for row in result[11:])
        require(sum(hist.values()) == factorial(n), "wrong leaf count")
        require(sum(i * k for i, k in hist.items()) == total, "wrong path length")
        require(max(hist) == high and hist[high] > 0, "wrong maximum")
        if n < 11 or h == 26:
            require(high == (factorial(n) - 1).bit_length(), "not height optimal")
        if n == 11 and not proof:
            continue
        run(exact, n, cap, h, tree, hints)
        require(tree.read_bytes() == ref.read_bytes(), "different regenerated tree")
        result = run(lower, n, total, hints, h)
        require(f"height {h} lower {total} " in result, "lower bound mismatch")
        if n == 11 and h == -1:
            require(" 27=18432,18944 states " in result, "wrong worst-leaf range")
        if n == 8:
            # Negative controls for the claims and the entire tree parser.
            for bad in ("00" + ref.read_text()[2:], ref.read_text().strip()[:-2],
                        ref.read_text() + "01"):
                tree.write_text(bad)
                run(upper, n, total, tree, h, reject=True)
            run(upper, n, total - 1, ref, h, reject=True)
            run(upper, n, total, ref, high - 1, reject=True)
            run(lower, n, total + 1, hints, h, reject=True)
            data = bytearray(hints.read_bytes())
            key = (n << (n * (n - 1) // 2)).to_bytes(16, sys.byteorder)
            offset = next(i for i in range(0, len(data), 20) if data[i:i+16] == key)
            data[offset+16:offset+20] = (257).to_bytes(4, sys.byteorder)
            hints.write_bytes(data)
            run(lower, n, total + 1, hints, h, reject=True)
            hints.write_bytes(b"")
            run(lower, n, total, hints, h, reject=True)
        hints.unlink()
        tree.unlink()
    if proof:
        difference = CASES[-1][3] - CASES[-2][3]
        require(difference == 11776, "wrong separation")
        print("Verified n=11 gap:", difference, "total,", Fraction(difference, factorial(11)), "mean")
    else:
        print("Checked witnesses through 11 and lower bounds through 10. Use --proof for both 11-key lower bounds.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--proof", action="store_true", help="also regenerate and verify both 11-key lower bounds")
    cli.add_argument("--all-orders", action="store_true", help="also run each sorter on every permutation")
    args = cli.parse_args()
    with TemporaryDirectory() as tmp:
        check(Path(tmp), args.proof, args.all_orders)
