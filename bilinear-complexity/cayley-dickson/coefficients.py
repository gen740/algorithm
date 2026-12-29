"""Independent elementary basis table and tensor verifier. No search imports."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from math import lcm


def oct_table():
    t = {}
    for i in range(8):
        t[i,0] = t[0,i] = (1,i)
        if i:
            t[i,i] = (-1,0)
    for a, b, c in ((1,2,4),(2,3,5),(3,4,6),(4,5,7),(5,6,1),(6,7,2),(7,1,3)):
        for i, j, k in ((a,b,c),(b,c,a),(c,a,b)):
            t[i,j], t[j,i] = (1,k), (-1,k)
    return t


def double(t):
    """(a,b)(c,d)=(ac-conj(d)b, da+b conj(c))."""
    n = max(i for i,j in t)+1
    u = {}
    for i,j in product(range(n), repeat=2):
        a,x = t[i,j]
        b,y = t[j,i]
        u[i,j] = a,x
        u[i,n+j] = b,n+y
        u[n+i,j] = (-a if j else a),n+x
        u[n+i,n+j] = (b if j else -b),y
    return u


def verify(file, table, count):
    n = max(i for i,j in table)+1
    rows = []
    for line in Path(file).read_text().splitlines():
        if line.startswith('#'):
            continue
        *v, d = line.split('\t')
        if int(d) < 1 or len(v) != 3:
            raise ValueError("malformed product")
        a,b,c = (list(map(int, f.split())) for f in v)
        if any(len(f) != n or not any(f) for f in (a,b,c)):
            raise ValueError("bad factor length or zero form")
        rows.append((a,b,c,int(d)))
    if len(rows) != count:
        raise ValueError(f"expected {count} terms, got {len(rows)}")
    den = lcm(*(d for *_,d in rows))
    acc = [0]*n**3
    for a,b,c,d in rows:
        nz = [(k,z) for k,z in enumerate(c) if z]
        for i,x in enumerate(a):
            if not x:
                continue
            for j,y in enumerate(b):
                if y:
                    scale = den//d*x*y
                    for k,z in nz:
                        acc[n*(n*i+j)+k] += scale*z
    for i,j,k in product(range(n), repeat=3):
        sign, target = table[i,j]
        value = acc[n*(n*i+j)+k]
        if value != (sign*den if target == k else 0):
            raise ValueError(f"{i},{j},{k}: {Q(value,den)} instead of {sign if target == k else 0}")
    print(f"{n} dimensions, {count} products, {n**3} coefficients verified, denominator {den}")


if __name__ == "__main__":
    import sys
    table = {(0,0):(1,0)}
    for _ in range(int(sys.argv[1])):
        table = double(table)
    verify(sys.argv[2], table, int(sys.argv[3]))
