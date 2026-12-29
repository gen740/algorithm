# Scalar products and whole matrix products

[Home](../README.md) · [CPU data](../benchmarks/README.md)

| Study | Result | Verification |
|---|---|---|
| [Unequal blocks](unequal/README.md) | 8×32 by 32×19 in 2,876 products | All 23,658,496 coefficients, with factor order preserved |
| [Shared blocks](shared-blocks/README.md) | 42 shapes, 44 formulas below cited rational counts | Ordered coefficients and factored proofs |
| [74 rectangles](catalogue/README.md) | 55 direct improvements, seven below the rational comparison | Integer coefficients and counts |
| [2×7 by 7×13](2x7x13/README.md) | 182 direct scalar multiplications, 139 prior, 138 here | One of the 74. All 26 outputs in Lean |
| [Cubic matrix polynomials](cubic-polynomial/README.md) | Four matrices per side to seven outputs in 16 → 7 matrix products | Identity, minimum, timing and error |
| [Multicomplex matrices](multicomplex/README.md) | Three units, 27 → 12 real matrix products | General recursion and comparison with four complex products |

Exchanging an input and output axis of the polynomial tensor gives the [four-tap filter](../convolution/four-tap/README.md).
