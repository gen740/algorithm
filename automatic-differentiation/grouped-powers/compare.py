"""Compare the local ordered plan with Wang's separately supplied W4 certificate."""

from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import sys

from check import exact
from subset import plan

SHA256 = "72aa11215a63ebe9803bdd44a169bb72cffc80a687486af2324796c076ccfdf2"


def read_wang(raw):
    if sha256(raw).hexdigest() != SHA256:
        raise ValueError("expected the original W4-rank36.json at aec132e9")
    data = json.loads(raw)
    if data["n"] != 4:
        raise ValueError("expected four labels")
    # The third index of an ordered partition is the complement of the output.
    terms = []
    for p, q, a, b, c in data["terms"]:
        if q <= 0 or 768 % q:
            raise ValueError("unexpected denominator")
        terms.append((a, b, [v * p * (768 // q) for v in reversed(c)]))
    return 768, terms


def check(name, denominator, terms):
    if len(terms) != 36 or exact(4, denominator, terms) != 4096:
        raise ValueError("expected 36 products and 16 cubed coefficients")
    # Also evaluate each coefficient directly, independently of the packed check.
    for i, j, k in product(range(16), repeat=3):
        value = sum(a[i] * b[j] * c[k] for a, b, c in terms)
        wanted = denominator if i & j == 0 and i | j == k else 0
        if value != wanted:
            raise ArithmeticError((name, i, j, k))
    single = sum(all(sum(x != 0 for x in v) == 1 for v in term) for term in terms)
    print(f"{name}: 36 products, 4096 coefficients, scale {denominator}, singleton triples {single}")
    return single


if __name__ == "__main__":
    local = check("local", *plan(4))
    other = check("Wang", *read_wang(Path(sys.argv[1]).read_bytes()))
    if (local, other) != (1, 0):
        raise ValueError("expected different singleton counts")
