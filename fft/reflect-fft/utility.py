"""Count scalar FFT operations. Only add, sub and fma consume input values.

Scalar deliberately has no binary operators. Signs and permutations are free.
Plain floats are input-independent coefficients, including ratios such as 1/t.
"""

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import cache


@dataclass(frozen=True, slots=True)
class Scalar:
    value: float

    def __neg__(self) -> "Scalar":
        return Scalar(-self.value)


type Samples = tuple[Scalar, ...]
type Pair = tuple[Scalar, Scalar]
type Four = tuple[Scalar, Scalar, Scalar, Scalar]
type Axis = tuple[Scalar, Scalar, float]  # a ± scale*b
type Edge = tuple[Axis, Scalar, Scalar]
type Head = tuple[Scalar, Scalar, Scalar, Scalar, int, int]
type Corrected = tuple[None, Scalar, None, Scalar, int, Scalar, Scalar]
type Odd = Four | Corrected
type RealBins = dict[int, tuple[Axis, Axis]]
type OddBins = dict[int, Odd]
type RealPart = tuple[Edge, RealBins]
type PairedPart = tuple[Head, OddBins]


type Band = tuple[int, Four, Four]  # frequency k, real outputs, imaginary outputs


@dataclass(frozen=True, slots=True)
class Split:
    n: int
    even: RealBins
    odd: OddBins
    even_edge: Edge
    odd_edge: Head


_ops = 0


def measure(
    transform: Callable[[Sequence[complex]], list[complex]], x: Sequence[complex]
) -> tuple[list[complex], int]:
    global _ops
    _ops = 0
    output = transform(x)
    return output, _ops


def add(a: Scalar, b: Scalar) -> Scalar:
    global _ops
    _ops += 1
    return Scalar(a.value + b.value)


def sub(a: Scalar, b: Scalar) -> Scalar:
    global _ops
    _ops += 1
    return Scalar(a.value - b.value)


def fma(t: float, x: Scalar, y: Scalar) -> Scalar:
    global _ops
    _ops += 1
    return Scalar(math.fma(t, x.value, y.value))


def pack(a: Scalar, b: Scalar) -> complex:
    return complex(a.value, b.value)


def samples(x: Sequence[complex]) -> list[Pair]:
    if len(x) == 0 or len(x) & (len(x) - 1):
        raise ValueError("expected a power of two")
    return [(Scalar(z.real), Scalar(z.imag)) for z in x]


def lanes(x: Sequence[complex]) -> tuple[Samples, Samples]:
    values = samples(x)
    return tuple(a for a, _ in values), tuple(b for _, b in values)


COS45 = math.sqrt(0.5)


@cache
def angle(n: int, k: int) -> tuple[float, float]:
    theta = math.tau * k / n
    return math.tan(theta), math.cos(theta)


@dataclass(frozen=True, slots=True)
class Rotation:
    t: float
    c: float
    cot: float
    correction: float
    sec2: float
    sin: float
    cos_over_t: float

    def inputs(self, values: Odd, first: bool = True) -> tuple[Pair, Pair, bool]:
        if len(values) == 4:
            x, y, z, w = values
            return (x, y), (z, w), True
        t = self.t
        # At the quarter frequency x = sign*w + 2*a and z = -sign*y + 2*b.
        _, y, _, w, sign, a, b = values
        if first:
            s = fma(sign * t, y, w)
            return (fma(2, a, s if sign == 1 else -s), y), (fma(-2 * t, b, s), w), False
        s = fma(-sign * t, w, y)
        return (fma(-2 * t, a, s), y), (fma(2, b, -s if sign == 1 else s), w), False


@cache
def rotation(n: int, k: int) -> Rotation:
    """Reflect uses these constants only for interior angles (k > 0)."""
    t, c = angle(n, k)
    return Rotation(t, c, 1 / t, t + 1 / t, 1 + t * t, c * t, c / t)


def butterfly(a: Scalar, b: Scalar, scale: float = 1.0) -> Pair:
    """An open butterfly (a, b, scale) costs nothing until we ask for a ± scale*b."""
    return fma(scale, b, a), fma(-scale, b, a)


def edge_outputs(
    total: Scalar, even: Scalar, diff: Scalar, odd: Scalar, c: float, scale: float, side: int = 1
) -> Four:
    """Boundary version of the two butterflies in dft.bands.

    total = E1 + E2, c*diff = O1 - O2. The retained (even, scale*odd)
    is (E1, O1) for side +1 or (E2, O2) for side -1.
    """
    base = fma(-side * c, diff, total)
    sum_plus = fma(2 * scale, odd, base)
    sum_minus = fma(2, total, -sum_plus)
    diff_plus = fma(2, even, -base) if side == 1 else fma(-2, even, base)
    diff_minus = fma(-2 * c, diff, diff_plus)
    return sum_plus, sum_minus, diff_plus, diff_minus


def odd_bins(R: Four, I: Four) -> tuple[Four, Four]:
    # (Re B, -Im C, Im B, Re C) at k and its reflected frequency.
    return (R[0], -I[2], I[0], R[2]), (R[1], I[3], -I[1], R[3])


def root_edges(real: Split, imag: Split) -> tuple[list[complex], Band]:
    n = real.n
    # DC, quarter turns and the pi/4 rotation.
    r = n // 4
    out = [0j] * n
    ax, a, b = real.even_edge
    bx, c, d = imag.even_edge
    i, j = butterfly(*ax)
    k, l = butterfly(*bx)
    m, o, p, q = restore_edges(real.odd_edge)
    u, v, w, z = restore_edges(imag.odd_edge)
    out[0], out[2 * r] = map(pack, butterfly(i, m), butterfly(k, u))
    out[r], out[3 * r] = map(pack, butterfly(j, -w), butterfly(l, p))
    R = edge_outputs(sub(a, d), a, add(o, z), o, COS45, COS45)
    I = edge_outputs(add(c, b), c, sub(v, q), v, COS45, COS45)
    return out, (n // 8, R, I)


def restore_edges(H: Head) -> Four:
    # Restore DC and Nyquist for B and C from one retained bin each.
    b, a, c, d, f, g = H
    B = (b, fma(2, a, -b))
    C = (c, fma(-2, d, c))
    i, j = int(f < 0), int(f * g < 0)
    return B[i], B[1 - i], C[j], C[1 - j]


def paired_edges(left: Split, right: Split, f: int) -> tuple[Head, Corrected, Band]:
    # f selects DC (+1) or Nyquist (-1). g tracks the relative side of C.
    (x, y, t), a, b = left.even_edge
    (z, w, u), c, d = right.even_edge
    i, j, l, m, _, g = left.odd_edge
    k, o, p, q, _, _ = right.odd_edge
    s = add(i, k)
    lo, hi = fma(2, j, -s), fma(-2, o, s)
    s = sub(l, p)
    L, M = (fma(-2, m, s), fma(2, q, s))[::g]
    e, h1 = fma(g * t, y, x), fma(-g * u, w, z)
    s = add(e, h1)
    P = fma(2 * u, w, s) if g == 1 else fma(2 * t, y, s)
    Q = fma(2, x, -s) if g == 1 else fma(-2, z, s)
    v = fma(f, lo, P)
    retained = fma(2, e, -v) if g == 1 else fma(-2, h1, v)
    G = fma(2 * f, k, v), P, retained, lo if f * g == -1 else -lo, f, -g
    mid = None, -L, None, Q, g, h1 if g == 1 else e, p if g == 1 else l
    re = edge_outputs(add(a, c), a, hi, i, COS45, COS45)
    im = edge_outputs(add(b, d), b if g == 1 else d, M, l if g == 1 else p, COS45, COS45, g)
    return G, mid, (left.n // 8, re, im)


def real_base(x: Samples) -> RealPart:
    if len(x) == 4:
        a, b = butterfly(x[0], x[2])
        c, d = butterfly(x[1], x[3])
        return ((a, c, 1), b, d), {}
    a, b = butterfly(x[0], x[4])
    c, d = butterfly(x[2], x[6])
    u, v = add(x[1], x[5]), sub(x[7], x[3])
    s = add(u, v)
    l, m = fma(2, x[3], s), fma(-2, x[5], s)
    return ((add(a, c), l, 1), sub(a, c), fma(2, u, -l)), {
        1: ((b, m, COS45), (d, fma(-2, v, m), COS45))
    }


def parity(a: Scalar, b: Scalar, c: Scalar, d: Scalar, sign: int) -> Four:
    x, y = add(a, b), sub(c, d)
    s = add(x, y)
    return x, y, fma(-2, b, s), fma(2, d, s) if sign == 1 else fma(-2, c, s)


def paired_base(X: Samples, Y: Samples, f: int) -> PairedPart:
    """Four- and eight-point paired bases (13 and 44 operations)."""
    if len(X) == 4:
        a, b, r, p = parity(X[0], X[2], Y[2], Y[0], 1)
        c, d, i, q = parity(X[1], X[3], Y[3], Y[1], -1)
        s = fma(-f, q, p)
        return (fma(2 * f, c, s), p, fma(2, a, -s), q if f == 1 else -q, f, 1), {
            1: (None, -i, None, r, 1, -b, -d)
        }

    # Eight points. The even samples supply the DC and Nyquist operands.
    a, b, r, p = parity(X[0], X[4], Y[0], Y[4], 1)
    c, d, i, q = parity(X[2], X[6], Y[2], Y[6], -1)
    s = sub(p, q)
    B, C = fma(2, c, s), fma(2, a, -s)

    # Share the odd samples between the quarter turn and the two diagonals.
    x, y = add(X[1], X[7]), add(X[3], X[5])
    u, v = sub(Y[1], Y[7]), sub(Y[3], Y[5])
    cosX, sinY = sub(x, y), add(u, v)
    s = add(cosX, sinY)
    l, m = fma(2, Y[5], s), fma(-2, X[1], s)
    j, k = fma(2, Y[7], l), fma(2, X[3], m)
    dc, ds = fma(-2, Y[1], l), fma(-2, X[5], -m)
    U, V = fma(2, y, j), fma(2, x, -j)
    head = fma(f, U, B), B, fma(f, V, C), V if f == 1 else -V, f, 1
    mid = fma(2, p, -B), -fma(2, v, -k), fma(2, u, -k), fma(-2, q, C)
    w = fma(-COS45, dc, r)
    P, Q = fma(2 * COS45, cosX, w), fma(-2, b, w)
    R = P, fma(2, r, -P), fma(2 * COS45, dc, Q), Q
    I = edge_outputs(i, d, ds, sinY, COS45, COS45, -1)
    first, last = odd_bins(R, I)
    return head, {1: first, 2: mid, 3: last}
