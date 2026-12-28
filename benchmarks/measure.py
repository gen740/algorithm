"""Reproducible CPU comparisons. See README.md for layout and timing boundaries."""
import argparse
import csv
import random
import sys
import time

import numpy as np

from products import affine, cubic, multicomplex, schedule, triple, windows
import kernel as hd

mm, mix = hd._gemm, hd._mix


def affine5(a, b):
    A, B, C, E, F, G = map(hd._maxabs, (*a, *b))
    x, y = hd._shift(A, B, E, F), hd._shift(A, C, E, G)
    if max(abs(x), abs(y), abs(x+y)) > 1020:
        raise FloatingPointError("unsupported scales")
    return affine(a, b, mm, mix, 2.**x, 2.**y)


def affine7(a, b):
    a, x, y = a
    e, f, g = b
    return mm(a, e), mm(x, e, mm(a, f)), mm(y, e, mm(a, g)), mm(x, g, mm(y, f))


def direct(a, b, count, rule):
    out = []
    for k in range(count):
        val = None
        for i, x in enumerate(a):
            j = rule(i, k)
            if 0 <= j < len(b):
                val = mm(x, b[j], val)
        out.append(val)
    return out


def via21(a, b):
    p = hd.seven(*a[:4], *b[:4])
    q = hd.seven(*a[:4], *b[4:])
    r = hd.seven(*a[4:], *b[:4])
    return list(p)+[x+y for x, y in zip(q, r)]


def complex3(a,b):
    def trans(v):
        a,b,c,d=[v[i]+1j*v[i+1] for i in range(0,8,2)]
        p,q,s,t=a+1j*b,a-1j*b,c+1j*d,c-1j*d
        return p+1j*s,p-1j*s,q+1j*t,q-1j*t
    p,q,r,s=[x@y for x,y in zip(trans(a),trans(b))]
    x,y,z,w=p+q,r+s,p-q,r-s
    return [f.copy() for v in ((x+y)*.25,(x-y)*(-.25j),(z+w)*(-.25j),(z-w)*(-.25)) for f in (v.real,v.imag)]


def packed(a, b):
    # One m x 4k by 4k x 4n product. Read the result through a strided view.
    x = np.concatenate(a, axis=1)
    y = np.concatenate([np.concatenate(b[i:i+4], axis=1) for i in range(4)], axis=0)
    v = mm(x, y)
    return v.reshape(len(x), 4, -1).swapaxes(0, 1)


def grouped(a, b):
    # Four m x k by k x 4n products. Reuse one packed stream across taps.
    data = np.concatenate(b, axis=1)
    n = b.shape[-1]
    val = None
    for i, x in enumerate(a):
        row = np.ascontiguousarray(data[:, i*n:(i+4)*n])
        val = mm(x, row, val)
    return val.reshape(len(a[0]), 4, -1).swapaxes(0, 1)


def filter_direct(a, b):
    return direct(a, b, 4, lambda i, k: i+k)


def spatial_first(fn):
    def derivative(x, y):
        return np.stack(fn(x, y))
    op = schedule(windows(), derivative, mix, float)

    def run(a, b):
        return [field for window in op(a, b) for field in window]
    return run


def ad_first(conv, five):
    # Apply the same graph to entire signals. The product now returns 4 windows.
    def product(x, y, acc=None):
        v = np.asarray(conv(x, y))
        if acc is None:
            return v
        acc += v
        return acc

    def run(a, b):
        a, b = a.swapaxes(0, 1), b.swapaxes(0, 1)
        if five:
            fields = affine(a, b, product, lambda x, u, y, v: x*u+y*v, 1., 1.)
        else:
            x, u, v = a
            y, r, s = b
            fields = (product(x, y), product(u, y, product(x, r)),
                      product(v, y, product(x, s)), product(u, s, product(v, r)))
        return [field[i] for i in range(4) for field in fields]
    return run


def cases():
    for n in (4, 7):
        yield 'taylor' if n == 4 else 'cubic', (4,), (4,), {
            'direct': lambda a, b, n=n: direct(a, b, n, lambda i, k: k-i),
            'table7': schedule(cubic(), mm, mix, float, n)}
    yield 'multicomplex', (8,), (8,), {
        'repeat27': schedule(multicomplex(3, True), mm, mix, float),
        'state12': schedule(multicomplex(3), mm, mix, float),
        'complex4': complex3}
    yield 'affine', (3,), (3,), {'direct7': affine7, 'scaled5': affine5}
    yield 'triple', (8,), (8,), {
        'direct27': lambda a, b: direct(a, b, 8, lambda i, k: k^i if i & k == i else -1),
        'nested21': via21,
        'shared16': lambda a, b: triple(a, b, mm, mix, lambda x, y: x/y)}
    win = schedule(windows(), mm, mix, float)
    yield 'fir', (4,), (7,), {
        'direct16': filter_direct, 'packed': packed, 'grouped': grouped, 'table7': win}
    yield 'fir_ad', (4, 3), (7, 3), {
        'direct112': ad_first(filter_direct, False),
        'packed112': ad_first(packed, False),
        'packed80': ad_first(packed, True),
        'only_ad80': ad_first(filter_direct, True),
        'only_fir49': spatial_first(affine7),
        'both35': spatial_first(affine5),
        'reverse35': ad_first(win, True)}


def benchmark(writer, case, shape_a, shape_b, methods, size, seed, reps):
    rng = np.random.default_rng(seed)
    order = random.Random(seed + size)
    m, k, n = (size,)*3 if size else (3, 5, 7)
    a = rng.standard_normal((*shape_a, m, k))
    b = rng.standard_normal((*shape_b, k, n))
    a.flags.writeable = b.flags.writeable = False
    ref = next(iter(methods.values()))(a, b)
    errors = {}
    for name, fn in methods.items():
        result = fn(a, b)
        assert len(result) == len(ref)
        err = 0.
        for y, x in zip(result, ref):
            x, y = np.asarray(x), np.asarray(y)
            assert x.shape == y.shape == (m, n)
            delta = np.max(np.abs(x-y))/np.max(np.abs(x))
            if not np.isfinite(delta) or delta > 1.e-10:
                raise ValueError((case, name, delta))
            err = max(err, float(delta))
        errors[name] = err
        del result
    del ref
    names = list(methods)
    for rep in range(reps):
        order.shuffle(names)
        for i, name in enumerate(names):
            start = time.perf_counter_ns()
            out = methods[name](a, b)
            ns = time.perf_counter_ns()-start
            del out
            writer.writerow([case, size, seed, rep, i, name, ns, errors[name]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sizes', nargs='+', type=int, default=[256, 512, 768])
    ap.add_argument('--cases', nargs='+', default=[])
    ap.add_argument('--reps', type=int, default=3)
    ap.add_argument('--seeds', nargs='+', type=int, default=[477, 1038, 1995])
    args = ap.parse_args()
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('case size seed rep order method ns error'.split())
    for case, sa, sb, variants in cases():
        if args.cases and case not in args.cases:
            continue
        benchmark(writer, case, sa, sb, variants, 0, 11, 0)
        for size in args.sizes:
            if not 1 <= size <= 4096:
                raise ValueError(size)
            for seed in args.seeds:
                benchmark(writer, case, sa, sb, variants, size, seed, args.reps)
            sys.stdout.flush()


if __name__ == '__main__':
    main()
