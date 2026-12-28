from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "benchmarks"))
from products import multicomplex, schedule, verify

for h in range(1, 6):
    for repeat in (False, True) if h <= 3 else (False,):
        n = 2**h
        count = 3**h if repeat else 3*n//2
        verify(lambda mm: schedule(multicomplex(h, repeat), mm), n, n, n, count,
               lambda i, j, k: (-1)**((i & j).bit_count()) if i ^ j == k else 0)
