"""Independent exact checks for the archived integer tensors and rational products."""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
import csv
import json
import re
import subprocess
import sys

here = Path(__file__).resolve().parent
rows = list(map(json.loads, (here / "tables.jsonl").read_text().splitlines()))


def rank(a):
    pivots = {}
    for row in a:
        v = list(map(Fraction, row))
        for j, pivot in pivots.items():
            if v[j]:
                v = [x - v[j] * y for x, y in zip(v, pivot)]
        j = next((i for i, x in enumerate(v) if x), None)
        if j is not None:
            pivots[j] = [x / v[j] for x in v]
    return len(pivots)


def verify(r, plan):
    n, m, k = r["shape"]
    coeff = Counter()
    assert type(plan["scale"]) == int and plan["scale"] > 0
    for a, b, c in plan["products"]:
        assert [len(a), len(b), len(c)] == [n, m, k]
        assert all(type(x) == int for x in a+b+c)
        for i, j, l in product(range(n), range(m), range(k)):
            coeff[i,j,l] += a[i] * b[j] * c[l]
    # Counter equality also checks unexpected nonzero and negative entries.
    assert coeff == Counter({(i,j,l): plan["scale"]*t for i,j,l,t in r["cells"]})


def slices(r):
    h = r["axis"]
    assert h in range(3)
    n,m,k = [r["shape"][(h+i)%3] for i in range(3)]
    assert rank(r["basis"]) == n == len(r["basis"])
    total = 0
    for v in r["basis"]:
        assert len(v)==n
        a = [[0]*k for _ in range(m)]
        for cell in r["cells"]:
            i,j,l = [cell[(h+q)%3] for q in range(3)]
            a[j][l] += v[i] * cell[-1]
        total += rank(a)
    assert total == r["cost"]


def bound(r):
    cert = r['minor']
    h = cert['port']
    n,m,k = [r['shape'][(h+i)%3] for i in range(3)]
    a = [[0]*(m*k) for _ in range(n)]
    for term in r['cells']:
        x,y,z = [term[(h+i)%3] for i in range(3)]
        a[x][y*k+z] = term[-1]
    assert len(cert["rows"]) == len(cert["columns"]) == rank(a) == r["cost"]
    for i,x in enumerate(cert["rows"]):
        for j in range(r["cost"]):
            assert sum(a[x][y]*cert["inverse"][l][j] for l,y in enumerate(cert["columns"])) == (
                cert["factor"] * int(i==j))


def block():
    data = json.loads((here / "nine.json").read_text())
    perms = list(permutations(range(3)))
    r = rows[272]
    assert r["shape"] == [6]*3 and rank(data["coordinates"]) == 6
    assert r["cells"] == [[i,j,perms.index(tuple(a[b[k]] for k in range(3))),1]
                          for i,a in enumerate(perms) for j,b in enumerate(perms)]
    assert all(data["composition"][i][j]==k for i,j,k,_ in r["cells"])
    assert len(data["products"]) == 9
    verify(r,data)
    # The first two coordinates are characters. The remaining four have
    # two independent rows of left forms and two columns of right forms.
    a = [[1,0,1,0,-1,-1],[0,1,0,1,-1,-1],[1,1,0,-1,0,-1],[1,1,-1,0,-1,0]]
    b = [[1,0,1,0,-1,-1],[1,-1,1,-1,0,0],[0,1,-1,-1,1,0],[-1,1,0,0,1,-1]]
    for i,j,k,_ in r["cells"]:
        w = data["coordinates"]
        assert all(t[i]*t[j]==t[k] for t in w[:2])
        for u,v in product(range(2),repeat=2):
            assert sum(a[2*u+l][i]*b[2*l+v][j] for l in range(2))==w[2+2*u+v][k]


def wrap():
    r=rows[150]
    assert r["shape"]==[3]*3 and r["base"]==4 and r["base_integer"]==5
    assert r["cells"]==[[i,j,(i+j)%3,1 if i+j<3 else -1] for i,j in product(range(3),repeat=2)]
    common=[[1,0,-1],[0,-1,-1],[1,-1,-2]]
    for s,a,c in [(3,common+[[1,-1,1]],[[3,3,0],[0,3,3],[-1,-2,-1],[1,-1,1]]),
                  (1,common+[[1,-1,-1],[0,0,1]],[[1,1,0],[0,1,1],[-1,0,-1],[1,-1,1],[2,-2,2]])]:
        verify(r,dict(scale=s,products=list(zip(a,a,c))))


def index(rows):
    lines = ["# 89 improvements from low-rank bases", "",
             "[Comparison](README.md) · [Tables](tables.jsonl) · [Proofs](../../lean/Proofs/SliceData.lean)", "",
             "IDs index the data. Shapes give the left, right and output lengths. The scale is the factor returned by the integer plan and may exceed the minimum. "
             "A matching number of independent rows certifies optimality. "
             "The later analyses of [19](../../convolution/punctured-xor/README.md) and [272](permutations.md) are separate.", "",
             "| ID | Problem | Shape | Previous best | New basis | Scale | Minimum |",
             "|---:|---|---|---:|---:|---:|---|"]
    for r in rows:
        if "products" in r:
            label = "proved" if r['minor'] else "open"
            shape = "×".join(map(str,r["shape"]))
            lines.append(f"| {r['index']} | {r['topic']} | {shape} | {r['base']} | {r['cost']} | {r['scale']} | {label} |")
    return "\n".join(lines)+"\n"


def run():
    assert len(rows)==len({r["id"] for r in rows})==281
    with (here / "baseline.tsv").open() as f:
        logs=list(csv.DictReader(f,delimiter="\t"))
    assert len(logs)==len(rows)
    for i,(r,z) in enumerate(zip(rows,logs)):
        assert i==r["index"]==int(z["index"])
        prices=[]
        for seed in ("3201","3202","3203"):
            cells=z[seed].split()
            assert len(cells)==33
            prices.extend(tuple(map(int,x.split("/"))) for x in cells)
        assert r["base"]==min(p for p,_ in prices)
        assert r["base_integer"]==min(p for p,d in prices if d==1)
        assert len({tuple(c[:3]) for c in r["cells"]})==len(r["cells"])
        assert all(all(0<=x<n for x,n in zip(c,r['shape'])) for c in r['cells'])
        slices(r)
        assert ("products" in r)==(r["cost"]<r["base"])
        if "products" in r:
            assert len(r["products"])==r["cost"]
            verify(r,r)
            if r["minor"]:
                bound(r)
        if "interval" in r:
            a=r["interval"]
            S=a["order"]
            assert r["cells"]==[[i,j,S.index(x^y),1] for i,x in enumerate(S)
                               for j,y in enumerate(S) if x^y in S]
            assert a["scale"]==1
            verify(r,a)
    hits=[r for r in rows if "products" in r]
    assert (len(hits),len({r["topic"] for r in hits}),sum(bool(r["minor"]) for r in hits))==(89,35,28)
    assert sum(r["base"] for r in rows)==3584
    assert sum(min(r["cost"],r["base"]) for r in rows)==3072
    sub=[r for r in rows if "interval" in r]
    assert [r["index"] for r in sub]==list(range(18,24))
    assert sum(len(r['interval']['products']) for r in sub)==121
    assert sum(r['base'] for r in sub)==162
    assert sum(r["scale"]==1 for r in hits)==43
    assert sum(r["base_integer"] for r in sub)==220
    assert index(rows)==(here/"results.md").read_text()
    assert rows[19]["interval"]["order"]==list(range(7))
    costs = [min(t['cost'],t['base']) for t in rows]
    for t in sub:
        i=t['index']
        costs[i]=min(costs[i],len(t['interval']['products']))
    costs[19],costs[272]=8,9
    assert sum(costs)==3055 and sum(n<t['base'] for n,t in zip(costs,rows))==90
    block()
    wrap()
    subprocess.run([sys.executable,"-E","-B","-S",str(here/"render.py"),"--check"],check=True)
    # Supplemental interval witnesses can fall outside the 89 earlier hits.
    proofs = here.parents[1] / "lean/Proofs"
    source = "\n".join((proofs/name).read_text() for name in ("SliceData.lean","SliceExtra.lean"))
    for tag,expected in [("intervalOk",sub),("pOk",hits),("minimum",[r for r in hits if r["minor"]])]:
        ids = re.findall(r"^theorem "+tag+r"([0-9]+) :",source,re.M)
        assert sorted(map(int,ids)) == [r["index"] for r in expected]
    print("281 tensors, 89 improvements, 28 matching minors, 6 integer alternatives, S3 and wrap OK")


if __name__=="__main__":
    run()
