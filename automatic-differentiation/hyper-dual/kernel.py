"""CPU float64 hyper-dual product. Requires NumPy. No compilation required."""
import ctypes as ct
from math import frexp, ldexp
import sys

import numpy as np

from formulas import nine_graph, seven_graph


def _inputs(args):
    if len(args) != 8:
        raise ValueError("expected A,Ax,Ay,Axy,B,Bx,By,Bxy")
    if any(np.asarray(x).dtype != np.float64 or np.ndim(x) != 2 for x in args):
        raise TypeError("matrices must be two-dimensional float64")
    arrays = tuple(np.require(x, requirements=['C', 'A']) for x in args)
    m, k = arrays[0].shape
    n = arrays[4].shape[1]
    if (min(m, k, n) < 1 or max(m, k, n) >= 2**31
            or any(x.shape != (m, k) for x in arrays[:4])
            or any(x.shape != (k, n) for x in arrays[4:])):
        raise ValueError("incompatible or unsupported dimensions")
    return arrays


def _numpy_gemm(a, b, acc=None):
    if acc is None:
        return a @ b
    acc += a @ b
    return acc


def _numpy_mix(a, x, b, y):
    return x*a + y*b


def _numpy_max(a):
    return float(np.abs(a).max())


def _accelerate():
    lib = ct.CDLL('/System/Library/Frameworks/Accelerate.framework/Accelerate')
    ptr, stride, num, dbl = ct.c_void_p, ct.c_long, ct.c_int, ct.c_double
    scale = ct.POINTER(dbl)
    blas = lib.cblas_dgemm
    blas.argtypes = (num,)*6 + (dbl, ptr, num, ptr, num, dbl, ptr, num)
    blas.restype = None
    mixer = lib.vDSP_vsmsmaD
    mixer.argtypes = (ptr, stride, scale, ptr, stride, scale, ptr, stride, ct.c_ulong)
    mixer.restype = None
    maximum = lib.vDSP_maxmgvD
    maximum.argtypes = (ptr, stride, scale, ct.c_ulong)
    maximum.restype = None

    def gemm(a, b, acc=None):
        m, k = a.shape
        n = b.shape[1]
        out = np.empty((m, n)) if acc is None else acc
        # CblasRowMajor, CblasNoTrans, CblasNoTrans
        blas(101, 111, 111, m, n, k, 1., a.ctypes.data, k, b.ctypes.data, n,
             float(acc is not None), out.ctypes.data, n)
        return out

    def mix(a, x, b, y):
        out = np.empty_like(a)
        mixer(a.ctypes.data, 1, ct.byref(dbl(x)), b.ctypes.data, 1,
              ct.byref(dbl(y)), out.ctypes.data, 1, a.size)
        return out

    def maxabs(a):
        out = dbl()
        maximum(a.ctypes.data, 1, ct.byref(out), a.size)
        return out.value

    return gemm, mix, maxabs


_gemm, _mix, _maxabs = (_accelerate() if sys.platform == 'darwin' else
                        (_numpy_gemm, _numpy_mix, _numpy_max))


def _shift(a, b, e, f):
    shifts = [frexp(x)[1] - frexp(y)[1] for x, y in ((a, b), (e, f)) if x and y]
    return min(shifts, default=0)


def nine(*args):
    return nine_graph(_inputs(args), _gemm)


def _balanced(parts, gemm, centered=False):
    a, b, c, _, e, f, g, _ = parts
    A, B, C, E, F, G = map(_maxabs, (a, b, c, e, f, g))
    ix = _shift(A, B, E, F)
    iy = _shift(A, C, E, G)
    if max(abs(ix), abs(iy), abs(ix + iy)) > 1020:
        raise FloatingPointError("scale outside safe binary64 range, use exact()")
    p, x, y, z = seven_graph(parts, ldexp(1., ix), ldexp(1., iy), _mix, gemm, centered=centered)
    if not (B or F):
        x.fill(0)
    if not (C or G):
        y.fill(0)
    return p, x, y, z


def seven(*args):
    """Fast path for finite, dense matrices with moderate internal dynamic range."""
    return _balanced(_inputs(args), _gemm)


def _groups(profiles, span):
    # Group contiguous coordinates only. Never change the contracting order.
    def split(i, j):
        if j-i > 1 and any(v[i:j].max() > span*v[i:j].min() for v in profiles):
            mid = (i+j)//2
            yield from split(i, mid)
            yield from split(mid, j)
        else:
            yield slice(i, j)
    return list(split(0, len(profiles[0])))


def _profile(mats, axis):
    return [np.maximum(x.max(axis=axis), -x.min(axis=axis)) for x in mats]


def partition(parts, span=4096):
    left, right = parts[:3], parts[4:7]
    rows = _groups(_profile(left, 1), span)
    cols = _groups(_profile(right, 0), span)
    inner = _groups(_profile(left, 0) + _profile(right, 1), span)
    return rows, cols, inner


def adaptive(*args, span=4096, max_blocks=4096, centered=False):
    """Split free and contraction axes. The block cap fails explicitly."""
    parts = _inputs(args)
    if not np.isfinite(span) or span < 1:
        raise ValueError("span must be finite and >= 1")
    rows, cols, inner = partition(parts, span)
    blocks = len(rows)*len(cols)*len(inner)
    if blocks > max_blocks:
        raise ValueError("too many blocks, use nine() or exact()")
    if blocks == 1:
        return _balanced(parts, _gemm, centered)
    result = tuple(np.empty((parts[0].shape[0], parts[4].shape[1])) for _ in range(4))
    for row in rows:
        for col in cols:
            for index, k in enumerate(inner):
                tile = tuple(np.ascontiguousarray(x[row, k]) for x in parts[:4])
                tile += tuple(np.ascontiguousarray(x[k, col]) for x in parts[4:])
                for dest, src in zip(result, _balanced(tile, _gemm, centered)):
                    if index == 0:
                        dest[row, col] = src
                    else:
                        dest[row, col] += src
    return result


def exact(*args):
    """Exact binary64 inputs, arbitrary-precision integer products, one final rounding."""
    from fractions import Fraction

    def pack(mats):
        # A common denominator per side preserves all linear combinations.
        pairs = [[float(v).as_integer_ratio() for v in a.flat] for a in mats]
        scale = max(den for row in pairs for _, den in row)
        arrays = [np.array([n*(scale//d) for n, d in row], dtype=object).reshape(a.shape)
                  for row, a in zip(pairs, mats)]
        return arrays, scale

    parts = _inputs(args)
    left, lscale = pack(parts[:4])
    right, rscale = pack(parts[4:])
    def mix(a, x, b, y):
        # Keep integer intermediates, including the two half-sums.
        denom = max(x.denominator, y.denominator)
        t = int(x*denom)*a + int(y*denom)*b
        return t if denom == 1 else t // denom

    out = seven_graph(left + right, Fraction(1), Fraction(1), mix, _numpy_gemm)
    return tuple(np.array([v / (lscale*rscale) for v in a.flat],
                          dtype=np.float64).reshape(a.shape) for a in out)
