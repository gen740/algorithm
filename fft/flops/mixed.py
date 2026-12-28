"""Rebuild mixed Walsh FFTs, compare policies and verify local identities."""
import argparse
import csv
from pathlib import Path

import check_fft
import check_real
from real_circuit import dct_plan
from scale_dft import count
from width_control import width_policy


def run():
    yield ("n", "width8", "call8", "width48", "call48", "adds", "scales",
           "real8", "real48", "unitary_dct2_8", "unitary_dct2_48")
    complex_seen, real_seen = set(), set()
    for m in range(3, 15):
        n = 1 << m
        width = width_policy(n)[0]
        old = count(n)[0]
        mixed_width = width_policy(n, mixed=True)[0]
        _, _, _, cost, adds, scales, *_ = check_fft.run(n, complex_seen, "mixed")
        real = check_real.run(n, real_seen, "mixed")
        assert cost <= min(old, mixed_width) and mixed_width <= width
        assert cost == adds + scales and real[2] == cost // 2 - n + 2
        yield (n, width, old, mixed_width, cost, adds, scales,
               old // 2 - n + 2, real[2], dct_plan(n, "move")[1], real[6])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    path = Path(__file__).with_suffix(".tsv")
    rows = []
    for row in run():
        print(*row, flush=True)
        rows.append(list(map(str, row)))
    if args.save:
        with path.open("w", newline="") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerows(rows)
    else:
        assert rows == list(csv.reader(path.read_text().splitlines(), delimiter="\t"))
