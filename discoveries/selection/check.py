"""Check the complete top-six cut and parallel depth, with no external packages."""
import json
from pathlib import Path


def check(gates):
    if len(gates) != 33:
        raise ValueError("wrong comparator count")
    depth = [0] * 14
    for i, j in gates:
        if not 0 <= i < j < 14:
            raise ValueError("invalid wires")
        depth[i] = depth[j] = 1 + max(depth[i], depth[j])
    if max(depth) != 16:
        raise ValueError("wrong depth")
    for mask in range(1 << 14):
        a = [(mask >> i) & 1 for i in range(14)]
        for i, j in gates:
            a[i], a[j] = a[i] & a[j], a[i] | a[j]
        if sum(a[8:]) != min(mask.bit_count(), 6):
            raise ValueError(f"cut violated for {mask:014b}")
    print("14 inputs, 33 comparators, depth 16, 16384 inputs checked")


if __name__ == "__main__":
    net = json.loads(Path(__file__).with_name("Select_14_6_33_16.json").read_text())
    if [net[k] for k in ("N", "t", "L", "D")] != [14, 6, 33, 16]:
        raise ValueError("wrong specification")
    check(net["nw"])
