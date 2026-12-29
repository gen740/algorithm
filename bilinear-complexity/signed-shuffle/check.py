"""Exact checks of the schedules and the finite linear algebra in the note.
SPDX-License-Identifier: Apache-2.0
"""
from itertools import combinations, product
from math import comb
from shuffle import (Echelon, accumulate, axes, bump, defect, evaluate, exterior,
                     outer, perturbations, plan, unit)


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def reference(n, signed):
    # Independent input-first recursion, including collisions of equal letters.
    words = list(product(range(n), repeat=2))
    rows = [{} for _ in range(n**4)]
    for i, x in enumerate(words):
        for j, y in enumerate(words):
            def go(u, v, prefix, sign):
                if not u and not v:
                    row = rows[prefix]
                    key = i*n*n+j
                    row[key] = row.get(key, 0) + sign
                if u:
                    go(u[1:], v, n*prefix+u[0], sign)
                if v:
                    go(u, v[1:], n*prefix+v[0], -sign if signed and len(u)%2 else sign)
            go(x, y, 0, 1)
    return [{p:v for p,v in r.items() if v} for r in rows]


def dim(rows):
    space = Echelon()
    for row in rows:
        space.insert(row)
    return len(space.rows)


def cross(x, y):
    z = outer(x, y)
    accumulate(z, outer(y, x))
    return z


def wedge(k, f):
    a,b,c,d = f
    w = cross(k[a,b], k[c,d])
    accumulate(w, cross(k[a,c], k[b,d]), -1)
    accumulate(w, cross(k[a,d], k[b,c]))
    return w


def count(n):
    return n*n*(5*n*n+7)//12


def check_schedule(n, sign, r):
    ref = reference(n, sign)
    require(dim(ref) == count(n), "flattening")
    forms, mapping = plan(n, sign)
    require(len(forms) == r and len(mapping) == len(ref), "schedule length")
    squares = [outer(a,a) for a in forms]
    for h, row in enumerate(mapping):
        recovered = {}
        for i, w in row.items():
            accumulate(recovered, squares[i], w)
        require(recovered == ref[h], ("reconstruction", n, sign, h))
    a = [2*i-3 for i in range(n*n)]
    b = [3-i*i for i in range(n*n)]
    direct = [sum(x*a[t//len(a)]*b[t%len(b)] for t,x in row.items()) for row in ref]
    require(evaluate((forms, mapping), a, b) == direct, "evaluation")
    # Confirm that a perturbation of an active output coefficient is visible.
    j = next(i for i,row in enumerate(mapping) if row)
    l = next(iter(mapping[j]))
    mapping[j][l] += 1
    test = {}
    for i,w in mapping[j].items():
        accumulate(test, squares[i], w)
    require(test != ref[j], "mutation not detected")
    return ref


def check_limit(n, ref):
    # Compare the coefficient space with the limiting readouts.
    s, k = axes(n)
    rows = list(perturbations(n))
    require(len(rows) == count(n), "border length")
    top = len(s)*(len(s)+1)//2
    span = [outer(a,a) for a,_ in rows[:top]]
    centers = {e: [] for e in k}
    start = top
    for f in combinations(range(n), 4):
        seven = rows[start:start+7]
        require(len({a for a,b in seven}) == 1, "unequal centers")
        first, second = {}, {}
        for (a,b),(_,sign) in zip(seven, defect(k, f)):
            accumulate(first, cross(a,b), sign)
            accumulate(second, outer(b,b), sign)
        require(not first, "uncancelled linear term")
        require(second == {j:8*x for j,x in wedge(k,f).items()}, "wrong wedge")
        span.append(second)
        support = list(combinations(f, 2))
        local = [dict(enumerate(b)) for a,b in seven[:6]]
        require(dim(local) == dim(local + [dict(enumerate(k[e])) for e in support]) == 6,
                "wrong local edge basis")
        for e in support:
            centers[e].append(dict(enumerate(seven[0][0])))
        start += 7
    by_form = {b:e for e,b in k.items()}
    for a,b in rows[start:]:
        centers[by_form[b]].append(dict(enumerate(a)))
    top_basis = [dict(enumerate(a)) for a in s]
    for e,cs in centers.items():
        require(len(cs) == dim(cs) == dim(cs+top_basis) == len(s), "center basis")
        span.extend(cross(a,k[e]) for a in s)
    require(dim(span) == dim(span+ref) == len(span) == len(rows), "limit span")


def check_exterior(n, strategy, want):
    edges = list(combinations(range(n), 2))
    k = {e:unit(len(edges),i) for i,e in enumerate(edges)}
    forms = list(exterior(n, k, strategy))
    require(len(forms) == want and dim(dict(enumerate(a)) for a in forms) == len(k),
            "skew directions")
    space = Echelon()
    for a in forms:
        space.insert(outer(a,a))
    for f in combinations(range(n), 4):
        space.solve(wedge(k, f))


def triangles():
    edges = list(combinations(range(5), 2))
    k = {e:unit(10,i) for i,e in enumerate(edges)}
    for m in range(5):
        out = {}
        for e in edges:
            i,j,l = sorted(set(range(5)).difference(e))
            q = [x-y+z for x,y,z in zip(k[i,j], k[i,l], k[j,l])]
            accumulate(out, cross(k[e],q), (-1)**(sum(e)-1+int(m in e)))
        w = wedge(k, sorted(set(range(5)).difference({m})))
        require(out == {i:2*(-1)**m*x for i,x in w.items()}, "triangle readout")


def koszul():
    # Sum_i (e_i wedge -) tensor (e_i wedge -), bidegree (2,2) to (3,3).
    pairs = list(combinations(range(5),2))
    triples = list(combinations(range(5),3))
    def insert(i, p):
        return triples.index(tuple(sorted((i,)+p))), (-1)**sum(j<i for j in p)
    columns = []
    for p,q in product(pairs,repeat=2):
        col = {}
        for i in range(5):
            if i not in p and i not in q:
                j,a = insert(i,p)
                h,b = insert(i,q)
                bump(col,10*j+h,a*b)
        columns.append(col)
    require(dim(columns) == 100, "Koszul matrix not invertible")


if __name__ == "__main__":
    for n, r in enumerate((1,10,42,121,290,606), 1):
        check_schedule(n, False, count(n))
        ref = check_schedule(n, True, r)
        check_limit(n, ref)
        print(f"n={n}  unsigned={count(n)}  signed={r}  limit={count(n)}  coefficients/sign={n**8}")
    triangles()
    koszul()
    print("Koszul rank 100/100")
    for n in range(4,10):
        check_exterior(n, "pairs", comb(n,2)+3*comb(n,4))
        check_exterior(n, "shared", comb(n,2)+2*comb(n,3)+comb(n,4))
    print("Both general exterior schedules checked for n=4..9")
