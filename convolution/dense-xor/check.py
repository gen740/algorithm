"""Full-rank certificates for the two possible affine types of five missing points."""
from itertools import combinations
from math import isqrt
from random import Random

P = 1_000_003
assert all(P % d for d in range(2, isqrt(P)+1))


def rank(rows):
    pivots = {}
    for row in rows:
        for col, x in enumerate(row):
            if not x:
                continue
            if col not in pivots:
                inv = pow(x, -1, P)
                pivots[col] = [a*inv % P for a in row]
                break
            row = [(a-x*b) % P for a,b in zip(row,pivots[col])]
    return len(pivots)


def check(n, missing, bound):
    # A fixed projection for each orbit. Randomness only chooses the proposed certificate.
    rng = Random(473)
    chars = [[1-2*((i & j).bit_count() % 2) for j in range(n)] for i in range(n)]
    cases = list(combinations(range(n), bound))
    for holes in missing:
        samples = []
        for _ in range(3):
            vec = [rng.randrange(P) if i not in holes else 0 for i in range(n)]
            samples.append([sum(x*y for x,y in zip(vec,row)) % P for row in chars])
        assert all(any(v) for v in zip(*samples))
        # Each row represents one omitted character in one of the three channels.
        rows = [[[x*y % P for x,y in zip(f,row)] for f in samples] for row in chars]
        for other in cases:
            assert rank(row for j in other for row in rows[j]) == 3*bound, (holes,other)
        print(n,holes,len(cases),"full ranks",3*bound)


if __name__ == "__main__":
    check(8, [(0,1)], 2)
    check(16, [(0,1,2,4,8),(0,1,2,3,4)], 5)
