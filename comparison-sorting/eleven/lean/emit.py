# SPDX-License-Identifier: Apache-2.0
"""Turn a public comparison program into untrusted Lean proof terms."""
from pathlib import Path
import sys


def descend(rows, a, b):
    n = len(rows)
    rows = [r | (1 << b) | rows[b] if i == a or r >> a & 1 else r
            for i, r in enumerate(rows)]
    cols = [sum(((r >> i) & 1) << j for j, r in enumerate(rows)) for i in range(n)]
    flip = sum(x.bit_count()**2 - y.bit_count()**2 for x, y in zip(rows, cols)) > 0
    if flip:
        rows, cols = cols, rows
    def score(i):
        return (cols[i].bit_count(), -rows[i].bit_count(),
                sum(rows[j].bit_count() for j in range(n) if cols[i] >> j & 1),
                sum(cols[j].bit_count() for j in range(n) if rows[i] >> j & 1), i)
    perm = sorted((i for i in range(n) if (rows[i] | cols[i]).bit_count() < n-1),
                  key=score)
    inv = [perm.index(i) if i in perm else 15 for i in range(n)]
    bits = lambda xs: sum(x << (4*i) for i, x in enumerate(xs))
    link = f'⟨{str(flip).lower()},{bits(perm)},{bits(inv)}⟩'
    return tuple(sum(((rows[i] >> j) & 1) << k for k, j in enumerate(perm))
                 for i in perm), link


def emit(path, cap, label, out):
    data = iter(bytes.fromhex(path.read_text()))
    memo = {}
    def node(rows, h):
        if not rows:
            return 'Eleven.empty', 1, 0, 0
        if (rows, h) in memo:
            return memo[rows, h]
        if h == 0:
            raise ValueError("height exceeded")
        a, b = divmod(next(data), 16)
        left, ld = descend(rows, a, b)
        right, rd = descend(rows, b, a)
        l, wl, cl, hl = node(left, h-1 if h else None)
        r, wr, cr, hr = node(right, h-1 if h else None)
        w, c, depth = wl+wr, wl+wr+cl+cr, 1+max(hl, hr)
        name = f'{label}{len(memo)+1}'
        mask = sum(((rows[i] >> j) & 1) << (j*(j-1)//2+i)
                   for j in range(len(rows)) for i in range(j))
        shape = f'⟨{len(rows)},{mask}⟩'
        print(f'theorem {name} : Upper {shape} {w} {c} {depth} :=\n'
              f'  combine {l} {r} {shape} {a} {b} {ld} {rd} (by decide +kernel)', file=out)
        memo[rows, h] = name, w, c, depth
        return memo[rows, h]
    print(node((0,)*11, cap))
    if next(data, None) is not None:
        raise ValueError("trailing instructions")


if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'programs'
    with Path('Witnesses.lean').open('w') as out:
        print('import Eleven\nnamespace Eleven\nset_option maxHeartbeats 4000000',file=out)
        emit(folder/'11.hex', None, 'mean', out)
        emit(folder/'11h26.hex', 26, 'cap', out)
        print('end Eleven',file=out)
