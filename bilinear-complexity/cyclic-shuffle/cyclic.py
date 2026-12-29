"""Exact bilinear schedules for a length-two word shuffled with one letter.

The output sums the coefficients of distinct rotations of each length-three
word. The inputs keep their order. All indices are zero-based.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json


def schedule(n):
    """Return integer triples [left, right, output] computing scale * Y."""
    if n not in (2, 3, 4):
        raise ValueError("expected an alphabet of size 2, 3 or 4")
    scale = 4 if n == 4 else 2
    letters = range(n)
    words = sorted({min(w, w[1:] + w[:1], w[2:] + w[:2])
                    for w in product(letters, repeat=3)})
    terms = []

    def term(left, right):
        out = Counter()
        terms.append((left, right, out))
        return out

    def sample(point):
        return term({(i, j): a * b for i, a in point.items()
                     for j, b in point.items()}, point)

    # The singleton and pair evaluations recover all repeated-letter words.
    one = [sample({i: 1}) for i in letters]
    plus = {}
    for i in letters:
        one[i][i, i, i] = 3 * scale
    for i, j in combinations(letters, 2):
        plus[i, j] = p = sample({i: 1, j: 1})
        m = sample({i: 1, j: -1})
        p[i, i, j] = p[i, j, j] = 3 * (scale // 2)
        m[i, i, j], m[i, j, j] = -p[i, i, j], p[i, j, j]
        one[j][i, i, j] = one[i][i, j, j] = -3 * scale

    # Inclusion-exclusion recovers the same symmetric part for both orientations.
    for triple in combinations(letters, 3):
        i, j, k = triple
        top = sample(dict.fromkeys(triple, 1))
        for word in (triple, (i, k, j)):
            top[word] = 3 * (scale // 2)
            for a in triple:
                one[a][word] += top[word]
            for pair in combinations(triple, 2):
                plus[pair][word] -= top[word]

    if n == 3:
        for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            out = term({(i, j): 1, (j, i): -1}, {k: 1})
            out[0, 1, 2], out[0, 2, 1] = 1, -1
    elif n == 4:
        _add_four(term)

    return {
        "n": n,
        "scale": scale,
        "words": [list(w) for w in words],
        "products": [
            [[a.get(ij, 0) for ij in product(letters, repeat=2)],
             [b.get(k, 0) for k in letters],
             [out[w] for w in words]]
            for a, b, out in terms
        ],
    }


def _add_four(term):
    """Add the nine products for twice Bx, then undo the complement signs."""
    def entry(i, j):
        # B_ij = sign(i,j,k,l) * (A_kl - A_lk), k < l.
        k, l = sorted(set(range(4)) - {i, j})
        sign = (-1) ** sum(a > b for a, b in combinations((i, j, k, l), 2))
        return {(k, l): sign, (l, k): -sign}

    def scatter(out, i, weight):
        j, k, l = sorted(set(range(4)) - {i})
        out[j, k, l] += (-1) ** i * weight
        out[j, l, k] -= (-1) ** i * weight

    for i, j in combinations(range(1, 4), 2):
        out = term(entry(i, j), {i: 1, j: 1})
        scatter(out, i, 2)
        scatter(out, j, -2)
    for j in range(1, 4):
        # d_j = sum of B_jk over the two other nonzero indices.
        d = Counter()
        for k in range(1, 4):
            if k != j:
                d.update(entry(j, k))
        for sign in (1, -1):
            left = d.copy()
            left.update({ij: sign * v for ij, v in entry(0, j).items()})
            out = term(left, {0: 1, j: sign})
            scatter(out, 0, 1)
            scatter(out, j, -sign)


def shuffle(matrix, vector):
    """Map canonical word tuples to exact values for integer or rational inputs."""
    n = len(vector)
    if len(matrix) != n or any(len(row) != n for row in matrix):
        raise ValueError("matrix must be square with side len(vector)")
    plan = schedule(n)
    flat = [v for row in matrix for v in row]
    sums = [0] * len(plan["words"])
    for a, b, c in plan["products"]:
        left = sum(t * u for t, u in zip(a, flat))
        right = sum(t * v for t, v in zip(b, vector))
        value = left * right
        for k, weight in enumerate(c):
            sums[k] += weight * value
    return {tuple(w): Fraction(v, plan["scale"])
            for w, v in zip(plan["words"], sums)}


if __name__ == "__main__":
    print(json.dumps([schedule(n) for n in (2, 3, 4)], separators=(",", ":")))
