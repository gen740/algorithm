# Bilinear complexity under coefficient restrictions

[Home](../README.md) · [Prior work](../NOVELTY.md) · [Lean scope](../lean/README.md)

Count products between left and right linear forms. Each product can feed many outputs. Linear maps are free.

| Question | Result | Conditions |
|---|---|---|
| [Triangle with two extra directions](../tensor-rank/triangle-plus-two/README.md) | 9 over the rationals and reals, 8 over the complex numbers | Four forced lines in any eight-term decomposition |
| [Four outputs of integral rules](moment-ranks/README.md) | Eight rules in two formats. Rational rank 6 or 7, complex rank 5 or 6 | Includes the [earlier triangle result](triangle-moments/README.md) |
| [One extra matrix direction](one-direction/README.md) | $7b$ to $4b$ or $4b+1$ | Fixed sign span versus an extension attaining unrestricted rational rank |
| [Multiply blocks sharing their half-trace](shared-trace/README.md) | Exactly $6m+1$ products for the standard weights, including 13 for two blocks and 19 for three | [Weighted theorem](shared-trace/proof.md) for all positive block counts over $\mathbb Q,\mathbb R,\mathbb C$ |
| [Shuffle two pairs with crossing signs](signed-shuffle/README.md) | Exact ranks 10, 42 and 121 for 2, 3 and 4 letters. At most 290 for 5 | All alphabet sizes have the same border rank as the unsigned minimum. [Written proof](signed-shuffle/proof.md) and [rational schedules](signed-shuffle/shuffle.py) |
| [Shuffle a pair with a letter and group rotations](cyclic-shuffle/README.md) | 4, 13 and 29 products for alphabets of size 2, 3 and 4 | Exact rank in characteristic zero. [Integer schedules](cyclic-shuffle/plans.json) with a final division |
| [Cayley–Dickson multiplication](cayley-dickson/README.md) | 86 to 1,803 products at sizes 16 to 128 | Rational coefficients and a separate uniform recurrence |
| [Recover a signed multiplication](cayley-dickson/recovery.md) | 3d/2 products for the recovered width-d blocks | Local rank over the rationals and reals |
| [Change output basis](slice-bases/README.md) | 89 of 281 improve, 28 meet a lower bound | Compare saved candidates before follow-up work |
| [Recognize a matrix block](slice-bases/permutations.md) | Permutations of three elements take nine products | Rational coefficients |
| [Larger integer coefficients](integer-cube/README.md) | 1,040 of 6,561 save a product | Raise magnitude limit from one to two |
| [Dyadic denominators](dyadic-square/README.md) | 1,024 require more than over the rationals | Group two copies into 4×4×4 |
| [Shared square parameter](shared-square/README.md) | Eight products with [minimum positive scale 12](shared-square/field-audit.md#why-scale-six-fails) | Recover all coefficients in two variables |
| [Weighted convolution](weighted-triangle/README.md) | Two length-four cases need seven, sixteen need eight | Written lower bound and partial formalization |
| [More observations](quotient-observations/README.md) | Ten of 77 fail over dyadics | Linear recovery within the same quotient |
