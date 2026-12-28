# Which convolution outputs matter?

[Home](../README.md) · [CPU measurements](../benchmarks/README.md)

| Application | Result | Assumptions |
|---|---|---|
| [Independent XOR masks](dense-xor/README.md) | Fewer than N total omissions preserve rank N. Five per axis at 16 preserve border rank | Dimension argument and finite checks |
| [One XOR puncture](punctured-xor/README.md) | Rational cost unchanged in dimension ≥2 | Keep zero. Six division-free examples |
| [Three-point negacyclic](wrap-three/README.md) | Four products at multiples of three, five otherwise | Nonzero integer scale |
| [Fold two corners](folded-patch/README.md) | Eight or nine products for eight outputs | Depends on denominators |
| [Typed overlap with blanks](typed-match/README.md) | Maximum code 19 → 7 | Identify one pair or recover a residue. Minimum cost needs more information |
| [Four taps](four-tap/README.md) | 16 → 7, exact | [Polynomial weights](../matrix-multiplication/cubic-polynomial/README.md) |
| [Four taps with two slopes](four-tap/README.md#two-first-order-perturbations) | 112 → 35, lower bound 21 | [Affine inputs](../automatic-differentiation/affine-hyper-dual/README.md) |

Filtering costs cover one tile. Adjacent-tile reuse and boundaries need separate analysis.
