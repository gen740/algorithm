"""Arithmetic and concrete pencil checks for ODD_SLICES.md, not a universal verifier."""
from fractions import Fraction
from math import comb


def recent(n):
    def g(s):
        return 5 if s == 3 else (s**3+3*s-3)//(3*s-2)
    return min(g(s)*k*(k+1) for s in range(1,n+1) for k in [(n+s-1)//s])


def determinant(a):
    a = [list(map(Fraction,row)) for row in a]
    result = 1
    for i in range(len(a)):
        j = next((k for k in range(i,len(a)) if a[k][i]),None)
        if j is None:
            return 0
        if j != i:
            a[i],a[j] = a[j],a[i]
            result = -result
        p = a[i][i]
        result *= p
        for k in range(i+1,len(a)):
            q = a[k][i]/p
            a[k] = [x-q*y for x,y in zip(a[k],a[i])]
    return result


def check_pair(n, mode):
    zero = [[0]*n for _ in range(n)]
    a, b = [row[:] for row in zero], [row[:] for row in zero]
    if mode == 1:
        a[-1][-1],b[-1][-1] = n,1
    elif mode == 2:
        a[-1][0], b[-1][0] = n+1, 1
        a[0][-1], b[0][-1] = n+2, 1
    limit = n if mode == 0 else n-1
    # Both unshifted pencils are singular. Fit the remaining directions.
    for i in range(limit):
        a[i][i], b[i][i] = i+1,1
    roots = (list(range(1,n+1)) if mode != 2
             else [*range(2,n), n+1,n+2])
    if len(set(roots)) != n or not determinant(b):
        raise ValueError("wrong degree")
    for x in roots:
        if determinant([[u-x*v for u,v in zip(r,s)] for r,s in zip(a,b)]):
            raise ValueError("not a root")


def check():
    for n in range(5,11):
        old = comb(n+1,2)
        if old > recent(n):
            raise ValueError("better prior")
        if n%2:
            claim = old-1
            if not claim == n-1+n*((n-1)//2) == n+(n-2)*(1+(n-1)//2):
                raise ValueError("branch counts")
            for mode in range(3):
                check_pair(n,mode)
            print(n, "classical",old,"recent",recent(n),"proposed",claim)


if __name__ == "__main__":
    check()
