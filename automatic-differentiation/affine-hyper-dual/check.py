from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "benchmarks"))
from products import Q, affine, verify

for x, y in ((1, 1), (Q(2), Q(1, 8)), (Q(-3), Q(4, 7))):
    verify(lambda mm: lambda a, b: affine(a, b, mm, sx=Q(x), sy=Q(y)),
           3, 3, 4, 5, lambda i, j, k: i & j == 0 and i | j == k)
