# Four filter taps and a mixed derivative

[Index](../README.md) · [Implementation](../../benchmarks/products.py) · [All 16 outputs](../../lean/Proofs/Mixed.lean)

Four overlapping windows use signal positions 0–3 through 3–6. Sharing reduces sixteen matrix products to seven. With two first derivatives per input the combined plan needs 35.

| Task | Construction | Lower bound |
|---|---:|---:|
| Values | [7](../../lean/Proofs/Windows.lean) | [7](../../lean/Proofs/Rank.lean) |
| Values, slopes and mixed terms | [35](../../lean/Proofs/Mixed.lean) | [21](../../lean/Proofs/MixedBound.lean) |

A unit tap in a chosen window exposes any of seven signal positions and any of its three channels. Thus at least 21 independent signal forms are needed. Costs 21 through 34 remain open.

## Reusing the table

For filters $K_i$ of shape $m\times k$ and signals $B_j$ of shape $k\times n$ return $Y_s=\sum_{i=0}^3 K_i B_{s+i}$. Reverse the filter for convolution. [Cubic weights](../../matrix-multiplication/cubic-polynomial/) satisfy $\sum_q l_{qi}r_{qs}w_{qj}=[i+s=j]$. Multiply the filter combination with weights l by the signal combination with weights w, then reconstruct with r. This swaps axes without transposing matrices. Seven independent signal slices prove optimality of this [Winograd-type filter](https://arxiv.org/abs/1509.09308).

## Two first-order perturbations

Assume both mixed inputs vanish. Apply the [five-product specialization](../../automatic-differentiation/affine-hyper-dual/) after transforming each channel. [Measured medians](../../benchmarks/) for 768-square matrices follow.

| Method | Equivalent products | ms |
|---|---:|---:|
| Direct | 112 | 284.548 |
| Share derivatives | 80 | 210.930 |
| Share filtering | 49 | 144.548 |
| Derivatives first | 35 | 141.238 |
| Filter first with scaling | 35 | 127.781 |

Scaling and layout also differ. At 256 the 49-product version won. `python3 -E -B -S check.py` verifies 112 and 4,032 rational coefficients for one tile. Optimality of 35, priority and long-series performance remain open.
