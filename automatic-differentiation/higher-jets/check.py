"""Independent ordered-coefficient check of the Hessian and higher-order constructions. Python 3.10+."""
from fractions import Fraction
from math import comb, prod
from itertools import combinations_with_replacement
from collections import Counter
from itertools import combinations, product


def subsets(xs):
    for n in range(len(xs)+1):
        yield from combinations(xs,n)


def compute(d, pairs, left, right, a, b):
    # Return 4 times all requested Taylor coefficients.
    used = 0
    def mm(x, y):
        nonlocal used
        used += 1
        return x*y

    firsts = range(d)
    p = mm(a[()], b[()])
    out = {(): 4*p}
    sq = {i: mm(a[i,], b[i,]) for i in firsts if (i,i) in pairs}
    for i in sq:
        out[i,i] = 4*sq[i]
    if len(sq) == d:
        for i in firsts:
            out[i,] = 4*(mm(a[()]+a[i,], b[()]+b[i,])-p-sq[i])
        for i,j in pairs:
            if i < j:
                out[i,j] = 4*(mm(a[i,]+a[j,], b[i,]+b[j,])-sq[i]-sq[j])
    else:
        assert all(e in pairs for e in combinations(firsts,2))
        def signed(row, flips):
            return row[()] + sum((-1 if i in flips else 1)*row[i,] for i in firsts)
        def sample(*S):
            return mm(signed(a,S), signed(b,S))
        t = sample()
        u = [sample(i) for i in firsts]
        for i in firsts:
            out[i,] = 2*(t-u[i])
        for i,j in combinations(firsts,2):
            w = t-u[i]-u[j]+sample(i,j)
            out[i,j] = w
            out[i,] -= w
            out[j,] -= w
    for e in left:
        out[e] += 4*mm(a[e],b[()])
    for e in right:
        out[e] += 4*mm(a[()],b[e])
    assert used == 1+d+len(pairs)+(len(sq)<d)+len(left)+len(right)
    return out


def check(d, pairs, left, right):
    base = [()]+[(i,) for i in range(d)]
    for a,b in product(base+list(left), base+list(right)):
        result = compute(d,pairs,left,right,Counter([a]),Counter([b]))
        assert set(result)==set(base)|set(pairs)
        for k,v in result.items():
            assert v==4*(tuple(sorted(a+b))==k), (d,pairs,left,right,a,b,k,v)
    return (len(base)+len(left))*(len(base)+len(right))*(len(base)+len(pairs))


cases = count = 0
for d in (1,2,3,4,8):
    diag = tuple((i,i) for i in range(d))
    off = tuple(combinations(range(d),2))
    shapes = {diag+off, off, diag, diag[:-1]+off, diag+off[::2]}
    if d <= 3:
        shapes.update(diag+s for s in subsets(off))
        shapes.update(s+off for s in subsets(diag))
    for pairs in shapes:
        masks = list(subsets(pairs)) if d <= 2 else [(), pairs, pairs[::2], pairs[1::2]]
        for L,R in product(set(masks),repeat=2):
            count += check(d,pairs,L,R)
            cases += 1
print(cases, "cases,", count, "coefficients")


def indices(d, h):
    return [x for j in range(h+1) for x in combinations_with_replacement(range(1,d+1),j)]


def label(x, h):
    primes = (2,3,5,7,11)
    return primes[0]**(h-len(x)) * prod(primes[i] for i in x)


def reconstruction(nodes, j):
    """Coefficients of the polynomial taking 1 at node j and 0 elsewhere."""
    row = [1]
    denom = 1
    for i,w in enumerate(nodes):
        if j == i:
            continue
        row = [x-w*y for x,y in zip([0]+row,row+[0])]
        denom *= nodes[j]-w
    return [Fraction(x,denom) for x in row]


def verify_degree(d,m,n):
    k = m+n
    X,Y,Z = indices(d,m),indices(d,n),indices(d,k)
    nodes = [label(z,k) for z in Z]
    assert len(set(nodes)) == len(Z) == comb(d+k,k)
    # Check every column of the inverse once, then reuse its action by label.
    rows = [reconstruction(nodes,j) for j in range(len(Z))]
    image = {}
    for z,w in zip(Z,nodes):
        values = [w**i for i in range(len(Z))]
        image[w] = [sum(v*c for v,c in zip(values,row)) for row in rows]
        assert image[w] == [int(z == u) for u in Z]
    high = [u for u in Z if len(u)==k]
    total = 0
    for L,R in [([],[]),([],high),(high,high),(high[::2],high[1::2])]:
        # Distinguish absent products from a zero label raised to power zero.
        seen = set()
        for a,b in product(X+L,Y+R):
            if a in X and b in Y:
                got = image[label(a,m)*label(b,n)]
                if a and b:
                    seen.add(tuple(sorted(a+b)))
            else:
                got = [int(a in L and a == u and not b) +
                       int(b in R and b == u and not a) for u in Z]
            assert got == [int(tuple(sorted(a+b)) == u) for u in Z]
            total += len(Z)
        assert set(L+R) <= seen
    return total


sizes = [(1,1,1),(1,1,6),(2,1,2),(2,2,2),(2,2,3),(3,1,2),(3,2,1),(4,1,1)]
print(4*len(sizes),"higher-order cases,",sum(verify_degree(*s) for s in sizes),"coefficients")
