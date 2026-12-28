# All distinct second derivatives in any number of directions

[Index](../README.md) · [Diagonals and higher orders](../higher-jets/README.md) · [Proof](proof.md) · [Prior work](prior-art.md) · [Program](program.py) · [Lean](../../lean/Proofs/JetUpper.lean)

For $d\ge1$ return the product value, every slope and every pair of distinct directions. With three directions this gives X, Y, Z, XY, XZ and YZ alongside the value. Let $L,R$ be independent sets of available mixed inputs. All others vanish. The minimum outside characteristic two is

$$
\boxed{2+d+\binom{d}{2}+|L|+|R|}\qquad(d\ge 1).
$$

An input present on both sides counts twice. Left XY and right YZ cost ten in three directions, as do two XY inputs.

| Directions | Outputs | Affine direct → minimum | Full direct → minimum |
|---:|---:|---:|---:|
| 1 | 2 | 3 → 3 | 3 → 3 |
| 2 | 4 | 7 → **5** | 9 → **7** |
| 3 | 7 | 13 → **8** | 19 → **14** |
| 4 | 11 | 21 → **12** | 33 → **24** |
| 8 | 37 | 73 → **38** | 129 → **94** |
| 12 | 79 | 157 → **80** | 289 → **212** |
| 100 | 5,051 | 10,101 → **5,052** | 20,001 → **14,952** |

Products multiply whole left and right matrix combinations in order. Linear maps and reuse are free. Internal blocking, branching, data movement and arithmetic speed are outside this rank model.

## Three-direction trace

| Input | Value | 0 | 1 | 2 | 01 | 02 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 2 | 3 | 5 | 7 | 11 | | |
| B | 13 | 17 | 19 | 23 | | | 29 |
| AB | 26 | 73 | 103 | 137 | 285 | 188 | 306 |

Keep the constant 26. Flip the same subset of slopes on both sides. Only seven sign evaluations are needed, one for each subset of size at most two.

| Flipped | Left | Right | Product |
|---|---:|---:|---:|
| None | 17 | 72 | 1,224 |
| 0 | 11 | 38 | 418 |
| 1 | 7 | 34 | 238 |
| Both | 1 | 0 | 0 |

For 01 the cross term is $(1224-418-238+0)/4=142$. Add $11\cdot13$ for 285. Only two additional products use second inputs, the other being $2\cdot29$.

```python
from program import evaluate

a = {(): 2, (0,): 3, (1,): 5, (2,): 7, (0, 1): 11}
b = {(): 13, (0,): 17, (1,): 19, (2,): 23, (1, 2): 29}
scaled = evaluate(3, a, b)
assert all(x % 4 == 0 for x in scaled.values())
print({k: x // 4 for k, x in scaled.items()})
```

[Program](program.py) returns four times each output for integer checking. Use `mm=operator.matmul` for matrices. Guard against overflow and cancellation.

The [19-product case](proof.md#origin) includes a third-order output. Its repeated four-product pattern motivated this analysis. [Liu, Theorem 1.2](https://hexagonmath.org/2611.01113v1) covers the cross terms. Priority of the masked result remains open.

## Replay from the root

```sh
python3 -E -B -S automatic-differentiation/mixed-jets/check.py
cd lean
lake build Proofs.JetUpper
```

[Checks](check.py) cover 1,630,573 coefficients at 1–12 directions with full or absent inputs and 327,878 for partial masks, exhaustive through three. [Lean](../../lean/README.md) proves the general coefficient identities and bounds. Python execution and analytic differentiation are outside that formalization.
