from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "benchmarks"))
from products import Q, affine, schedule, verify, windows

verify(lambda mm: schedule(windows(), mm), 4, 7, 4, 7, lambda i, j, k: j == i+k)


class Vector(tuple):
    def __add__(self, other):
        return Vector(x+y for x, y in zip(self, other))

    def __sub__(self, other):
        return Vector(x-y for x, y in zip(self, other))

    def __mul__(self, weight):
        return Vector(x*weight for x in self)


def composed(mm):
    def run(a, b):
        # Flattening order is (position, derivative). The exact vector mix
        # implements the same batching as the dense kernel.
        def mix(x, u, y, v):
            return Vector(s*u+t*v for s, t in zip(x, y))

        def window(x, y):
            return Vector(affine(x, y, mm))
        op = schedule(windows(), window, mix, cast=Q)
        rows = op([Vector(a[i:i+3]) for i in range(0, 12, 3)],
                  [Vector(b[j:j+3]) for j in range(0, 21, 3)])
        return [x for row in rows for x in row]
    return run


def coeff(i, j, k):
    tap, x = divmod(i, 3)
    pos, y = divmod(j, 3)
    out, z = divmod(k, 4)
    return pos == tap+out and x & y == 0 and x | y == z


verify(composed, 12, 21, 16, 35, coeff)
