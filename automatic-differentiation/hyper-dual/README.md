# Hyper-dual matrix multiplication in seven products

[Differentiation](../README.md) · [Minimum](../../lean/Proofs/Optimal.lean) · [Scaled identity](../../lean/Proofs/Algebra.lean)

Compute a product, two slopes and one mixed derivative in seven matrix products instead of nine. With affine inputs [five suffice](../affine-hyper-dual/README.md). For $X^2=Y^2=0$ represent an input by $a+bX+cY+dXY$. The formal identity $f(a+X+Y)=f(a)+f'(a)(X+Y)+f''(a)XY$ explains the mixed channel.

| Side | Same BLAS, nine | Seven |
|---|---:|---:|
| 128 | 0.201 ms | 0.414 ms |
| 1,024 | 49.032 ms | 41.647 ms (15% less time) |

[CPU trials](measurements.md) include failed accuracy cases. Read [scaling and cancellation](stability.md) for small derivatives. [Yu et al.](https://arxiv.org/abs/0910.0986) give the underlying W decomposition. This implements the [quadratic square](../../bilinear-complexity/dyadic-square/) at $D=0$. [Operation counts](proof.md) drop from $18N^3-4N^2$ to $14N^3+23N^2$ with classical square multiplication. Priority of the application is unresolved.

## Usage

Use Python 3.10+ and NumPy with finite float64 matrices. macOS calls Accelerate. Other systems use NumPy and have no timing here.

```python
import numpy as np
from kernel import seven, adaptive, exact

rng = np.random.default_rng(740)
left = [rng.normal(size=(8, 5)) for _ in range(4)]
right = [rng.normal(size=(5, 9)) for _ in range(4)]
p, dx, dy, dxy = seven(*left, *right)
out = adaptive(*left, *right)
ref = exact(*left, *right)
for x, y in zip(out, ref):
    np.testing.assert_allclose(x, y, atol=1e-12, rtol=1e-12)
```

| Function | Use | Cost or limitation |
|---|---|---|
| `nine` | Reference product rule | Nine products |
| `seven` | Uniform component scales | Can miss local cancellation |
| `adaptive` | Row, column or contraction-axis variation | Seven per tile, raises above the split limit |
| `adaptive(..., centered=True)` | Subtract the reference earlier | Preserves some cancellations |
| `exact` | Check tiny outputs | Seven arbitrary-precision integer products |

Run `python3 -B check.py` for basis pairs and costs and `python3 -B accuracy.py` for the independent rational check. See [general minimum](../mixed-jets/README.md) with one mixed input on each side.
