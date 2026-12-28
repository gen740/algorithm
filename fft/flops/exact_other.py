"""Dense exact tests of the real transforms in the first improved sizes."""

import argparse
from fractions import Fraction

from check_real import Symmetric
from cosine import CosineGates, fold
from exact import coefficient, cosine, expand, multiply
from real_circuit import ii
from scale_dft import count
from transpose import Tape, type_one


class Trace(Tape, CosineGates):
    pass


def generate(n, kind):
    fields = {"real": n, "i": 2 * n, "ii": 4 * n, "iv": 8 * n, "mdct": 8 * n}
    order = fields[kind]
    width = n + int(kind == "i") + n * int(kind == "mdct")
    c = Trace(width, Symmetric())
    x = list(range(1, width + 1))
    if kind == "real":
        data = c.fft([x], 0, 0, count(n)[1])[0]
        y = [data[0][0], data[-1][0]]
        for a, b in data[1:-1]:
            y.extend((a, -b))
    elif kind == "ii":
        y = ii(c, x, "move")
    elif kind == "i":
        y = type_one(c, x, "move")
    else:
        y = c.iv(fold(c, x) if kind == "mdct" else x, "move")
    c.constants.scale.cache_clear()
    weights = []
    nodes = []
    for a, b, z in c.nodes[width + 1 :]:
        if z is None:
            nodes.append(["+", a, b])
        else:
            w = coefficient(order, z)
            if w not in weights:
                weights.append(w)
            nodes.append(["*", a, weights.index(w)])
    assert len(nodes) == c.total
    return order, width, {"constants": weights, "gates": nodes, "outputs": y}


def desired(kind, n, order, i, k):
    if kind == "real":
        if k == 0:
            return {0: 1}
        if k == 1:
            return {0: (-1) ** i}
        return cosine(order, -i * (k // 2) - (k % 2) * (order // 4))
    if kind == "i":
        return multiply(order, cosine(order, i * k), {0: 1 if i in (0, n) else 2})
    if kind == "ii":
        m = (n.bit_length() - 1) - (k > 0)
        root = {0: Fraction(1, 2 ** (m // 2))}
        if m % 2:
            root = multiply(order, root, cosine(order, order // 8))
        return multiply(order, cosine(order, (2 * i + 1) * k), root)
    return cosine(order, (2 * i + 1 + n * (kind == "mdct")) * (2 * k + 1))


def check(n, kind):
    order, width, data = generate(n, kind)
    get = expand(data, order, width)
    assert len(data["outputs"]) == n + (kind == "i")
    for k, wire in enumerate(data["outputs"]):
        expect = {}
        for i in range(width):
            for j, v in desired(kind, n, order, i, k).items():
                expect[i, j] = v
        assert get(wire) == expect, (n, kind, k)
    print(n, kind, len(data["gates"]), width * len(data["outputs"]), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("n", nargs="?", type=int)
    args = p.parse_args()
    for n in [args.n] if args.n else (64, 128):
        for kind in ("real", "i", "ii", "iv", "mdct"):
            check(n, kind)
