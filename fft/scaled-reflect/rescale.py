"""Rebuild the signed, positive-exponent 1,024-point circuit and check it exactly."""
import collections
import io
from functools import cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "reflect-fft"))
import reflect
from reflect.matrix import check
from reflect.api import _decode, Plan

BASE = "930bf7d408db0ba474ad0cb9906f5a2fafe5fe246c56b698acdc62ba45db29a5"

def improve(slp, outputs):
    """Propagate local scale proposals and combine disjoint improvements."""
    rows = slp.splitlines()
    coeff = [0]
    users = collections.defaultdict(list)
    g = {}
    for row in rows:
        tag, *args = row.split()
        if tag == 'C':
            coeff.append(int(args[0]) if len(args) == 1 else None)
        if tag == 'D':
            coeff.append(None)
        if tag == 'F':
            x, y, k = map(int, args)
            i = 2049 + len(g)
            users[abs(x)].append(i)
            users[abs(y)].append(i)
            g[i] = (abs(x), abs(y), coeff[k])
    out = set(sum(outputs, ()))

    def attempt(i):
        _, _, k = g[i]
        if k is None or k == 0 or i in out:
            return
        d = {i: -k}
        stack = set(users[i])
        saving = 0
        while stack:
            v = min(stack)
            stack.remove(v)
            x, y, c = g[v]
            s = d.get(x, 0)
            t = d.get(y, 0)
            if c is None:
                if t and t != s and (abs(t - s) > 8):
                    return
                u = s
            else:
                saving += int(s + c == t) - int(c == 0)
                u = 0 if s == 0 or t == c else s
            if u:
                if v in out:
                    return
                d[v] = u
                stack.update(users[v])
        if saving > 0:
            return (saving, d)
    changes = {}
    used = set()
    for i in reversed(g):
        result = attempt(i)
        if result:
            _, d = result
            touches = set(d).union(*(users[j] for j in d))
            if touches.isdisjoint(used):
                used.update(touches)
                changes.update(d)
    print('scaled', len(changes))
    dest = []
    idx = 0
    ci = len(coeff)
    for row in rows:
        tag, *args = row.split()
        if tag == 'Y':
            break
        if tag != 'F':
            dest.append(row)
    defs = [('C', 0)] + [(r[0], *map(int, r.split()[1:])) for r in rows if r.startswith(('C ', 'D '))]

    @cache
    def adjusted(k, h):
        nonlocal ci
        if h == 0:
            return k
        op, *rest = defs[k]
        if op == 'D':
            parts = [adjusted(j, h) for j in rest]
        else:
            parts = [rest[0] + h] + rest[1:]
        dest.append(op + ' ' + ' '.join(map(str, parts)))
        ci += 1
        return ci - 1
    for i, row in enumerate((r for r in rows if r.startswith('F ')), 2049):
        x, y, k = map(int, row.split()[1:])
        s, t, u = (changes.get(abs(j), 0) for j in (x, y, i))
        if u != s:
            assert u + coeff[k] == t
            x, y = (y, x)
            power = u - s
        elif t == s:
            dest.append(row)
            continue
        elif coeff[k] is None:
            dest.append(f'F {x} {y} {adjusted(k, s - t)}')
            continue
        else:
            power = coeff[k] + s - t
        if power:
            dest.append(f'C {power}')
            idx = ci
            ci += 1
        else:
            idx = 0
        dest.append(f'F {x} {y} {idx}')
    dest.extend((r for r in rows if r.startswith('Y ')))
    slp = '\n'.join(dest) + '\n'
    ops, outputs = _decode(slp)
    m = sum((r.startswith('F ') and (not r.endswith(' 0')) for r in dest))
    print('fma', m, 'total', len(ops), 'flop', len(ops) + m, flush=True)
    return (slp, m)


def pack(slp):
    """Keep only live constant definitions, in dependency order."""
    lines = slp.splitlines()
    defs = [None] + [row for row in lines if row.startswith(('C ', 'D '))]
    ans = [lines[0]]
    used = {}

    @cache
    def remap(i):
        if i == 0:
            return 0
        row = defs[i]
        if row.startswith('D '):
            _, a, b = row.split()
            row = f'D {remap(int(a))} {remap(int(b))}'
        if row not in used:
            used[row] = len(used) + 1
            ans.append(row)
        return used[row]
    for row in lines[1:]:
        if row.startswith('F '):
            _, a, b, k = row.split()
            ans.append(f'F {a} {b} {remap(int(k))}')
        if row.startswith('Y '):
            ans.append(row)
    return '\n'.join(ans) + '\n'


def rebuild():
    f = reflect.plan(1024)
    assert f.sha256 == BASE and f.ops == 21838
    slp, best = f.slp, f.fma
    trajectory = []
    while True:
        candidate, count = improve(slp, f._outputs)
        if count >= best:
            break
        slp, best = candidate, count
        trajectory.append(best + f.ops)
    assert trajectory == [39781, 39425, 39260, 39136, 39122, 39118]
    slp = pack(slp)
    assert slp.encode("ascii") == (HERE / "hybrid.slp").read_bytes()
    ops, outputs = _decode(slp)
    assert outputs == f._outputs and len(ops) == f.ops
    depth = [0] * 2049
    for x, y, c in ops:
        depth.append(1 + max(depth[abs(x)], depth[y]))
    assert max(depth) == 28
    assert sum(abs(c) != 1 for x, y, c in ops) == best == 17280
    assert sum(r.startswith("F ") and r.endswith(" 0") for r in slp.splitlines()) == 4558
    return Plan(1024, False, "scaled", 4558, best, 28, slp, "", ops, outputs)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    p = rebuild()
    n, gates, width, cells = check(io.StringIO(p.slp))
    assert (n, gates, cells) == (1024, 21838, 4194304)
    print(p.sha256, cells, "coefficients verified")
