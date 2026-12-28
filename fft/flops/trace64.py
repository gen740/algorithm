"""Trace the two scale policies relative to the same zero-exponent FFT."""
from scale_dft import count, merge
from width_control import width_policy


def trace(shared):
    width_cost, layers = width_policy(64)
    best, plan = count(64)
    base, ordinary = count(64, "classical")
    changes = {}

    def visit(n, group, level, e, path):
        if shared:
            b = layers[group.bit_length() - 1 + n.bit_length() // 2]
            a = b if level in (1, 4) else e
        elif n <= 2:
            _, b = plan(n, group, level, e)
        else:
            _, a, b = plan(n, group, level, e)

        if n <= 2:
            length = n * group
            special = group if n == 2 and level == 4 else 0
            cost = length * (2 * (length.bit_length() - 1) - b)
            cost += 2 * (special if b == e else length)
            delta = cost - ordinary(n, group, level, 0)[0]
        else:
            delta = group * (2 * (a != e) + (2 if level == 2 else 4) * (a != b))
            cost = group * merge(n, level) + delta
            child = {0: 0, 1: 2, 2: 4, 4: 2}[level]
            cost += visit(n // 2, group, child, a, path + "E")
            cost += visit(n // 4, 2 * group, 1, b, path + "O")
        if delta:
            changes[path or "root"] = delta
        return cost

    total = visit(64, 1, 0, 0, "")
    assert total == base + sum(changes.values()) == (width_cost if shared else best)
    print("width" if shared else "per call", base, changes, total)
    return changes


if __name__ == "__main__":
    width, call = trace(True), trace(False)
    assert {p: width[p] - call.get(p, 0) for p in width if width[p] != call.get(p, 0)} == {
        "E": 4, "EOE": 4, "EOEE": 4, "EOO": -8
    }
