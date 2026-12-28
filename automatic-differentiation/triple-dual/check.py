from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "benchmarks"))
from products import triple, verify

verify(lambda mm: lambda a, b: triple(a, b, mm), 8, 8, 8, 16,
       lambda i, j, k: i & j == 0 and i | j == k)
