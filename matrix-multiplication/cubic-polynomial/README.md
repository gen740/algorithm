# Multiplying cubic matrix polynomials with seven matrix products

[Matrix products](../README.md) · [Seven rows](products.json) · [Implementation](../../benchmarks/products.py) · [Lean](../../lean/Proofs/Cubic.lean) · [Timings](../../benchmarks/README.md)

Each side contains four matrices. We want the seven coefficient matrices of their product, for example when both inputs vary with time. Direct expansion multiplies all sixteen pairs. Interpolation recovers the same outputs from seven products.

## What is being multiplied?

Cubic refers to the highest power of $t$. The left coefficients have shape $m\times k$, the right $k\times n$ and every output $m\times n$.

```math
\begin{aligned}
A(t)&=A_0+A_1t+A_2t^2+A_3t^3,\\
B(t)&=B_0+B_1t+B_2t^2+B_3t^3,\\
A(t)B(t)&=C_0+C_1t+\cdots+C_6t^6.
\end{aligned}
```

| Left / right | B₀ | B₁ | B₂ | B₃ |
|---|---|---|---|---|
| A₀ | C₀ | C₁ | C₂ | **C₃** |
| A₁ | C₁ | C₂ | **C₃** | C₄ |
| A₂ | C₂ | **C₃** | C₄ | C₅ |
| A₃ | **C₃** | C₄ | C₅ | C₆ |

```math
C_3=A_0B_3+A_1B_2+A_2B_1+A_3B_0.
```

The four bold positions contribute to $C_3$. Across all diagonals the counts sum to $1+2+3+4+3+2+1=16$. Only the diagonal sums matter.

## Evaluation and interpolation

The degree is at most six. Take the leading coefficient separately and subtract its contribution. Six distinct evaluations determine the remaining degree-five polynomial entry by entry. Combine the left and right inputs with the same weights, multiply in order and reuse each product across the outputs.

| [Row](products.json) | Point | Left combination | Product |
|---|---:|---|---|
| P₁ | 1 | A₀ + A₁ + A₂ + A₃ | C₀ + C₁ + … + C₆ |
| P₂ | 0 | A₀ | C₀ |
| P₃ | ∞ | A₃ | C₆ |
| P₄ | −1 | A₀ − A₁ + A₂ − A₃ | C(−1) |
| P₅ | −2 | A₀ − 2A₁ + 4A₂ − 8A₃ | C(−2) |
| P₆ | −1/2 | −8A₀ + 4A₁ − 2A₂ + A₃ | 64 C(−1/2) |
| P₇ | 2 | A₀ + 2A₁ + 4A₂ + 8A₃ | C(2) |

Here $C(t)=A(t)B(t)$. Infinity selects the leading term. Row six scales each input by −8 to clear fractions. Reconstruction compensates for the factor 64.

## Recovering the middle coefficient

Each [row](products.json) stores four left, four right and seven output weights. The fourth output weight from each row gives

```math
C_3=\frac{7P_1-45P_2-45P_3-27P_4+P_5+P_6}{18}.
```

The seventh weight is zero. Expanding leaves four terms of weight one and twelve zeros. The other outputs reuse the same seven products.

## A scalar example

Run this exact standard-library example here.

```python
import sys
sys.path.insert(0, "../../benchmarks")
from products import cubic, schedule

a = [1, 2, 3, 4]
b = [5, 6, 7, 8]
multiply = schedule(cubic())
c = multiply(a, b)
print(*c)  # 5 16 34 60 61 52 32
assert c[3] == 1*8 + 2*7 + 3*6 + 4*5 == 60
assert schedule(cubic(), outputs=4)(a, b) == c[:4]
```

The first evaluation gives $(1+2+3+4)(5+6+7+8)=260$. The products are 260, 5, 32, 4, 989, 44 and 5,341.

```math
C_3=\frac{7\cdot260-45\cdot5-45\cdot32-27\cdot4+989+44}{18}
   =\frac{1080}{18}=60.
```

See `table7` in [measure.py](../../benchmarks/measure.py) for matrices.

## Applications

| Output | Direct | Interpolation |
|---|---:|---:|
| All seven | 16 | 7 |
| Through order three | 10 | 7 |
| [Four filter positions](../../convolution/four-tap/README.md) | 16 | 7 |

For derivatives divide input derivatives by factorials. Recover the first three as $C_1,2C_2,6C_3$. Higher coefficients need additional input data for general functions. For filtering swap right and output weights to map four filter and seven signal matrices to four positions without transposing matrices.

## Timing and accuracy

[Measurements](../../benchmarks/README.md) from [raw data](../../benchmarks/cpu.csv) use macOS arm64, float64 and the same BLAS. Medians cover three inputs and three runs each, including linear maps.

| Side | Direct 16 | Seven | Wins | Truncated 10 → 7 |
|---:|---:|---:|---:|---:|
| 256 | **1.576 ms** | 1.661 ms | 2 / 9 | 0.959 → 1.435 ms |
| 512 | 13.559 ms | **9.515 ms** | 9 / 9 | 8.151 → 8.431 ms |
| 768 | 38.877 ms | **24.232 ms** | 9 / 9 | 24.589 → 22.556 ms |

At 768, all outputs speed up by about 1.60×. At 512 the full calculation benefits while the truncated one slows slightly. The exponent in matrix size is unchanged.

[Cancellation example](../../benchmarks/cancellation.py) for $1+2^{-70}t$ times 1 gives a first coefficient near $-5.90\cdot10^{-17}$ in binary64 instead of $8.47\cdot10^{-22}$. Check small coefficients directly or at higher precision.

## Prior work and verification

[Hyun, Neiger and Schost](https://arxiv.org/pdf/1905.04356#page=2) describe polynomial matrix interpolation. [Nanniyur and Jayanti](https://arxiv.org/abs/2603.14038) formalize integer-point Toom–Cook. A shared-product search supplied the rational rows. Identifying the points and applying them to matrices, derivatives and filtering came later. The seven-product principle is known.

The seven nonempty disjoint diagonals give seven independent outputs in the whole-matrix bilinear model. Truncation needs a [different lower bound](../../bilinear-complexity/weighted-triangle/README.md). [check.py](check.py) checks 112 full and 64 truncated coefficients. Lean verifies the [cleared identities](../../lean/Proofs/Cubic.lean) and [lower bound](../../lean/Proofs/Rank.lean).

The [seven pairs of linear forms](products.json) were recorded on 28 December 2026.

```sh
python3 -E -B -S check.py
python3 -E -B -S ../../benchmarks/summary.py
python3 -E -B -S ../../benchmarks/cancellation.py
```

[Typed overlap](../../convolution/typed-match/README.md) uses the same table to identify a unique match. All 65,536 pairs of length-four inputs were checked.
