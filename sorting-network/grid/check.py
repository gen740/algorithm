"""Exact checks of three flat comparator arrays, using only Python integers."""

import json
from functools import cache
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
# width, size, depth, first axis, pass lengths, end width, mirrored quarters
CASES = (
    (224, 3103, 38, "columns", 816, 844, 33, (0, 1)),
    (256, 3629, 36, "columns", 960, 964, 37, (0, 1, 2)),
    (256, 3649, 35, "rows", 976, 968, 37, (0, 2)),
)


def require(test, message):
    if not test:
        raise ValueError(message)


def read_gates(n, pairs):
    out = []
    for a, b in pairs:
        require(type(a) is type(b) is int and 0 <= a < b < n, "invalid comparator")
        out.append((a, b))
    return out


def run(inputs, gates):
    # Bit t set on wire a means zero on wire a in test case t.
    x = inputs.copy()
    for a, b in gates:
        x[a], x[b] = x[a] | x[b], x[a] & x[b]
    return x


def sorted_output(inputs, gates):
    y = run(inputs, gates)
    require(all(a & b == b for a, b in zip(y, y[1:])), "inverted output")


def planes(n, samples):
    buffers = [bytearray() for _ in range(n)]
    count = 0
    for count, zeros in enumerate(samples, 1):
        j, k = divmod(count - 1, 8)
        for x in zeros:
            buf = buffers[x]
            if len(buf) <= j:
                buf.extend(bytes(j + 1 - len(buf)))
            buf[j] |= 1 << k
    require(count > 0, "empty sample set")
    return [int.from_bytes(buf, 'little') for buf in buffers], count


def grid(i, j):
    return 32 * (i // 2) + 4 * (j // 2) + 2 * (i % 2) + j % 2


def diagrams(h, w, address, limit):
    # Each path chooses non-increasing row lengths, including the empty diagram.
    def walk(i, cap, left, prefix):
        yield prefix
        if i < h:
            for j in range(min(cap, left)):
                prefix += (address(i, j),)
                yield from walk(i + 1, j + 1, left - j - 1, prefix)

    return planes(h * w, walk(0, w, limit, ()))


def check_pass(lines, gates):
    pos = {wire: (i, j) for i, line in enumerate(lines) for j, wire in enumerate(line)}
    parts = [[] for _ in lines]
    for a, b in gates:
        i, j = pos[a]
        k, l = pos[b]
        require(i == k and j < l, "invalid line comparator")
        parts[i].append((j, l))
    size = len(lines[0])
    mask = (1 << (1 << size)) - 1
    x = [mask // ((1 << (1 << j)) + 1) for j in range(size)]
    for part in parts:
        sorted_output(x, part)


def populations(h):
    # Markov state = previous row length and zero counts by parity class.
    states = {(16, (0, 0, 0, 0))}
    for i in range(h):
        nxt = set()
        for cap, counts in states:
            totals = list(counts)
            nxt.add((0, counts))
            for j in range(cap):
                totals[grid(i, j) % 4] += 1
                nxt.add((j + 1, tuple(totals)))
        states = nxt
    return {counts for _, counts in states}


def mirror(n, gates):
    return [(n - 1 - b, n - 1 - a) for a, b in gates]


@cache
def reference(n, w):
    h = n // 16
    parts = json.loads((HERE / "parts.json").read_text())
    sub = read_gates(n // 4, parts[f"Y{h // 2}"])
    join = read_gates(n, parts[f"J{h // 2}"])
    x, quarter = diagrams(h // 2, 8, lambda i, j: 8 * i + j, n // 4)
    require(quarter == comb(h // 2 + 8, 8), "missing quarter diagrams")
    reflected = mirror(n // 4, sub)
    for block in (sub, reflected):
        sorted_output(x, block)
    words = ([4 * i + k for k, length in enumerate(counts) for i in range(length)]
             for counts in populations(h))
    x, joint = planes(n, words)
    sorted_output(x, join)
    tests, small = diagrams(h, 16, grid, w - 1)
    return (sub, reflected), join, tests, (quarter, joint, small)


def peel(gates, width):
    # Slide a comparator into the suffix only past disjoint comparators.
    kept, end, busy = [], [], set()
    for a, b in reversed(gates):
        if b < width and a not in busy and b not in busy:
            end.append((a, b))
        else:
            kept.append((a, b))
            busy.update((a, b))
    return kept[::-1], end[::-1]


def split(n, gates, width):
    rest, left = peel(gates, width)
    core, right = peel(mirror(n, rest), width)
    return mirror(n, core), left, right


def histories(n, gates):
    per_wire = [[] for _ in range(n)]
    for a, b in gates:
        per_wire[a].append(b)
        per_wire[b].append(a)
    return per_wire


def verify(case, raw):
    n, size, depth, axis, first, second, w, flips = case
    gates = read_gates(n, raw["nw"])
    require((raw["N"], raw["L"], raw["D"]) == (n, size, depth), "metadata")
    require(len(gates) == size, "wrong size")
    times = [0] * n
    for a, b in gates:
        times[a] = times[b] = 1 + max(times[a], times[b])
    require(max(times) == depth, "wrong depth")

    rows = [[grid(i, j) for j in range(16)] for i in range(n // 16)]
    require(sorted(sum(rows, [])) == list(range(n)), "invalid layout")
    require(all(a + b == n - 1 for line, other in zip(rows, reversed(rows))
                for a, b in zip(line, reversed(other))),
            "layout reflection")
    columns = list(zip(*rows))
    first_lines, second_lines = (columns, rows) if axis == "columns" else (rows, columns)
    check_pass(first_lines, gates[:first])
    check_pass(second_lines, gates[first:first + second])

    sub, join, tests, counts = reference(n, w)
    original = [(4 * a + k, 4 * b + k) for k in range(4) for a, b in sub[k in flips]] + join
    require(2 * w <= n, "overlapping ends")
    core, left, right = split(n, original, w)
    actual, lo, hi = split(n, gates[first + second:], w)
    require(histories(n, core) == histories(n, actual), "changed interior")
    for body, before, after in ((core, left, lo), (mirror(n, core), right, hi)):
        wires = run(tests, body)[:w]
        require(run(wires, before) == run(wires, after), "incorrect terminal edit")
    return counts


if __name__ == "__main__":
    for case in CASES:
        n, size, depth = case[:3]
        path = HERE / f"Sort_{n}_{size}_{depth}.json"
        raw = json.loads(path.read_text())
        print(path.name, verify(case, raw))
        if n == 224:
            for pos, reason in ((1660, "changed interior"), (-1, "incorrect terminal edit")):
                changed = raw["nw"].copy()
                changed[pos] = changed[pos - 1]
                try:
                    verify(case, dict(raw, nw=changed))
                except ValueError as error:
                    if str(error) != reason:
                        raise
                else:
                    raise ArithmeticError("corrupted circuit passed")
