"""Rebuild the 539 rational ranks, then test all possible quotient observations."""
from hashlib import sha256
from itertools import product
from math import gcd, comb
from functools import reduce, lru_cache


def relations(n):
    for c in (-1, 0, 1, 2):
        yield str(c), [-c]+[0]*(n-1)+[1]
    for c in (0, 1):
        yield ("x" if not c else "x+1"), [-c, -1]+[0]*(n-2)+[1]
    yield "fat1", [(-1)**(n-i)*comb(n, i) for i in range(n+1)]


def reduce_ring(v, f, p=0):
    n = len(f)-1
    v = list(v)
    while len(v) > n:
        lead = v.pop()
        for i in range(n):
            v[len(v)-n+i] -= lead*f[i]
    v += [0]*(n-len(v))
    return [x % p for x in v] if p else v


def mul(a, b, f, p=0):
    v = [0]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            v[i+j] += x*y
    return reduce_ring(v, f, p)


def rows(f, w, p=0):
    n = len(f)-1
    v = [1]+[0]*(n-1)
    powers = []
    for _ in range(2*n-1):
        powers.append(v)
        v = mul(v, w, f, p)
    return list(zip(*powers))


def rank(matrix, p=0):
    basis = {}
    for row in matrix:
        for j in range(len(row)):
            if not row[j]:
                continue
            if j not in basis:
                basis[j] = row
                break
            b = basis[j]
            row = [b[j]*x-row[j]*y for x, y in zip(row, b)]
            if p:
                row = [x % p for x in row]
            else:
                d = reduce(gcd, row) or 1
                row = [x//d for x in row]
    return len(basis)


def trim(x):
    while x and not x[-1]:
        x.pop()
    return x


def gcd_degree(a, b, p):
    a, b = trim([x % p for x in a]), trim([x % p for x in b])
    while b:
        while len(a) >= len(b):
            c = a[-1]*pow(b[-1], -1, p)
            for j in range(1, len(b)+1):
                a[-j] = (a[-j]-c*b[-j]) % p
            trim(a)
        a, b = b, a
    return len(a)-1


def frobenius(v, f, p):
    out = [1]
    k = p
    while k:
        if k & 1:
            out = mul(out, v, f, p)
        v = mul(v, v, f, p)
        k //= 2
    return out


@lru_cache(None)
def count(p, k):
    return (p**k-sum(i*count(p, i) for i in range(1, k) if k % i == 0))//k


def all_degree(f, p):
    n = len(f)-1
    # degrees of gcd(f, (T^(p^d)-T)^j), removing proper divisors
    # isolate the factors of degree exactly d, including multiplicities.
    previous = {}
    exponents = [0]*(n+1)
    x = [0, 1]+[0]*(n-2)
    power = x
    for d in range(1, n+1):
        power = frobenius(power, f, p)
        delta = [(a-b) % p for a, b in zip(power, x)]
        u, total = [1], [0]
        for j in range(1, n//d+1):
            u = mul(u, delta, f, p)
            value = gcd_degree(f, u, p)-sum(previous[k][j] for k in previous if d % k == 0)
            if value > total[-1]:
                exponents[d] = j
            total.append(value)
        previous[d] = total
    assert sum(v[-1] for v in previous.values()) == n
    return sum(k*count(p, k)*max(exponents[k::k]) for k in range(1, n+1))


def check_small():
    # All monic polynomials in the indicated small fields, repeated factors allowed.
    for p, limit in ((2, 4), (3, 3), (5, 2)):
        for n in range(2, limit+1):
            for cs in product(range(p), repeat=n):
                f = list(cs)+[1]
                actual = rank((r for w in product(range(p), repeat=n)
                               for r in rows(f, w, p)), p)
                assert actual == min(2*n-1, all_degree(f, p)), (p, f, actual)


def exceptional(n, label, p):
    m = n if label == "1" else n-1
    while m % p == 0:
        m //= p
    x = m+1
    while x % p == 0:
        x //= p
    return x == 1 and (label == "x" or n > 2)


def check_family():
    for n in range(2, 25):
        for p in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43):
            for label, f in relations(n):
                if label in ("1", "x"):
                    assert (all_degree(f, p) < 2*n-1) == exceptional(n, label, p)


def study():
    records = []
    failures = []
    for n in range(2, 13):
        for label, f in relations(n):
            first = rows(f, [0, 1])
            for name, w in [('fixed', [-2, 0, 0, -1]), ('tied', [-2, 0, 0, 1]),
                            ('bits', [1, 4]), ('stretch', [-2]+[0]*(n-2)+[-1]),
                            ('copy', [0, 1]), ('plus1', [1, 1]), ('plus3', [3, 1])]:
                r = rank(first+rows(f, w))
                records.append(f'{n}\t{label}\t{name}\t{r}\n')
            # Shift by 1/2: clear denominators with a common column scaling,
            # comparing F(2x) and F(2x+1).
            assert rank(rows(f, [0, 2])+rows(f, [1, 2])) == 2*n-1
            for p in (3, 5, 7, 11, 13, 17, 19):
                if p >= 2*n-1:
                    continue
                d = all_degree(f, p)
                if d < 2*n-1:
                    failures.append((n, label, p, d))
    assert sha256(''.join(records).encode()).hexdigest() == '649537ba61802d81aff2c493dc1d73d199c58be9d65aad9f910b541c64692910'
    print("539 archived ranks matched, 77/77 half-translations recovered")
    print("obstructions (n, relation, prime, dimension)", failures)
    assert {(n, label) for n, label, p, d in failures} == {
        (n, '1') for n in (4, 6, 8, 10, 12)
    } | {(n, 'x') for n in (3, 5, 7, 9, 11)}
    print("excluded", len({(n, l) for n, l, p, d in failures}), "of 77")


if __name__ == "__main__":
    check_small()
    check_family()
    study()
