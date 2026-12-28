"""Check sparse ordered bilinear algorithms with a common divisor, exactly."""
from collections import defaultdict
from pathlib import Path
import json
import math
import sys

HERE = Path(__file__).resolve().parent


def require(p, msg):
    if not p:
        raise ValueError(msg)


def read(path):
    data = json.loads(Path(path).read_text())
    require(set(data) == {'n', 'rank', 'denominator', 'terms'}, 'algorithm schema')
    dims = data['n']
    require(type(dims) is list and len(dims) == 3 and
            all(type(k) is int and 1 <= k <= 64 for k in dims), 'shape')
    a, b, c = dims
    den, rank, terms = (data[k] for k in ('denominator', 'rank', 'terms'))
    require(type(den) is int and den > 0, 'coefficient domain')
    require(type(rank) is int and rank == len(terms) and rank > 0, 'rank')
    for term in terms:
        require(type(term) is list and len(term) == 3, 'factor count')
        for f, length in zip(term, (a*b, b*c, c*a)):
            require(type(f) is list and f, 'empty factor')
            prev = -1
            for i, x in f:
                require(type(i) is int and prev < i < length and type(x) is int and x,
                        'invalid, unsorted, or repeated coefficient')
                prev = i
    return (a, b, c), terms, den


def check(path):
    """Expand one output at a time. Omitted entries are exactly zero."""
    (a, b, c), terms, den = read(path)
    outputs = [[] for _ in range(c*a)]
    for left, right, out in terms:
        for k, z in out:
            outputs[k].append((left, right, z))
    for k, contributors in enumerate(outputs):
        observed = defaultdict(int)
        for left, right, z in contributors:
            for u, x in left:
                for v, y in right:
                    observed[u, v] += x * y * z
        col, row = divmod(k, a)
        for t in range(b):
            observed[row*b+t, t*c+col] -= den
        for (u, v), x in observed.items():
            require(x == 0, f'ordered coefficient A[{u}] B[{v}] C^t[{k}] differs by {x}/{den}')
    height = max(abs(x) for t in terms for f in t for _, x in f)
    return {'shape': f'{a}x{b}x{c}', 'rank': len(terms), 'denominator': den,
            'height': height, 'coefficients': (a*b*c)**2,
            'nonzero': sum(len(f) for t in terms for f in t)}


def apply(path, x, y):
    """A and B are flattened row-major arrays. Return the row-major output and divisor."""
    (a, b, c), terms, den = read(path)
    require(len(x) == a*b and len(y) == b*c, 'input shapes')
    out = [0] * (a*c)
    for u, v, w in terms:
        product = sum(z*x[i] for i, z in u) * sum(z*y[j] for j, z in v)
        for k, z in w:
            col, row = divmod(k, a)
            out[row*c+col] += z*product
    return out, den


if __name__ == '__main__':
    paths = sys.argv[1:] or sorted((HERE/'algorithms').glob('*.json'))
    require(bool(paths), 'no certificates')
    total = 0
    for path in paths:
        row = check(path)
        print(row, flush=True)
        total += row['coefficients']
    print('verified', len(paths), 'algorithms and', total, 'ordered coefficients')
