"""Export and verify real linear DFT circuits over Q[z]/(z^(N/2)+1)."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path


def add(a, b):
    c = Counter(a)
    c.update(b)
    return {key: value for key, value in c.items() if value}


def shift(n, j):
    q, k = divmod(j, n // 2)
    return k, -1 if q % 2 else 1


def times(n, a, b):
    result = Counter()
    for (i, degree), value in a.items():
        for j, r in b.items():
            k, s = shift(n, degree + j)
            result[i, k] += s * value * r
    return {key: value for key, value in result.items() if value}


def negate(u):
    return {i: -v for i, v in u.items()}


def multiply(n, a, b):
    c = times(n, {(0, i): v for i, v in a.items()}, b)
    return {j: v for (_, j), v in c.items()}


def cosine(n, t):
    z = Counter()
    for j in (t, -t):
        k, sign = shift(n, j)
        z[k] += Fraction(sign, 2)
    return {k: v for k, v in z.items() if v}


def inverse(n, t):
    # 2 z^t/(1+z^(2t)). Sum powers of -z^(2t) until the next one is -1.
    inv = Counter()
    exponent = t
    for j in range(n):
        k, sign = shift(n, exponent)
        inv[k] += sign
        exponent += 2 * t + n // 2
        if shift(n, exponent - t) == (0, -1):
            assert multiply(n, inv, cosine(n, t)) == {0: 1}
            return dict(inv)
    raise ValueError(t)


def coefficient(n, expression):
    ((powers, factor),) = expression.items()
    value = {0: Fraction(factor)}
    for token, exp in powers:
        t, sine = divmod(token, 2)
        size = 1 << (t.bit_length() - 1)
        assert t >= size and t < 5 * size // 4 and n % size == 0
        j = (t - size) * (n // size)
        if sine:
            j = n // 4 - j
        delta = cosine(n, j) if exp >= 0 else inverse(n, j)
        for _ in range(abs(exp)):
            value = multiply(n, value, delta)
    den = max(Fraction(v).denominator for v in value.values())
    assert den & (den - 1) == 0
    return [den, *[[k, int(den * v)] for k, v in sorted(value.items())]]


def export(n, method="move"):
    from check_fft import Symbols
    from circuit import Gates, build
    from scale_dft import count

    wires = []
    constants = []

    class Trace(Gates):
        def add(self, a, b):
            wires.append(["+", a, b])
            self.adds += 1
            return 2 * n + len(wires)

        def scale(self, a, c):
            weight = coefficient(n, c)
            if weight not in constants:
                constants.append(weight)
            wires.append(["*", a, constants.index(weight)])
            self.mults += 1
            return 2 * n + len(wires)

    c = Trace(Symbols())
    total, dp = count(n, method)
    x = [(2 * i + 1, 2 * i + 2) for i in range(n)]
    z = build(c, x, dp, -1)
    assert total == len(wires)
    c.constants.scale.cache_clear()
    return {"n": n, "constants": constants, "gates": wires, "outputs": [i for p in z for i in p]}


def expand(data, n, input_count):
    constants = []
    for d, *weights in data["constants"]:
        assert d > 0 and d & (d - 1) == 0
        assert all(type(j) is int and 0 <= j < n // 2 and type(t) is int for j, t in weights)
        w = {j: Fraction(t, d) for j, t in weights}
        assert len(w) == len(weights) and w == {
            (-j) % (n // 2): -v if j else v for j, v in w.items()
        }
        constants.append(w)

    values = [{(i, 0): 1} for i in range(input_count)]

    def get(label):
        assert type(label) is int and 0 < abs(label) <= len(values)
        a = values[abs(label) - 1]
        return a if label > 0 else negate(a)

    for op, i, j in data["gates"]:
        if op == "+":
            z = add(get(i), get(j))
        else:
            assert op == "*" and 0 <= j < len(constants)
            z = times(n, get(i), constants[j])
        values.append(z)
    return get


def verify(data, n, price):
    # Only the input/output contract, the constants and the signed wires
    # enter this check. No split-radix choices or scale table are needed.
    assert data["n"] == n and n >= 8 and n & (n - 1) == 0
    assert len(data["gates"]) == price
    get = expand(data, n, 2 * n)
    out = data["outputs"]
    assert len(out) == 2 * n
    for k, wire in enumerate(out):
        expected = {}
        for i in range(2 * n):
            phase = -(k // 2) * (i // 2) + (i % 2 - k % 2) * (n // 4)
            for degree, value in cosine(n, phase).items():
                expected[i, degree] = value
        assert get(wire) == expected, (k, wire)
    print(n, len(data["constants"]), price, "gates", 4 * n * n, "real coefficients verified")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("n", type=int, default=64, nargs="?")
    p.add_argument("--save", action="store_true")
    p.add_argument("--replay", type=Path, help="read a standalone witness")
    p.add_argument("--price", type=int, default=1136)
    p.add_argument("--method", choices=("mixed", "move"), default="move")
    args = p.parse_args()
    if args.replay:
        verify(json.loads(args.replay.read_text()), args.n, args.price)
    else:
        d = export(args.n, args.method)
        verify(d, args.n, len(d["gates"]))
        if args.save:
            suffix = "-mixed" if args.method == "mixed" else ""
            path = Path(__file__).with_name(f"fft{args.n}{suffix}.json")
            path.write_text(json.dumps(d, separators=(",", ":")) + "\n")
