"""Parity compression from a bare list of weighted rank-one tensors.

The input contains ordered factors, integer entries and scalar weights. No
permutation labels, blocks, target coefficients or problem name are used.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
from math import prod
from random import Random


@dataclass(frozen=True)
class Cube:
    base: int
    others: tuple
    fixed: int
    scale: int
    columns: tuple

    def size(self):
        return 1 << (sum(bool(c) for c in self.columns)-1)

    def expand(self, terms):
        count = sum(bool(c) for c in self.columns)
        base = terms[self.base][1]
        # At total degree <= count the only monomial with all powers odd
        # uses every variable exactly once.
        for signs in product((1, -1), repeat=count-1):
            signs = (1, *signs)
            yield Q(self.scale*prod(signs), self.size()), tuple(
                tuple(v*signs[k] for k, v in tags) if tags else row
                for row, tags in zip(base, self.columns, strict=True))


def infer(terms, base, others, fixed):
    """Read bit assignments from changes in individual coefficients.

    Missing words are legal only if at least one factor vanishes there.
    Every nonzero vertex is required once with a common parity sign.
    """
    rows = terms[base][1]
    m = len(rows)-fixed.bit_count()
    bits = {}
    columns = []
    for j, row in enumerate(rows):
        if fixed >> j & 1:
            columns.append(())
            continue
        tags = []
        for a, values in zip(row, zip(*(terms[k][1][j] for k in others)), strict=True):
            b = next((v for v in values if v != a), None)
            if b is None:
                tags.append((0, 0))
                continue
            if any(v != a and v != b for v in values):
                return
            bit = sum((v == b) << i for i, v in enumerate(values))
            tags.append((bits.setdefault(bit, len(bits)), a-b))
            if len(bits) > m:
                return
        columns.append(tuple(tags))
    if len(bits) != m:
        return
    words = {0}
    required = None
    for i, k in enumerate(others):
        word = sum(((bit >> i) & 1) << j for bit, j in bits.items())
        if word in words:
            return
        words.add(word)
        weight = terms[k][0]*(-1)**word.bit_count()
        if required is not None and required != weight:
            return
        required = weight
    for word in range(1 << m):
        if word not in words and not any(
            tags and all(a == ((word >> k) & 1)*v for a, (k, v) in zip(row, tags, strict=True))
            for row, tags in zip(rows, columns, strict=True)
        ):
            return
    return Cube(base, tuple(others), fixed, required, tuple(columns))


def candidates(terms, *, budget=10000):
    """Index classes by their coincident rows and absolute coefficient."""
    bands = defaultdict(int)
    matches = defaultdict(int)
    n = len(terms[0][1])
    for i, (coef, rows) in enumerate(terms):
        bands[abs(coef)] |= 1 << i
        for j, row in enumerate(rows):
            matches[j, row] |= 1 << i
    checked = 0
    for i, (coef, rows) in enumerate(terms):
        for weight, pool in bands.items():
            if weight < abs(coef) or pool.bit_count() < 4:
                continue
            groups = {0: pool & ~(1 << i)}
            for j, row in enumerate(rows):
                eq = matches[j, row]
                nxt = {}
                for fixed, mask in groups.items():
                    same = mask & eq
                    if same.bit_count() >= 4 and fixed.bit_count() < n-4:
                        nxt[fixed | (1 << j)] = same
                    diff = mask ^ same
                    if diff.bit_count() >= 4:
                        nxt[fixed] = diff
                groups = nxt
                if not groups:
                    break
            for fixed, mask in groups.items():
                m = n-fixed.bit_count()
                if not (2**(m-1) < mask.bit_count() < 2**m):
                    continue
                if checked == budget:
                    return
                checked += 1
                other = []
                while mask:
                    high = mask.bit_length()-1
                    other.append(high)
                    mask ^= 1 << high
                cube = infer(terms, i, other, fixed)
                if cube:
                    yield cube


def schedule(terms, options, seed=None, *, disjoint=True):
    """Prefer coverage, then earlier fixed ports. Shuffle for controls."""
    options = list(options)
    if seed is not None:
        Random(seed).shuffle(options)
    else:
        n = len(terms[0][1])
        options.sort(key=lambda c: (c.size()-len(c.others),
                     tuple(-((c.fixed >> j) & 1) for j in range(n))))
    coefficients = Counter({i:c for i, (c, _) in enumerate(terms)})
    accepted = []
    for cube in options:
        if disjoint and any(not coefficients[k] for k in cube.others):
            continue
        delta = {cube.base: cube.scale}
        delta.update((k, terms[k][0]) for k in cube.others)
        savings = sum((coefficients[k] != 0) - (coefficients[k] != v)
                      for k, v in delta.items())
        if savings > cube.size():
            coefficients.subtract(delta)
            accepted.append(cube)
    return coefficients, accepted


def rebuild(terms, choice):
    coefficients, accepted = choice
    for i, c in coefficients.items():
        if c:
            yield Q(c), terms[i][1]
    for cube in accepted:
        yield from cube.expand(terms)
