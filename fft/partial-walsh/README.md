# Passing Walsh intermediates to the next stage

[FFT](../README.md) · [Lean identities](../../lean/Proofs/Walsh.lean) · [Count checks](../../lean/Proofs/FFT.lean)

At length 1,024 this change alone saves 16 operations for real inputs and 12 for complex inputs. The comparison starts after two stages have already been fused.

## Two outputs can wait

The usual three-stage sum-and-difference transform from $z_0,\ldots,z_7$ to $y$ forms

```math
e=(z_3+z_5)+(z_0+z_6),\qquad h=(z_4-z_2)+(z_7-z_1).
```

Since $y_0+y_7=2e$ and $y_3-y_4=2h$, a consumer of those pairs can take the intermediates directly. Lean proves reconstruction (`correct`) and both identities (`reuse`) over commutative rings. The [full check](../reflect-fft/check.py) independently verifies every coefficient of the two generated 1,024-point Diamond programs below. See [Reflect](../README.md) for the later circuits and the all-powers complex DFT theorem.

## Arithmetic upper bounds

Natural-order unnormalized positive-exponent DFT, real bins 0 through 512. Count one per real add, subtract or FMA with prepared constants.

| Input | Recorded Linzer–Feig | Fused | Reused | Add/sub + FMA |
|---|---:|---:|---:|---:|
| Complex | 25,488 | 23,132 | 23,120 | 4,062 + 19,058 |
| Real | 11,722 | 10,842 | 10,826 | 1,636 + 9,190 |

Search chose earlier orientations. The final index map and real orientation were manual. `python3 -B check.py` adds both tables and checks this real formula at $N=2^m,m\ge3$.

$$
T_m=\frac{15m-23}{12}N+\frac{27+(-1)^m}{6}-\max(0,3m-14).
$$

Record of 28 December 2026. Compare [Linzer–Feig](https://doi.org/10.1090/S0025-5718-1993-1159169-0) and see [Bergach](https://arxiv.org/abs/2604.00567) for related FMA work. Complexity remains $O(N\log N)$. No speed, accuracy or global minimum follows.
