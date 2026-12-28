# Exact product counts for selected input supports

[Examples](README.md) · [Literature](prior-art.md) · [Hessian](../../lean/Proofs/Hessian.lean) · [Arbitrary order](../../lean/Proofs/JetsAny.lean) · [One variable](../../lean/Proofs/FullLine.lean) · [Checks](check.py)

Taylor coefficients divide derivatives by multi-index factorials. Double a quadratic diagonal to recover the ordinary Hessian entry. Each product takes independent left and right linear forms in order. Scalar lower bounds apply by restricting each side to multiples of fixed matrices with nonzero product. Conversely coefficient identities lift to whole matrices.

## Theorem 1. Full or partial Hessians

Return the constant, every first derivative and a quadratic mask $D$. Present quadratic inputs are $L,R\subseteq D$. With all diagonals over any field, or all distinct pairs outside characteristic two, the minimum for Taylor coefficients is

$$
r=1+d+|D|+|L|+|R|+\mathbf 1_{\text{a diagonal is missing}}.
$$

For other masks the expression is still a lower bound.

### Construction

With all diagonals compute $P=A_0B_0$, $Q_i=A_iB_i$, $U_i=(A_0+A_i)(B_0+B_i)$ and $V_{ij}=(A_i+A_j)(B_i+B_j)$ for requested pairs. Recover slopes by $U_i-P-Q_i$, diagonal contributions by $Q_i$ and cross terms by $V_{ij}-Q_i-Q_j$. Add each available quadratic input times the opposite constant. This costs $1+2d+(|D|-d)+|L|+|R|$.

With all mixed pairs and at least one missing diagonal, also compute the constant separately and use the following products for sets of size zero, one or two.

$$
P_S=(A_0+\sum_i(-1)^{[i\in S]}A_i)(B_0+\sum_i(-1)^{[i\in S]}B_i)
$$

Recover the pair by $(P_\emptyset-P_i-P_j+P_{ij})/4$. Subtract incident pairs from $(P_\emptyset-P_i)/2$ to recover slope i. Add the requested diagonals and available extra inputs. Switching formulas makes the last diagonal free apart from new inputs.

### Lower bound

For each extra left input select a product using it and solve its left factor for zero. Substitute throughout. Only multiples of a row supported at the right constant are subtracted. Remaining pivots stay independent and right extras survive. Repeat on the right. The $|L|+|R|$ eliminations can alter constant rows and columns of quadratic outputs.

The remaining $1+d+|D|$ outputs are independent. Quadratic labels have private linear-by-linear positions. Constants and slopes separate on the constant row. Suppose diagonal i is absent and that exactly this many products suffice. Their rank-one matrices span the output space and belong to it. Some nonzero $ur^\top$ has $r_i\ne0$ to supply slope i. The missing diagonal forces $u_i=0$ and symmetry on the linear block gives $u_jr_i=u_ir_j=0$ for every direction j. All quadratic coefficients vanish. The remaining constant and linear matrices are symmetric, forcing $u_0r_i=u_ir_0=0$ as well. This contradicts a nonzero product.

For full masks the minimum is $1+d+3d(d+1)/2$. With affine inputs it is $1+d+d(d+1)/2$.

| Directions | Direct full | Full minimum | Affine minimum |
|---:|---:|---:|---:|
| 1 | 6 | 5 | 3 |
| 2 | 15 | 12 | 6 |
| 3 | 28 | 22 | 10 |
| 4 | 45 | 35 | 15 |
| 12 | 325 | 247 | 91 |

[Bläser via Zuiddam](https://arxiv.org/abs/1504.05597) at parameter two also proves the full complex lower bound.

## Theorem 2. Positive degrees m and n with optional top inputs

In characteristic zero take complete coefficients through degrees $m,n>0$ respectively and independent optional degree-$k$ slots $L,R$ with $k=m+n$. All intermediate gaps vanish. The minimum for all outputs through k is

$$
\binom{d+k}{k}+|L|+|R|.
$$

Without extras, evaluate at nonnegative integer points $\beta$ of total degree at most $k$. In the basis $\prod_i\binom{x_i}{\alpha_i}$, total-degree ordering makes the evaluation matrix unit lower triangular. Nonzero entries require $\beta_i\ge\alpha_i$ for every i. Interpolate and add each extra multiplied by the opposite constant.

[JetsAny](../../lean/Proofs/JetsAny.lean) uses multisets padded with variable 0. At degree three, $x_1^2$ and $x_1x_2^2$ become $(0,1,1)$ and $(1,2,2)$. Encode by products of assigned primes, here 18 and 75 for 2,3,5. Unique factorization separates outputs and $q(x+y)=q(x)q(y)$. With N outputs evaluate

$$
P_t=\left(\sum_x q(x)^t A_x\right)\left(\sum_y q(y)^t B_y\right)
    =\sum_z q(z)^t C_z,\qquad 0\le t<N.
$$

Invert the Vandermonde matrix and restore extras. Large coefficients make this an exact argument with numerical risks. Eliminate the extra inputs as above. Each degree-k output has a witness split into positive degrees m and n, unaffected by changes to constant rows or columns. Lower degrees also split within the bounds. Thus N independent outputs survive. For $d=3,m=1,n=2$ and all right cubics this gives $20+10=30$.

### Other maps

[TopPeel.bound](../../lean/Proofs/TopPeel.lean) and [TopRank.minimum](../../lean/Proofs/TopRank.lean) apply to $f:X\times Y\to O$ with one base coordinate on each side. Each extra multiplies only the opposite base. Require every output to occur, and each affected output to have a pair avoiding both bases. This gives $|O|+|L|+|R|$. Injective output codes with $W(f(x,y))=U(x)V(y)$ suffice for equality. For finite sets of nonnegative vectors containing zero, prime codes work for sumsets. Interpreting extras as truncation additionally requires disjoint slots whose products with positive degrees vanish.

### Full univariate inputs

Eliminate the two highest inputs and discard the top output. The full degree-$k-1$ problem survives. Starting at one product gives $2k+1$. Interpolate the degree-$2k$ product to attain it. Hence the unrestricted cubic needs seven even though extrapolation would give six.

## Verification

[Lean](../../lean/README.md) covers `Hessian.bound`, `minimum`, `allDiagonals`, `fullHessian`, `JetsAny.minimum` and `FullLine.minimum` with [Substitution.lower](../../lean/Proofs/Substitution.lean). Analytic translation to coefficients is the argument above. The independent checker covers 521 second-order settings with 1,743,871 coefficients and 32 settings up to four directions and order seven with 45,420 coefficients.
