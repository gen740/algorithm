"""Three specializations of the same pair of four-component inputs."""
import csv
import sys
from pathlib import Path

from measure import benchmark, hd, mm

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"bilinear-complexity/shared-square"))
from family import eight, nine, evaluate


def separate(a, b):
    def split(v, d):
        x, y, z, w = v
        return (x+d*w, y+z), (x-d*w, y-z)

    def multiply(d):
        def pair(u, v):
            x, y = u
            z, w = v
            if d == 1:
                p, q = mm(x+y, z+w), mm(x-y, z-w)
                return (p+q)*.5, (p-q)*.5
            p, q = mm(x, z), mm(y, w)
            return p-q, mm(x+y, z+w)-p-q

        (x, y), (u, v) = [pair(l, r) for l, r in zip(split(a, d), split(b, d))]
        return (x+u)*.5, (y+v)*.5, (y-v)*.5, (x-u)*(.5*d)

    return multiply(-1) + hd.seven(*a, *b) + multiply(1)


def reuse(fn):
    def run(a, b):
        c = fn(a, b, mm)
        return tuple(v for d in (-1, 0, 1) for v in evaluate(c, d))
    return run


if __name__ == "__main__":
    methods = {"separate17": separate, "grid9": reuse(nine), "rational8": reuse(eight)}
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('case size seed rep order method ns error'.split())
    for n in (0, 256, 512, 768):
        for seed in (477, 1038, 1995):
            benchmark(writer, "same_inputs", (4,), (4,), methods, n, seed, 3 if n else 0)
