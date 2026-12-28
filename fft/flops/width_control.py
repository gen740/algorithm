"""Control inspired by faster-fft. Reproduce the published totals without importing its code."""

from functools import cache
from itertools import product

from scale_dft import merge

PUBLISHED = {64: 1140, 128: 2736, 256: 6384, 512: 14644, 1024: 33068, 2048: 73784, 4096: 162920}


def width_policy(n, root=0, *, mixed=False):
    """Use one layer count for all leaves of a given Walsh length.

    A natural S child passes its odd child's exponent to its parent. Repeating
    the odd recursion till the leaf increases log2(g) by ceil(log2(m)/2).
    The N,S2,S4 nodes propagate their parent's requested output scale.
    """
    k = n.bit_length() // 2
    candidates = []
    for layers in product(*(range(b // (2 if mixed else 3) + 1) for b in range(k + 1))):

        @cache
        def dp(m, g, level, e, layers=layers):
            odd = layers[(g.bit_length() - 1) + m.bit_length() // 2]
            if m <= 2:
                length = m * g
                bits = length.bit_length() - 1
                a = length * (2 * bits - min(odd, bits - 2 * odd))
                b = g if m == 2 and level == 4 else 0
                return a + 2 * (b if e == odd else length)
            local = odd if level in (1, 4) else e
            if level == 1:
                assert local == e
            child = {0: 0, 1: 2, 2: 4, 4: 2}[level]
            a = dp(m // 2, g, child, local, layers)
            b = dp(m // 4, 2 * g, 1, odd, layers)
            change = 2 * (local != e) + (2 if level == 2 else 4) * (odd != local)
            return a + b + g * (merge(m, level) + change)

        e = layers[k] if root else 0
        price = dp(n, 1, int(bool(root)), e, layers)
        if root == 1:
            price = price // 2 + 2 * n - 2 - 2 * (4**e == n)
        if root == 3:
            price = price // 2 + 2 * n - 3 + int(e != 0)
        candidates.append((price, layers))
    result = min(candidates)
    if not mixed and root == 0 and n in PUBLISHED:
        assert result[0] == PUBLISHED[n], (n, result)
    return result


def type_one_width(n):
    if n == 2:
        return 5
    return type_one_width(n // 2) + n + 1 + width_policy(n // 2, 3)[0]


def audit_reference():
    # A conflicting Table 7 in CSIT 2009 gives 8 and 52 multiplications.
    # Both fall below the established irrational-multiplication bound.
    for m, claimed in [(4, 8), (5, 52)]:
        n = 1 << m
        assert claimed < 4 * n - 2 * m * m - 2 * m - 4
    # Equations (13)-(17) at x[1]=1, k=N/16. Y0=Y2=0, Y1=1, finite.
    # The scalar cosine multiplying Y1 is zero there. A single unit DFT
    # input always has output magnitude one. This holds for every N here.
    for m in range(4, 15):
        n = 1 << m
        k = n // 16
        from exact import cosine, shift

        # P from (13) at this bin. Its second term is zero identically.
        coefficient = cosine(n, 4 * k)
        assert not coefficient
        expected = shift(n, -k)
        assert abs(expected[1]) == 1 and k % (n // 16) == 0


if __name__ == "__main__":
    from real_circuit import dct_plan
    from scale_dft import count

    audit_reference()
    for m in range(6, 15):
        n = 1 << m
        p = width_policy(n)[0]
        q = count(n)[0]
        assert q < p
        print(n, p, q, p - q, width_policy(n, 1)[0], dct_plan(n, "move")[1])
