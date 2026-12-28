"""Reconstruct bilinear plans from the coefficient tables, with original port order."""
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path

TABLES = Path(__file__).resolve().parents[2] / 'bilinear-complexity/slice-bases/tables.jsonl'
IDS = (1,2,3,4,5,34,35,36,37,38,132,133,136,137)


def select(basis, row):
    row = list(map(F, row))
    for i, r in basis.items():
        if row[i]:
            row = [a-row[i]*b for a,b in zip(row,r)]
    for i, x in enumerate(row):
        if x:
            basis[i] = [a/x for a in row]
            return True
    return False


def plan(table):
    flip = table["topic"] == "subsets-delete"
    n, m, l = table["shape"]
    assert n == m == l
    cells = {(c,b,a) if flip else (a,b,c): t for a,b,c,t in table["cells"]}
    top = {c for i,j,c in cells if i*j}
    vertices = sorted(set(range(1,n))-top)
    edges = [(i,j,c) for i,j,c in cells if i*j and i<=j]
    assert all(t == 1 for t in cells.values())
    assert set(cells) == ({(i,0,i) for i in range(n)} | {(0,i,i) for i in range(n)}
                          | set(edges) | {(j,i,c) for i,j,c in edges})
    assert len(top) == len(edges) and all(i in vertices and j in vertices for i,j,c in edges)
    linear, columns, factors = {}, {}, []

    def v(*indices):
        return [indices.count(i) - (indices.count(-i) if i else 0) for i in range(n)]

    def mul(x,y):
        if select(columns,[i*j for i in x for j in y]):
            factors.append((x,y))

    def point(*w):
        mul(v(*w),v(*w))
        if select(linear,v(*w)):
            mul(v(0,*w),v(0,*w))

    mul(v(0),v(0))
    for i,j,c in edges:
        mul(v(c),v(0))
        mul(v(0),v(c))
    if 2*len(edges) == len(vertices)*(len(vertices)-1) and all(i != j for i,j,_ in edges):
        for signs in product([-1,1],repeat=len(vertices)):
            w = v(0,*(s*i for s,i in zip(signs,vertices)))
            mul(w,w)
    else:
        for i,j,_ in edges:
            if i == j:
                point(i)
            else:
                point(i,j)
                point(i,-j)
        for i in vertices:
            if not any(i in (x,y) for x,y,_ in edges):
                point(i)

    # Solve for every output with the same elimination. Pivot columns are
    # the chosen products. Check consistency also on all unused rows.
    q = len(factors)
    rows = [list(map(F,[a[i]*b[j] for a,b in factors]+[cells.get((i,j,k),0) for k in range(n)]))
            for i,j in product(range(n),repeat=2)]
    for p in range(q):
        r = next(i for i in range(p,n*n) if rows[i][p])
        rows[r], rows[p] = rows[p], rows[r]
        rows[p] = [t/rows[p][p] for t in rows[p]]
        for i in range(n*n):
            if i != p and rows[i][p]:
                rows[i] = [a-rows[i][p]*b for a,b in zip(rows[i],rows[p])]
    assert not any(any(row) for row in rows[q:])
    for (a,b),row in zip(factors,rows):
        c = row[q:]
        yield (c,b,a) if flip else (a,b,c)


def studies():
    for line in TABLES.read_text().splitlines():
        t = json.loads(line)
        if t["index"] in IDS:
            yield t, list(plan(t))
