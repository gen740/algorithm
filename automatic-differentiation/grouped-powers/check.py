"""Check the full bilinear coefficient table without relying on a tensor library."""

from math import prod
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
if (here / "subset.py").exists():
    from subset import plan, scaled
else:
    sys.path.insert(0, str(here.parents[2]))
    from algobnn.subset import plan, scaled


def exact(n, denominator, terms):
    """Test a decomposition by integer evaluation at provably separating points."""
    d = 2**n
    if type(denominator) is not int or denominator <= 0:
        raise ValueError("invalid scale")
    cap = denominator
    for p in terms:
        if len(p) != 3 or any(len(v) != d or any(type(x) is not int for x in v) for v in p):
            raise ValueError("expected three integral vectors")
        cap += prod(max(map(abs, v)) for v in p)
    # The absolute value of every error coefficient is strictly less than base.
    # Therefore the lowest erroneous coefficient cannot be cancelled modulo base.
    bits = cap.bit_length()
    out = [0] * d
    for a, b, c in terms:
        # Encode each right factor/output pair. Reuse it across left entries.
        v = sum(x << (bits * j) for j, x in enumerate(b) if x)
        w = sum(x << (bits * d * k) for k, x in enumerate(c) if x)
        block = v * w
        for i, x in enumerate(a):
            if x:
                out[i] += x * block
    for i, actual in enumerate(out):
        want = sum(denominator << (bits * (j + d * (i | j))) for j in range(d) if not i & j)
        if actual != want:
            raise ArithmeticError(f"mismatch on left input {i}")
    return d**3


def replay(n):
    den, terms = plan(n)
    count = exact(n, den, terms)
    d = 2**n
    if len(terms) != (1 if n == 0 else ((n + 5) * d) // 4):
        raise ArithmeticError("unexpected product count")

    # Independent execution on noncommuting blocks. No implicit symmetrisation.
    class Matrix(tuple):
        def __add__(self, b):
            return Matrix(x + y for x, y in zip(self, b, strict=True))

        def __rmul__(self, x):
            return Matrix(x * y for y in self)

    def multiply(a, b):
        return Matrix(
            sum(a[2 * i + k] * b[2 * k + j] for k in range(2)) for i in range(2) for j in range(2)
        )

    a = [Matrix((i + 1, 3 - i, 3 * i, 5)) for i in range(d)]
    b = [Matrix((4 * i - 1, 1, 8 - i, i * i)) for i in range(d)]
    actual_den, actual = scaled(a, b, multiply)
    want = [Matrix([0] * 4) for _ in range(d)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if not (i & j):
                want[i | j] += multiply(x, y)
    if actual_den != den or actual != [den * c for c in want]:
        raise ArithmeticError("ordered matrix product check")
    return (n, len(terms), den, count)


if __name__ == "__main__":
    print("directions\tproducts\tdenominator\tchecked")
    for n in range(int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 8):
        print(*replay(n), sep="\t", flush=True)
