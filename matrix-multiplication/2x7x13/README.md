# A 2×7 by 7×13 product with 138 multiplications

[74 shapes](../catalogue/README.md) · [Program](2x7x13.slp) · [26 Lean identities](../../lean/Proofs/Matrix.lean)

Sharing products across entries saves 44 multiplications against direct evaluation and one against the cited rational and integer bounds. Addition costs rise.

| Method | Multiplies | Add/sub | Total |
|---|---:|---:|---:|
| 26 dot products | 182 | 156 | 338 |
| Stored circuit | 138 | 724 | 862 |

Number registers from one, left then right in row-major order. After the dimensions, `- 1 2` stores the first difference in register 106. Each operation appends a register. The final line lists outputs in row-major order.

`python3 -B check.py` expands all 33,124 ordered coefficients. Each output keeps exactly seven terms of weight one. Others cancel. With no division or reversal the program works over associative noncommutative rings.

See the [26 December baseline](https://github.com/dronperminov/FastMatrixMultiplication/blob/441aea55ff2aad364cc2cee7e0d1d77012af6bd6/docs/ranks.md), [Perminov](https://arxiv.org/abs/2606.02480) and the [updated table](https://github.com/dronperminov/FastMatrixMultiplication/blob/acc86862eef69fc63df4fdbf93be3dc3d5bf0b0c/docs/ranks.md) with 140 ternary, 139 integer and 139 rational. Recorded 28 December 2026. Dedicated search contributed. Minimum, current standing, CPU gains and learning effects remain unestablished.
