"""Integer certificate for twice the exterior product, in lexicographic order."""
from collections import defaultdict
from itertools import combinations


def plan(n):
    """Yield sparse left, right and output linear forms as dictionaries."""
    if n < 2:
        raise ValueError("at least two coordinates required")
    for i, j in combinations(range(n), 2):
        a, b = {i: 1, j: -1}, {i: 1, j: 1}
        if i:
            yield a, b, {(i, j): 2}
        else:
            # P_ij - D_ij, with D_ij = D_0j - D_0i and 2D_0j = P_0j + P_0j^T.
            common = {(j, k): 1 for k in range(j+1, n)}
            common.update({(k, j): -1 for k in range(1, j)})
            yield a, b, {(0, j): 1, **common}
            yield b, a, {(0, j): -1, **common}


def verify(n, terms):
    actual = defaultdict(int)
    count = 0
    for a, b, out in terms:
        count += 1
        for i, x in a.items():
            for j, y in b.items():
                for edge, z in out.items():
                    actual[i, j, edge] += x*y*z
    expected = {}
    for i, j in combinations(range(n), 2):
        expected[i, j, (i, j)] = 2
        expected[j, i, (i, j)] = -2
    if count != n*(n-1)//2+n-1 or {k:v for k,v in actual.items() if v} != expected:
        raise ValueError("wrong count or coefficients")
    return count


if __name__ == "__main__":
    for n in range(2, 21):
        print(n, verify(n, plan(n)))
    bad = list(plan(4))
    bad[0][2][0, 1] *= -1
    try:
        verify(4, bad)
    except ValueError:
        print("corrupt output coefficient rejected")
    else:
        raise AssertionError("corrupted certificate passed")
