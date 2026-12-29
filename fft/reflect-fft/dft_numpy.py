"""Reflect §4.2 in NumPy. See dft.py for the counted circuit."""

import numpy as np


def fft_reflect(x):
    """Unnormalized positive-exponent FFT for power-of-two lengths."""
    x = np.asarray(x, dtype=np.complex128)
    if x.ndim != 1 or not x.size or x.size & (x.size - 1):
        raise ValueError("expected a one-dimensional input of power-of-two length")
    return paired(x.real, x.imag, 1j)[0]


def paired(a, b, phase=1):
    """Return FFT(a) ± phase * FFT(b) as two rows, plus first."""
    n = len(a)
    if n <= 2:
        rows = np.stack((a + phase * b, a - phase * b))
        if n == 1:
            return rows
        u, v = rows.T
        return np.stack((u + v, u - v), axis=1)

    r = n // 4
    m = r // 2 + 1
    even = paired(a[::2], b[::2], phase)
    B1, C1 = paired(a[1::4], np.roll(a[3::4], 1))
    B2, C2 = paired(b[1::4], np.roll(b[3::4], 1))

    # At k = 0 the rotation is the identity.
    P = np.empty((2, m), dtype=complex)
    Q = np.empty_like(P)
    P[:, 0] = B1[0] + phase * B2[0], B1[0] - phase * B2[0]
    Q[:, 0] = 1j * (C1[0] + phase * C2[0]), 1j * (C1[0] - phase * C2[0])

    angle = 2 * np.pi * np.arange(1, m) / n
    t, scale = np.tan(angle), np.cos(angle)
    x1, y1 = B1[1:m], 1j * C1[1:m]
    x2, y2 = phase * B2[1:m], phase * 1j * C2[1:m]

    # Both rotation differences share d. The counted circuit folds
    # the factors 1/t and cos(angle) into subsequent butterflies.
    c = 1 + t * t
    p1 = x1 + t * y1
    q2 = y2 - t * x2
    d = p1 - t * q2
    dp = d - c * x2
    dq = (d - c * x1) / t
    P[:, 1:] = scale * (2 * p1 - dp), scale * dp
    Q[:, 1:] = scale * (2 * q2 + dq), scale * dq

    out = np.empty((2, n), dtype=complex)
    for start, odd in ((0, P), (r, Q)):
        k = start + np.arange(m)
        out[:, k] = even[:, k] + odd
        out[:, k + 2 * r] = even[:, k] - odd

    # Conjugation swaps the rows when phase is i.
    mirror = out if phase == 1 else out[::-1]
    for start in range(0, n, r):
        k = start + np.arange(1, r // 2)
        out[:, -k] = mirror[:, k].conj()
    return out


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    n = 1024
    x = rng.uniform(-1, 1, n) + 1j * rng.uniform(-1, 1, n)
    expected = np.fft.ifft(x) * n
    actual = fft_reflect(x)
    print(f"Max absolute error = {np.max(np.abs(expected - actual)):.3e}")
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-10)
