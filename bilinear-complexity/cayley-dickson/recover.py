"""Recover a repeated signed product from independently relabelled ports."""
from collections import Counter, namedtuple
from itertools import combinations, product
from random import Random
from fractions import Fraction as Q
from functools import lru_cache

from coefficients import double
from characters import decompose


Map = namedtuple("Map", "shape cells")


def label(t, anchored=False):
    """Try to align the support to the addition table of a binary vector space."""
    n = t.shape[0]
    if n < 2 or t.shape != (n, n, n) or n & (n-1) or len(t.cells) != n*n:
        return
    data = {(i, j): (k, v) for i, j, k, v in t.cells}
    if len(data) != n*n or any(abs(v) != 1 for k, v in data.values()):
        return
    ids = range(n)
    row = [i for i in ids if all(data[i, j][1] == 1 for j in ids)]
    col = [j for j in ids if all(data[i, j][1] == 1 for i in ids)]
    if not anchored:
        row, col = [0], [0]
    if len(row) != 1 or len(col) != 1:
        return
    a = {data[i, col[0]][0]: i for i in ids}
    b = {data[row[0], j][0]: j for j in ids}
    if min(len(a), len(b)) != n:
        return
    out = [data[row[0], col[0]][0]]
    for j in ids:
        if j not in out:
            out += [data[a[i], b[j]][0] for i in out]
            if len(out) > n:
                return
    signs = tuple(tuple(data[a[i], b[j]][1] for j in out) for i in out)
    if len(out) != n or len(set(out)) != n:
        return
    if any(data[a[out[i]], b[out[j]]][0] != out[i ^ j] for i in ids for j in ids):
        return
    return signs, (tuple(a[i] for i in out), tuple(b[i] for i in out), tuple(out))


def pattern(s, h, a, b, gauge):
    # Sign of the block relative to its (0,0) entry, including optional
    # changes of basis g[a+u] = s[a,u] for a in K, u in H.
    if gauge:
        return bytes((s[a ^ u][b ^ v]*s[a][b]*s[a][u]*s[b][v]*s[a ^ b][u ^ v] < 0)
                     for u in h for v in h)
    return bytes((s[a ^ u][b ^ v] != s[a][b]) for u in h for v in h)


def profiles(s):
    ids = range(len(s))
    result = {}
    for v in range(1, len(s)):
        rows = {bytes(s[a][b]*s[a ^ b][v] != s[b][v]*s[a][b ^ v] for b in ids)
                for a in ids}
        result[v] = (len({abs(len(s) - 2*row.count(1)) for row in rows}), len(rows))
    return result


def valid(v):
    return len(v) > 1 and (len(v) & (len(v)-1)) == 0 and all(
        i ^ j in v for i in v for j in v)


def prefixes(values, remaining, index):
    for bound in sorted({values[i][index] for i in remaining}):
        v = {0, *(i for i in remaining if values[i][index] <= bound)}
        if valid(v):
            yield v


def proposals(s, values):
    # Enumerate both orders, learning neither thresholds nor a target size.
    seen = set()
    for i, j in product((0, 1), repeat=2):
        for u in prefixes(values, set(values), i):
            for w in prefixes(values, set(values)-u, j):
                if len(u)*len(w) != len(s):
                    continue
                h, k = tuple(sorted(u)), tuple(sorted(w))
                if (h, k) in seen:
                    continue
                seen.add((h, k))
                sizes = Counter(pattern(s, h, a, b, True) for a in k for b in k)
                hist = tuple(sorted(sizes.values(), reverse=True))
                bits = len(h)**2*len(hist) + len(k)**2*(1+(len(hist)-1).bit_length())
                yield bits, hist, h, k


def sample(level, seed, mode):
    table = {(0, 0): (1, 0)}
    for _ in range(level):
        table = double(table)
    n = 1 << level
    rng = Random(seed)
    ports = [rng.sample(range(n), n) if seed else tuple(range(n)) for _ in range(3)]
    if mode == 'independent':
        a,b,c = [[rng.choice((-1,1)) for _ in range(n)] for _ in ports]
        table = {(i,j): (a[i]*b[j]*c[k]*v,k) for (i,j),(v,k) in table.items()}
    if mode == 'sign':
        scale = [1] + [rng.choice((-1, 1)) for _ in range(1, n)]
        table = {(i, j): (scale[i]*scale[j]*scale[k]*v, k) for (i, j), (v, k) in table.items()}
    if mode == 'shuffle':
        # Keep the anchor signatures. Shuffle only the interior signs.
        positions = list(product(range(1, n), repeat=2))
        signs = [table[z][0] for z in positions]
        rng.shuffle(signs)
        for z, v in zip(positions, signs):
            table[z] = v, table[z][1]
    cells = tuple(sorted((ports[0][i], ports[1][j], ports[2][k], value)
                         for (i, j), (value, k) in table.items()))
    return Map((n,)*3, cells)


def origins(s):
    """Try every pair of origins. Use diagonal and alternating signs to prune."""
    n = len(s)
    for a,b in product(range(n),repeat=2):
        def norm(i,j):
            return s[a^i][b^j]*s[a^i][b]*s[a][b^j]*s[a][b]
        if any(norm(i,i) != -1 for i in range(1,n)):
            continue
        if any(norm(i,j) == norm(j,i) for i,j in combinations(range(1,n),2)):
            continue
        if any(norm(i,j) != norm(j,i^j) for i in range(1,n)
               for j in range(1,n) if i!=j):
            continue
        yield a,b,tuple(tuple(norm(i,j) for j in range(n)) for i in range(n))


def reduce_vector(vector, basis):
    v = list(map(Q,vector))
    for pivot, row in sorted(basis.items()):
        if v[pivot]:
            v = [x-v[pivot]*y for x,y in zip(v,row)]
    return tuple(v)


def echelon(rows):
    table = {}
    width = len(rows)
    for i, row in enumerate(rows):
        v = reduce_vector((*row, *(int(i==j) for j in range(width))), table)
        pivot = next((j for j,x in enumerate(v[:len(row)]) if x), None)
        if pivot is not None:
            table[pivot] = tuple(x/v[pivot] for x in v)
    return table


@lru_cache(None)
def local(h, signs):
    """Fit symmetric ternary products using two directions beyond the outputs."""
    d = len(h)
    goals = [tuple((1-2*neg) if u^v == w else 0
                   for (u,v), neg in zip(product(h,repeat=2),signs,strict=True)) for w in h]
    base = echelon(goals)
    groups = {}
    # Bound the dictionary, even when a proposed block is much wider.
    from itertools import islice
    vectors = islice((v for v in product((0,1,-1),repeat=d)
                       if next((x for x in v if x),0)==1),40)
    for v in vectors:
        row = tuple(x*y for x in v for y in v)
        z = reduce_vector((*row, *([0]*d)),base)[:d*d]
        scale = next((x for x in z if x),1)
        key = tuple(x/scale for x in z)
        groups.setdefault(key,[]).append((v,row))
    fixed = groups.pop((0,)*(d*d),[])
    # Find a basis from the union of at most two groups in the quotient.
    keys = list(groups)
    for size in range(3):
        for pick in combinations(keys,size):
            pool = fixed+[p for key in pick for p in groups[key]]
            if len(pool) < d+size:
                continue
            mat = echelon([r for _,r in pool])
            if len(mat) != d+size:
                continue
            coeff = [reduce_vector((*g,*([0]*len(pool))),mat) for g in goals]
            if any(any(r[:d*d]) for r in coeff):
                continue
            terms = tuple((v,tuple(-r[d*d+i] for r in coeff))
                          for i,(v,_) in enumerate(pool) if any(r[d*d+i] for r in coeff))
            for i,j,k in product(range(d),repeat=3):
                if sum(v[i]*v[j]*out[k] for v,out in terms) != goals[k][d*i+j]:
                    raise ValueError("local coefficient mismatch")
            return terms
    return ()


def decode(t,ports,s,a,b,h,k):
    """Produce a block dictionary and reconstruct every input pair."""
    groups = Counter(pattern(s,h,x,y,True) for x,y in product(k, repeat=2))
    top = groups.most_common(1)[0][0]
    terms = decompose(h,top)
    if not terms:
        return 0,0,None
    if len(h)==4 and len(local(h,top)) != len(terms):
        raise ValueError("different cost for local enumeration")
    data = {(i,j):(z,v) for i,j,z,v in t.cells}
    raw = {ij:v for ij,(_,v) in data.items()}
    left,right,out = ports
    for x,y in product(k, repeat=2):
        block = pattern(s,h,x,y,True)
        for (u,v),neg in zip(product(h,repeat=2),block,strict=True):
            i,j = a^x^u,b^y^v
            sign = (1-2*neg)*s[x][y]*s[x][u]*s[y][v]*s[x^y][u^v]
            sign *= raw[left[i],right[b]]*raw[left[a],right[j]]*raw[left[a],right[b]]
            if data.pop((left[i],right[j])) != (out[i^j],sign):
                raise ValueError("reconstruction failed")
    if data:
        raise ValueError("missing pairs")
    def multiply(X,Y):
        """Use the recovered rule at every matching block. Preserve the other entries."""
        n = len(s)
        if len(X)!=n or len(Y)!=n:
            raise ValueError("wrong input length")
        Z = [0]*n
        for x,y in product(k,repeat=2):
            if pattern(s,h,x,y,True) != top:
                for u,v in product(h,repeat=2):
                    i,j = a^x^u,b^y^v
                    Z[out[i^j]] += raw[left[i],right[j]]*X[left[i]]*Y[right[j]]
                continue
            L = [s[x][u]*raw[left[a^x^u],right[b]]*X[left[a^x^u]] for u in h]
            R = [s[y][v]*raw[left[a],right[b^y^v]]*Y[right[b^y^v]] for v in h]
            for form,coeff,den in terms:
                left_sum = sum(f*l for f,l in zip(form,L))
                right_sum = sum(f*r for f,r in zip(form,R))
                value = Q(left_sum*right_sum,den)
                for z,c in zip(h,coeff):
                    sign = s[x][y]*s[x^y][z]*raw[left[a],right[b]]
                    Z[out[a^b^x^y^z]] += value*c*sign
        return Z

    return len(terms),groups[top],multiply


def spaces(n):
    current = {(0,)}
    yield current
    while len(next(iter(current))) < n:
        current = {tuple(sorted((*v, *(a ^ j for a in v))))
                   for v in current for j in range(1, n) if j not in v}
        yield current


def candidates(s, gauge):
    layers = list(spaces(len(s)))
    ids = range(len(s))
    for j, hs in enumerate(layers[1:-1], 1):
        for h in sorted(hs):
            blocks = [[pattern(s, h, a, b, gauge) for b in ids] for a in ids]
            for k in sorted(layers[-1-j]):
                if set(h).intersection(k) != {0}:
                    continue
                sizes = Counter(blocks[a][b] for a in k for b in k)
                hist = tuple(sorted(sizes.values(), reverse=True))
                # Fixed cost for the chart index and type count is common.
                bits = len(h)**2 * len(hist) + len(k)**2 * (1+(len(hist)-1).bit_length())
                yield bits, hist, h, k


def recover(t, on_plan=None):
    """Enumerate compatible origins. Search all subspaces only for tiny failures."""
    ans = label(t)
    if ans is None:
        return
    signs,ports = ans
    for a,b,s in origins(signs):
        choices = list(proposals(s,profiles(s)))
        fallback = not choices and len(s)<=16
        if fallback:
            choices = [min(candidates(s,True))]
        results = []
        for score,hist,h,k in choices:
            count,uses,apply = decode(t,ports,s,a,b,h,k)
            if apply and on_plan is not None:
                on_plan(len(h),apply)
            results.append((score,len(h),uses,count))
        yield (a,b), fallback, sorted(results)


def test():
    print("size seed mode old_anchor origins fallback score width repeated products full_products")
    for level in range(4,9):
        # More permutations at small sizes. All inputs are development cases.
        for seed in (range(1,5) if level <= 6 else [1]):
            for mode in ('sign','independent','shuffle'):
                if mode != 'independent' and seed != 1:
                    continue
                spec = sample(level,seed,mode)
                old = label(spec,anchored=True) is not None
                rng = Random(2100+seed)
                n = 1<<level
                X,Y = [[rng.randrange(-10,11) for _ in range(n)] for _ in range(2)]
                expected = [0]*n
                for i,j,z,value in spec.cells:
                    expected[z] += value*X[i]*Y[j]

                def exercise(width,apply):
                    if apply(X,Y) != expected:
                        raise ValueError(("end-to-end mismatch", n, width))
                runs = list(recover(spec,exercise))
                if mode == 'shuffle':
                    if runs:
                        raise ValueError("unexpected origin on shuffled control")
                    print(1<<level,seed,mode,int(old),0,'- - - - - -')
                    continue
                if len(runs)!=4 or any(r[1:] != runs[0][1:] for r in runs):
                    raise ValueError(("different decomposition statistics",level,seed,runs))
                _,fallback,results = runs[0]
                if not results or any(2*cost!=3*d for _,d,_,cost in results):
                    raise ValueError(("local rank upper bound",results))
                for row in results:
                    _,d,uses,cost = row
                    print(n,seed,mode,int(old),len(runs),int(fallback),*row,n*n-uses*(d*d-cost))
    # Additional controls for the local recognizer.
    if len(decompose((0,1,2,3),bytes(16))) != 4:
        raise ValueError("split case")
    for change in ((1,2),(1,1)):
        signs = bytearray(16)
        signs[4*change[0]+change[1]] = 1
        if decompose((0,1,2,3),signs):
            raise ValueError("noncommutative or nonassociative control")


if __name__ == '__main__':
    test()
