from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "benchmarks"))
from products import cubic, schedule, verify

for n in (4, 7):
    verify(lambda mm: schedule(cubic(), mm, outputs=n), 4, 4, n, 7,
           lambda i, j, k: i+j == k)
