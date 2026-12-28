"""Bilinear formula for all off-diagonal second derivatives of a product.

Slots are (), (i,), (i,j) with 0 <= i < j < d. The two inputs may have
different sets of mixed terms. Missing mixed inputs are identically zero.
"""
from itertools import combinations
from operator import mul


def slots(d):
    if not isinstance(d, int) or d < 1:
        raise ValueError("expected at least one direction")
    return [()] + [(i,) for i in range(d)] + list(combinations(range(d), 2))


def plan(d, left=(), right=()):
    """Yield (left, right, output) coefficient dictionaries, output scaled by 4."""
    keys = slots(d)
    base, edges = keys[:d+1], keys[d+1:]
    left, right = set(left), set(right)
    if not (left | right) <= set(edges):
        raise ValueError("invalid mixed coordinate")
    yield {(): 1}, {(): 1}, {(): 4}
    # Write S for the set of signs flipped. The mixed row uses
    # P_empty - P_i - P_j + P_ij. Subtract incident rows from the firsts.
    for S in keys:
        row = {x: -1 if x and x[0] in S else 1 for x in base}
        out = {(i,): 2 * ((S == ()) - (S == (i,))) for i in range(d)}
        for i, j in edges:
            k = (S == ()) - (S == (i,)) - (S == (j,)) + (S == (i, j))
            out[i, j] = k
            out[i,] -= k
            out[j,] -= k
        yield row, row, {k: v for k, v in out.items() if v}
    for e in edges:
        if e in left:
            yield {e: 1}, {(): 1}, {e: 4}
        if e in right:
            yield {(): 1}, {e: 1}, {e: 4}


def evaluate(d, a, b, mm=mul):
    """Return four times every output. Use e.g. operator.matmul for matrices."""
    keys = slots(d)
    base = set(keys[:d+1])
    for src in (a, b):
        if not base <= set(src) <= set(keys):
            raise ValueError("expected value, all firsts and optional mixed slots")

    def linear(form, src):
        it = iter(form.items())
        k, c = next(it)
        result = c * src[k]
        for k, c in it:
            result = result + c * src[k]
        return result

    result = {}
    for l, r, out in plan(d, set(a)-base, set(b)-base):
        p = mm(linear(l, a), linear(r, b))
        for k, c in out.items():
            result[k] = result[k] + c*p if k in result else c*p
    return result
