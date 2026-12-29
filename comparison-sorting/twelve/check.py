# SPDX-License-Identifier: Apache-2.0
"""Run the two different parts of the twelve-key computation."""

import argparse
from math import factorial
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
N = factorial(12)
TOTAL = 13_852_146_688
RANGES = ("27=237568,269312 28=75751424,75888640 29=365411328,365611008 "
          "30=37349376,37464064 31=0,20480")
HISTS = {
    "12": (256000, 75810816, 365519872, 37406720, 8192),
    "12early": (269312, 75761664, 365570048, 37400576),
    "12late": (237568, 75878400, 365452288, 37412864, 20480),
    "12h30": (256000, 75814912, 365503488, 37427200),
}


def require(ok, error):
    if not ok:
        raise ValueError(error)


def run(*args, code=0, reject=False):
    p = subprocess.run(list(map(str, args)), capture_output=True, text=True)
    if reject:
        require(p.returncode == 1 and "invalid comparison certificate" in p.stderr,
                "failure to reject malformed input")
        return
    require(p.returncode == code, f"{args}: {p.stderr}")
    print(p.stdout, end="", flush=True)
    return p.stdout


def check(work, args):
    run(sys.executable, "-EBS", ROOT / "spectrum.py")
    upper, exact, lower = [work / n for n in ("upper", "exact", "lower")]
    for exe in (upper, exact, lower):
        run(os.environ.get("CXX", "c++"), "-std=c++20", "-O3", "-Wall", "-Wextra",
            ROOT / (exe.name + ".cpp"), "-o", exe)
    for name, expected in HISTS.items():
        ref = ROOT / "programs" / (name + ".hex")
        limit = 30 if name == "12h30" else -1
        data = run(upper, 12, TOTAL, ref, limit, *(["all"] if args.all_orders else []))
        table = dict(tuple(map(int, pair.split("="))) for pair in data.split()[11:])
        require(table == dict(enumerate(expected, 27)), "histogram mismatch")
        require(sum(table.values()) == N and sum(k*v for k, v in table.items()) == TOTAL,
                "leaf or cost mismatch")
        require(sum(v << (31-k) for k, v in table.items()) == 1 << 31, "Kraft equality")
    bad = work / "bad.hex"
    tree = work / "generated.hex"
    hints = work / "table.bin"
    witness = ROOT / "programs/12early.hex"
    bad.write_text("00" + witness.read_text()[2:])
    run(upper, 12, TOTAL, bad, -1, reject=True)
    run(upper, 12, TOTAL-1, witness, -1, reject=True)
    # The height-29 impossibility is much smaller than the mean lower bound.
    limit = 29*N
    run(exact, 12, limit - (30*N - (1 << 29)), 29, tree, hints, code=1)
    run(lower, 12, limit + 1, hints, 29)
    hints.write_bytes(b"")
    run(lower, 12, TOTAL, hints, -1, reject=True)
    if not (args.proof or args.hints):
        print("Constructive spectrum and height checked. Use --proof for optimality and exclusions.")
        return
    if args.hints:
        hints = args.hints
    else:
        run(exact, 12, 32_479_232, -1, tree, hints)
        run(upper, 12, TOTAL, tree, -1)
    report = run(lower, 12, TOTAL, hints, -1)
    require(f"height -1 lower {TOTAL} " in report, "wrong lower bound")
    require("attains_min27_plus_one 0\n" in report, "missing exclusion")
    require("ranges " + RANGES + " states " in report, "wrong depth ranges")
    print("Confirmed optimum and all 325090304 histograms.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--proof", action="store_true", help="regenerate and verify the big table")
    mode.add_argument("--hints", type=Path, help="verify an existing unrestricted 12-key table")
    parser.add_argument("--all-orders", action="store_true", help="also replay every permutation")
    with TemporaryDirectory() as tmp:
        check(Path(tmp), parser.parse_args())
