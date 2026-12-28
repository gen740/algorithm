"""Check the three whole circuits and the two deletion-only lower bounds."""
import json
from pathlib import Path
import sys
from necessity import verify_weights

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from rup import require, verify


for n, size, depth, rows in [(35, 226, 15, 0), (36, 240, 15, 239), (49, 374, 18, 374)]:
    stem = f"Sort_{n}_{size}_{depth}"
    data = json.loads((ROOT / (stem + ".json")).read_text())
    require((data["N"], data["L"], data["D"]) == (n, size, depth), "metadata")
    gates = data["nw"]
    verify(n, size, depth, gates, ROOT / "proofs" / (stem + ".lrat.gz"))
    if rows:
        path = ROOT / "proofs" / (stem + ".dual.gz")
        result = verify_weights(n, gates, path)
        require(result == (size, rows), "incomplete deletion certificate")
        print(f"All {size} contacts forced by {rows} weight assignments")
