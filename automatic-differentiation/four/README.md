# Four square-free directions in 40 products

The [36-product construction](../grouped-powers/README.md) attains the lower bound. These earlier plans use smaller denominators.

[Differentiation](../README.md) · [Both plans](four.py) · [Exact checks and cancellation](check.py) · [Lower bound](../../lean/Proofs/FourBound.lean)

Compute the value of $AB$ and all four first, six pair, four triple and one fourth derivatives, with independent inputs and no repeated direction. A subset mask uses bits 1, 2, 4 and 8. For example $A_5$ mixes directions one and three.

$$
C_S=\sum_{I\subseteq S} A_I B_{S\setminus I}.
$$

| Method | Whole matrix products | Evidence |
|---|---:|---|
| Expand separately | 81 | Assign each direction to left, right or neither |
| Split off one direction | 48 | Three [16-product plans](../triple-dual/README.md) |
| Group four directions | **40** | [Symmetric](../../lean/Proofs/Four.lean) or [ordered](../../lean/Proofs/FourOrdered.lean) |
| Earlier lower bound | 33 | [Zuiddam, Table 2](https://arxiv.org/abs/1504.05597) and independent [substitution](../../lean/Proofs/FourBound.lean) |
| Improved lower bound | 34 | [Pullagurla](https://doi.org/10.5281/zenodo.24530819) |
| Ordered rational construction | 36 | [Two constructions and comparison](../grouped-powers/README.md#prior-work-and-scope) |
| Lower bound over any field | **36** | [Grouped fourth power of W](../../lean/Proofs/GroupedFour.lean) |

The lower bound uses $W=|100\rangle+|010\rangle+|001\rangle$. Group the four copies by party, complementing the output mask. Each factor may use arbitrary linear forms on all 16 coordinates. See `W4Review.grouped_four_lower` in [GroupedFour](../../lean/Proofs/GroupedFour.lean).

## The missing sign block

Complement the output index. The three indices partition the four directions, so this is the grouped W tensor with three axes of length 16. Put $a=x_0,t=x_{15},u_i=x_i,z_i=x_{15-i},v_{ij}=x_{15-i-j}$ for one-bit labels. Its cubic is

$$
3a^2t+6a\sum_i u_i z_i+
6a\sum_{\{ij,kl\}} v_{ij}v_{kl}+6\sum_{i<j}u_i u_jv_{ij}.
$$

Use one product $w(A)w(B)$ for a term $c w^3$ and distribute it with weight $c w_{15-S}$ to each output. Fix $s_1=1$, vary the other signs, let $p$ be their product and omit the all-positive vector.

$$
L_s=\sum_i s_i u_i,\qquad M_s=\sum_{i<j}\frac{s_i s_j-p}{2}v_{ij}
$$

Each of seven vectors contributes three cubes.

$$
\frac{(M_s+L_s)^3+(M_s-L_s)^3}{8}
-\frac{(M_s-2pa)^3}{4}.
$$

The omitted block has $M_s=0$. The 21 remaining terms give the last two sums minus $2a^3$. Add four cubes per direction, $\alpha\beta(a+\alpha u_i+\beta z_i)^3/4$ for both signs of each parameter, then three more for $3a^2t+2a^3$.

$$
(t-a)^3/6-(t+a)^3/2+(t+2a)^3/3
$$

This gives denominator 24. Replacing the last three by $A_0B_0,A_0B_{15},A_{15}B_0$ and adding twice the first to the top output gives denominator 8. These plans give an upper bound of 40 over the rationals, reals and complex numbers. The minimum denominator is a separate question.

## Verification and scope

[FourBound.lower](../../lean/Proofs/FourBound.lean) eliminates 11 left slices, then the right top slice before 10 others, followed by five outputs. Six disjoint pair witnesses remain. This uses only the nonzero pattern. Both upper identities hold after clearing denominators in noncommutative rings.

`four.multiply(left, right, mm)` uses denominator 8 by default. Set `symmetric=True` for 24. `python3 -E -B -S check.py` checks 4,096 coefficients per plan and twelve rectangular products. With both constants 1, both top entries $2^{30}$ and other entries zero, binary64 gives constant 0 in the symmetric plan. The ordered plan preserves 1 but moving the large entry to the first direction can corrupt $C_3$. No CPU speedup was measured.

[Chen et al.](https://arxiv.org/abs/1003.3059) and [Zuiddam, Theorem 12](https://arxiv.org/abs/1504.05597) give the three-copy route. [Canino et al.](https://arxiv.org/abs/2512.05828) give 48 under a different grouping constraint. The [research question](https://opengoat.com/c/pnp/t/7e5d803cb76a21ec91cd26b0b002f66259bf8d5da1cabec7666bf93f0b9b53b8) asks for exact rank. The present upper bound arose from follow-up analysis of signs and the three-copy plan. The literature comparison establishes no priority or automated discovery of these forty forms.
