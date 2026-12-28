"""Compare with the nine-term definition over exact rationals, not a BLAS reference."""
from fractions import Fraction as F
import json

import numpy as np

import kernel as hd
from formulas import seven_graph


def oracle(parts):
    a, b, c, d, e, f, g, h = (np.vectorize(F, otypes=[object])(v) for v in parts)
    outputs = a@e, b@e + a@f, c@e + a@g, d@e + c@f + b@g + a@h
    return tuple(np.asarray(v, dtype=np.float64) for v in outputs)


def raw(*parts):
    return seven_graph(parts, 1., 1., hd._numpy_mix, hd._numpy_gemm)


def centered(*args):
    return hd.adaptive(*args, centered=True)


def error(out, ref):
    return max(float(np.max(np.abs(y-x))/np.max(np.abs(x))) for x, y in zip(ref, out))


def random_tests():
    rng = np.random.default_rng(9231)
    methods = [raw, hd.nine, hd.seven, hd.adaptive, centered, hd.exact]
    for case in ('normal', 'small', 'independent'):
        peaks = {f.__name__: 0.0 for f in methods}
        for rep in range(32):
            m, k, n = [(5, 5, 5), (4, 7, 3)][rep % 2]
            shifts = dict(normal=[0]*8, small=[0,-70,10,-60]*2,
                          independent=rng.integers(-120, 121, 8))[case]
            x = [np.ldexp(rng.standard_normal((m,k) if i < 4 else (k,n)), int(s))
                 for i, s in enumerate(shifts)]
            ref = oracle(x)
            for fn in methods:
                got = fn(*x)
                assert all(np.isfinite(t).all() for t in got)
                peaks[fn.__name__] = max(peaks[fn.__name__], error(got, ref))
        assert peaks['exact'] == 0
        assert max(peaks['seven'], peaks['adaptive'], peaks['centered'], peaks['nine']) < 1e-12
        print(case, json.dumps(peaks))


def regression_tests():
    scalar = [np.array([[float(v)]]) for v in (1e16,1,0,0,1,0,0,0)]
    diagonal = [np.diag((v.item(), float(w)))
                for v, w in zip(scalar, (1,1e16,0,0,1,0,0,0))]
    inner = [np.array([[1e16, 0.]]), np.array([[1., 1e16]]),
             np.zeros((1, 2)), np.zeros((1, 2)),
             np.array([[1.], [0.]]), *(np.zeros((2, 1)) for _ in range(3))]
    cancel = [np.array([[float(v)]]) for v in (1,1,0,0,1,-1+2.**-53,0,0)]
    for label, args in [('scalar', scalar), ('diagonal', diagonal),
                        ('inner', inner), ('cancel', cancel)]:
        ref = oracle(args)
        exact = hd.exact(*args)
        assert all(np.array_equal(x,y) for x,y in zip(exact, ref))
        if label != 'cancel':
            assert all(np.array_equal(x,y) for x,y in zip(hd.adaptive(*args), ref))
        samples = {fn.__name__: float(fn(*args)[1][0,0])
                   for fn in (raw, hd.seven, hd.adaptive, centered, hd.nine, hd.exact)}
        print(label, json.dumps(samples))
    # The true derivative is nonzero even though two almost equal terms cancel.
    assert hd.exact(*cancel)[1].item() == 2.**-53
    assert centered(*cancel)[1].item() == 2.**-53
    # Residual counterexample: changing just the order is not a guarantee.
    cancel[1][0, 0] = 0.75
    cancel[5][0, 0] = -0.75 + 2.**-53
    assert hd.exact(*cancel)[1].item() == 2.**-53
    print("remaining cancellation", centered(*cancel)[1].item(), hd.exact(*cancel)[1].item())
    assert len(hd.partition(inner)[2]) == 2
    try:
        hd.adaptive(*inner, max_blocks=1)
    except ValueError:
        pass
    else:
        raise AssertionError("block cap ignored")

    # Extreme exponents. All reference outputs remain representable.
    extreme = [np.array([[float(v)]]) for v in (2.**800,2.**-800,0,0,1,0,0,0)]
    assert hd.exact(*extreme)[1].item() == 2.**-800
    try:
        hd.seven(*extreme)
    except FloatingPointError:
        pass
    else:
        raise AssertionError("unsafe scale accepted")

    # All three axes split, strided inputs, arbitrary rectangular shapes.
    rng = np.random.default_rng(531)
    arrays = [rng.standard_normal((6, 10) if i < 4 else (5, 8))[:, ::2]
              for i in range(8)]
    arrays[0][:3, :] *= 2.**18
    arrays[2][:, 2:] *= 2.**-17
    arrays[4][:, :2] *= 2.**21
    original = [x.copy() for x in arrays]
    rows, cols, inner = hd.partition(arrays)
    assert min(map(len, (rows, cols, inner))) > 1
    calls = []
    gemm = hd._gemm
    def count(a, b, acc=None):
        calls.append(a.size * b.shape[1])
        return gemm(a, b, acc)
    try:
        hd._gemm = count
        out = hd.adaptive(*arrays)
    finally:
        hd._gemm = gemm
    assert sum(calls) == 7*6*5*4
    assert len(calls) == 7*len(rows)*len(cols)*len(inner)
    assert error(out, oracle(arrays)) < 1e-12
    assert all(np.array_equal(u,v) for u,v in zip(original, arrays))
    print("3-axis split:", len(calls), "GEMMs,", sum(calls), "bilinear products")


if __name__ == '__main__':
    regression_tests()
    random_tests()
