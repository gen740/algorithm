"""Necessary directions within the fixed Reflect short wire dictionary."""
import collections
import io
import random
import subprocess
from rescale import BASE, HERE, reflect
from reflect.matrix import parse

if not __debug__:
    raise RuntimeError("assertions required")

P = 998244353


def project():
    baseline = reflect.plan(1024)
    assert baseline.sha256 == BASE
    stream = baseline.slp
    n, l, w, m, ops, last, out = parse(io.StringIO(stream))
    z = pow(3, (P - 1) // n, P)
    assert pow(z, n // 2, P) == P - 1
    cs = []
    for a in m:
        if not a:
            v = 1
        elif a[0] is None:
            v = cs[a[1]] + cs[a[2]]
        else:
            v = pow(2, a[0], P)
            for k in a[1]:
                c = (pow(z, k, P) + pow(z, -k, P)) * pow(2, -1, P) % P
                v = v * pow(c, 1 if k > 0 else -1, P) % P
        assert v % P
        cs.append(v % P)
    rng = random.Random(716)
    points = [None] + [tuple((rng.randrange(P) for i in range(5))) for j in range(l * n)]
    for x, y, c in ops:
        points.append(tuple((((a if x > 0 else -a) + b * (cs[c] if y > 0 else -cs[c])) % P for a, b in zip(points[abs(x)], points[abs(y)]))))
    seen = {}
    for i, (x, y, v, *_) in enumerate(points[1:], 1):
        u = pow(v, -1, P)
        key = (x * u % P, y * u % P)
        assert key not in seen
        seen[key] = i
    print(baseline.policy, len(ops), len(seen) - l * n, 'dead', len(points) - 1 - len(set(last) | set(out)))
    return (points, ops, out, cs)


pts, ops, out, cs = project()
data = ''.join((f'{x * pow(z, -1, P) % P} {y * pow(z, -1, P) % P}\n' for x, y, z, _, _ in pts[1:]))
rows = subprocess.check_output([str(HERE / 'lines')], input=data, text=True)
alts = collections.defaultdict(list)
for row in rows.splitlines():
    i, j, k = map(int, row.split())
    a, b, c = (pts[i], pts[j], pts[k])
    if all((((a[0] * b[1] - b[0] * a[1]) * c[h] + (b[0] * c[1] - c[0] * b[1]) * a[h] + (c[0] * a[1] - a[0] * c[1]) * b[h]) % P == 0 for h in (2, 3, 4))):
        alts[i].append((j, k))
for i, (x, y, c) in enumerate(ops, 2049):
    assert tuple(sorted((abs(x), abs(y)))) in alts[i]
print('choices', collections.Counter(map(len, alts.values())))
adj = collections.defaultdict(list)
for i, pairs in alts.items():
    for j, k in pairs:
        adj[i].append((j, k))
        adj[j].append((i, k))
        adj[k].append((i, j))
# Bit i marks a missing wire in the experiment forbidding direction i.
lost = [0] * len(pts)
for i, (x, y, c) in enumerate(ops, 2049):
    lost[i] = 1 << i | (lost[abs(x)] | lost[abs(y)])
while True:
    n = 0
    for i in range(2049, len(pts)):
        w = lost[i]
        for a, b in adj[i]:
            w &= lost[a] | lost[b]
        w |= 1 << i
        if w != lost[i]:
            lost[i] = w
            n += 1
    print('changes', n)
    if n == 0:
        break
must = 0
for i in out:
    must |= lost[i]
print('essential', must.bit_count())
assert must.bit_count() == len(ops) == 21838
