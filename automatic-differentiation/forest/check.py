from itertools import product
from pathlib import Path
import sys
import csv

sys.path.insert(0, str(Path(__file__).resolve().parent))
from forest import studies, IDS

with Path(__file__).with_name("comparison.tsv").open() as f:
    records = {int(r["index"]):r for r in csv.DictReader(f,delimiter="\t")}
assert tuple(records) == IDS
old = new = checked = 0
for t, terms in studies():
    n = t["shape"][0]
    r = records.pop(t["index"])
    assert t["id"] == r["id"] and len(terms) == int(r["new"]) < int(r["best"])
    table = {(x,y,z):c for x,y,z,c in t["cells"]}
    for i,j,k in product(range(n),repeat=3):
        assert sum(a[i]*b[j]*c[k] for a,b,c in terms) == table.get((i,j,k),0)
        checked += 1
    old += int(r["best"])
    new += len(terms)
assert not records and (old,new,checked) == (235,188,4661)
print("14 tables:",old,"->",new,"products,",checked,"coefficients")
