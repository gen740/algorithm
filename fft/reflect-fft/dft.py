"""Compare split radix and Reflect on the same complex samples (Python 3.13+)."""

import random
from collections.abc import Iterator, Sequence

# utility counts every add, sub and fma. Only coefficients and indices use
# ordinary arithmetic. Negating a Scalar is free.
import utility
from utility import Band, Pair, Samples, Split, butterfly, fma, pack, sub


def fft(x: Sequence[complex]) -> list[complex]:
    """Conjugate-pair split radix. Each row holds (real, imag)."""
    return [pack(*z) for z in split_radix(utility.samples(x))]


def split_radix(x: list[Pair]) -> list[Pair]:
    n = len(x)
    if n == 1:
        return x
    if n == 2:
        (a, b), (c, d) = x
        re, im = butterfly(a, c), butterfly(b, d)
        return list(zip(re, im))

    r = n // 4
    E = split_radix(x[::2])
    D = split_radix(x[1::4])
    G = split_radix([x[-1]] + x[3:-1:4])
    re, im = [utility.Scalar(0.0)] * n, [utility.Scalar(0.0)] * n
    for k in range(r):
        (br, cr), (bi, ci) = [butterfly(a, b) for a, b in zip(D[k], G[k])]
        t, scale = utility.angle(n, min(k, r - k))
        for j, (out, p, q) in enumerate(((re, br, -ci), (im, bi, cr))):
            if 2 * k > r:
                p, q = fma(t, p, q), fma(t, q, -p)
            elif k:
                p, q = fma(t, q, p), fma(-t, p, q)
            out[k], out[k + 2 * r] = butterfly(E[k][j], p, scale)
            out[k + r], out[k + 3 * r] = butterfly(E[k + r][j], q, scale)
    return list(zip(re, im))


# Each odd child keeps either the DC or the Nyquist bin of its sum spectrum.
DC, NYQUIST = 1, -1


def fft_reflect(x: Sequence[complex]) -> list[complex]:
    """Combine the real and imaginary transforms as X + iY."""
    n = len(x)
    if n < 16:
        return fft(x)
    a, b = utility.lanes(x)
    left = split(a, keep=NYQUIST)
    right = split(b, keep=DC)
    out, diagonal = utility.root_edges(left, right)
    for k, re, im in bands(left, right, diagonal, root=True):
        for j in range(2):
            out[k + n // 2 * j] = pack(re[j], im[j])
            out[-k + n // 2 * j] = pack(re[j + 2], im[j + 2])
    return out


def split(x: Samples, keep: int) -> Split:
    """Transform the even samples and pair the odd classes 4j+1 and 4j-1."""
    even_edge, even = real_fft(x[::2])
    plus, minus = x[1::4], (x[-1],) + x[3:-1:4]
    r = len(x) // 4
    odd: utility.OddBins
    if r <= 8:
        edge, odd = utility.paired_base(plus, minus, keep)
    else:
        left = split(plus, keep=NYQUIST)
        right = split(minus, keep=DC)
        edge, middle, diagonal = utility.paired_edges(left, right, keep)
        odd = {r // 4: middle}
        for k, re, im in bands(left, right, diagonal, root=False):
            odd[k], odd[r // 2 - k] = utility.odd_bins(re, im)
    return Split(len(x), even, odd, even_edge, edge)


def bands(left: Split, right: Split, diagonal: Band, *, root: bool) -> Iterator[Band]:
    """Combine the two splits as X + iY at the root or X ± Y in a child."""
    yield diagonal  # pi/4
    n = left.n
    r = n // 4
    for k in range(1, r // 2):
        rot = utility.rotation(n, k)
        a, b = left.even[k]
        d, e = right.even[k]
        p, q, rotate = rot.inputs(left.odd[k])
        u, v, rotate_second = rot.inputs(right.odd[k], first=root)
        assert rotate == rotate_second
        if root:  # Multiplication by i maps (re, im) to (-im, re).
            neg_e = (-e[0], -e[1], e[2])
            neg_v = (-v[0], -v[1])
            rows = (a, neg_e, p, neg_v), (d, b, u, q)
        else:
            rows = (a, d, p, u), (e, b, v, q)

        outputs: list[tuple[utility.Four, utility.Four]] = []
        for A, B, (x1, y1), (x2, y2) in rows:
            # §4.2. At the quarter frequency, inputs() already formed p1 and q2.
            p1, q2 = x1, x2
            if rotate:
                p1 = fma(rot.t, y1, x1)
                q2 = fma(-rot.t, x2, y2)
            shared = fma(rot.cot, q2, p1)
            dp = fma(-rot.correction, y2, shared)
            dq = fma(rot.correction, y1, -shared)

            # §4.3. Take opposite sides of the even butterflies.
            a0, a1, scale_a = A
            b0, b1, scale_b = B
            even_a = fma(scale_a, a1, a0)
            even_b = fma(-scale_b, b1, b0)
            s = sub(even_a, even_b)
            even_p = fma(2, b0, s)
            even_q = fma(2, a0, -s)

            # For even terms E1, E2 and rotated odd terms O1, O2:
            # sum  = (E1 + E2) ± (O1 + O2)
            # diff = (E1 - E2) ± (O1 - O2)
            # P keeps the first transform's even and odd terms.
            base_p = fma(-rot.c, dp, even_p)
            p_sum_plus = fma(2 * rot.c, p1, base_p)
            p_sum_minus = fma(2, even_p, -p_sum_plus)
            p_diff_plus = fma(2, even_a, -base_p)
            p_diff_minus = fma(-2 * rot.c, dp, p_diff_plus)
            P = p_sum_plus, p_sum_minus, p_diff_plus, p_diff_minus

            # Q keeps the second transform's terms, so the signs change.
            base_q = fma(rot.sin, dq, even_q)
            q_sum_plus = fma(2 * rot.c, q2, base_q)
            q_sum_minus = fma(2, even_q, -q_sum_plus)
            q_diff_plus = fma(-2, even_b, base_q)
            q_diff_minus = fma(-2 * rot.sin, dq, q_diff_plus)
            Q = q_sum_plus, q_sum_minus, q_diff_plus, q_diff_minus
            outputs.append((P, Q))

        re, im = outputs
        for j in range(2):
            u0, u1, v0, v1 = im[j]
            yield k + j * r, re[j], im[j] if root else (u0, u1, -v0, -v1)


def real_fft(X: Samples) -> utility.RealPart:
    """Leave each even butterfly open for the parent to select a side."""
    n = len(X)
    if n <= 8:
        return utility.real_base(X)
    r = n // 4
    parts = split(X, keep=DC)
    A, a, b = parts.even_edge
    u, v = butterfly(*A)
    B, D, C, G = utility.restore_edges(parts.odd_edge)
    edge = ((u, B, 1), v, C)
    out: utility.RealBins = {r // 2: ((a, D, utility.COS45), (b, G, utility.COS45))}
    for k in range(1, r // 2):
        rot = utility.rotation(n, k)
        (p, y), (q, w), rotate = rot.inputs(parts.odd[k])
        if rotate:
            p, q = fma(rot.t, y, p), fma(-rot.t, q, w)
        Q = fma(rot.correction, y, -p)
        P = fma(rot.sec2, w, -q)
        (a, d), (b, e) = [butterfly(*axis) for axis in parts.even[k]]
        out[k] = ((a, p, rot.c), (b, P, rot.cos_over_t))
        out[r - k] = ((d, Q, -rot.sin), (-e, q, rot.c))
    return edge, out


if __name__ == "__main__":
    rng = random.Random(42)
    x = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(1024)]
    reference, baseline = utility.measure(fft, x)
    result, reflected = utility.measure(fft_reflect, x)
    print(f"fft: {baseline:,} real operations")
    print(f"fft_reflect: {reflected:,} real operations")
    saved = baseline - reflected
    print(f"saved: {saved:,} operations ({saved / baseline:.1%})")

    errors = [abs(a - b) for a, b in zip(reference, result, strict=True)]
    print(f"Max absolute error = {max(errors):.3e}")
    matches = sum(e < 1e-10 for e in errors)
    print(f"fft == fft_reflect (absolute error < 1e-10): {matches == len(x)} ({matches}/{len(x)})")
