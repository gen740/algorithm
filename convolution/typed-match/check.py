"""Check the archived automata, arbitrary stream length and length-four convolution."""
import csv
from hashlib import sha256
from itertools import combinations_with_replacement, permutations, product
from math import gcd, lcm
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1] / "benchmarks"))
from products import cubic, schedule

pairs = [(0, 0), (0, 2), (0, 1), (2, 2), (2, 1), (1, 1)]


def weights(code):
    return [code[i]*code[j] for i, j in pairs]


old = weights((19, 5, 18))
new = weights((7, 5, 6))
assert [v % 6 for v in old] == [v % 6 for v in new]
assert 2*min(new) > max(new) and len(set(new)) == 6


def decode(s, w):
    return 0 if s == 0 else 1+w.index(s) if s in w else 7+s % 6


def advance(q, i):
    if q == 0:
        return i+1
    residue = old[q-1] if q <= 6 else q-7
    return 7+(residue+old[i]) % 6


# Exhaustion of the joint transition graph, without a bound on word length.
tab = here / "joint.tsv"
assert sha256(tab.read_bytes()).hexdigest() == "8606b866e2d84fe92c493bf9d0c5929e8aeeb89bbd16620bccb34a1a7c3e3f1b"
with tab.open() as f:
    machines = [(list(map(int, r["labels"])), [list(map(int, row)) for row in r["operation"].split()])
                for r in csv.DictReader(f, delimiter="\t")]
assert len(machines) == 67
seen = {0: (0,)*67}
queue = [0]
for q in queue:
    for i in range(6):
        target = advance(q, i)
        vec = tuple(op[s][labels[i]] for (labels, op), s in zip(machines, seen[q], strict=True))
        if target not in seen:
            queue.append(target)
            seen[target] = vec
        assert seen[target] == vec
assert len(set(seen.values())) == len(seen) == 13


def preserves(w):
    # A single match cannot coincide with a sum of two or more.
    if len(set(w)) != 6:
        return False
    g = gcd(*w)
    if not any(all((k*(x//g)-y) % 6 == 0 for x, y in zip(w, old)) for k in range(6)):
        return False
    sums = {0}
    for n in range(max(w)+1):
        if n in sums:
            for x in w:
                if n and n+x in w:
                    return False
                sums.add(n+x)
    return True


assert preserves(old) and preserves(new)
assert decode(95+2*90, old) == decode(11*25, old)
# Keep the arbitrary-length answers and add the original task for up to r paths.
# A missing path contributes zero. Its position never enters the answer.
costs = [i+j for i, j in pairs]
tasks = []
for r in range(1, 5):
    rows = []
    for xs in combinations_with_replacement(range(6), r):
        values = [costs[i] for i in xs]
        rows.append((xs, (min(values), values.count(min(values)))))
    tasks.append(rows)


def capacity(w):
    answers = {}
    for r, rows in enumerate(tasks):
        for xs, output in rows:
            key = sum(w[i] for i in xs)
            if answers.setdefault(key, output) != output:
                return r
    return len(tasks)


assert capacity(old) == 4 and capacity(new) == 1
assert new[0]+new[2] == 2*new[1] == 84
best = {}
for code in sorted(permutations(range(1, 20), 3), key=max):
    w = weights(code)
    if preserves(w):
        for r in range(1, capacity(w)+1):
            best.setdefault(r, code)
assert [max(best[r]) for r in range(1, 5)] == [7, 12, 18, 19]
print("first encodings by cost capacity", best)

# Clear all denominators before the 65,536 replays. Count products of left
# and right forms only. The remaining operations include scaling by constants.
terms = cubic()
scale = lcm(*(v.denominator for term in terms for row in term for v in row))
run = schedule(terms, cast=lambda x: int(scale*x))
arrays = list(product((7, 5, 6, 0), repeat=4))
lookup = {x: i for i, x in enumerate(new)}
for a, b in product(arrays, repeat=2):
    states, scores = [0]*7, [0]*7
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if x*y:
                states[i+j] = advance(states[i+j], lookup[x*y])
                scores[i+j] += x*y
    assert run(a, b) == [s*scale**3 for s in scores]
    assert states == [decode(s, new) for s in scores]
print("67 outputs, 13 states, 78 transitions, 65536 array pairs")
