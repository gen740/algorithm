# How many products propagate a matrix jet?

[Differentiation](../README.md) · [Proofs and plans](proof.md) · [Prior work](prior-art.md) · [Rational checks](check.py)

For three variables, affine A and arbitrary cubic B, compute all derivatives of AB through order three, including xxx, xxy and xyz. **Thirty whole-matrix products suffice and 29 cannot work.** Linear maps and reuse are free. Coordinates are independent and the matrix interiors stay intact.

| Inputs and outputs | Direct | Minimum | Reason |
|---|---:|---:|---|
| Three variables, affine × full cubic through order three | 50 | 30 | [General order](../../lean/Proofs/JetsAny.lean) |
| Two variables, quadratic × quadratic through order four | 36 | 15 | No extra inputs |
| Same plus full quartics on both sides, zero cubics | 46 | 25 | Five extras per side |
| Twelve variables, full Hessian | 325 | 247 | [Second order](../../lean/Proofs/Hessian.lean) |
| One variable, both full cubic through order three | 10 | 7 | [Exception](../../lean/Proofs/FullLine.lean) |

## Restricted inputs at any order

Choose positive $m,n$ with $k=m+n$. Take every coefficient through degrees $m,n$ respectively and optional degree-$k$ sets $L,R$. Intermediate gaps vanish. For all outputs through degree $k$ in characteristic zero the minimum is

$$
\boxed{\binom{d+k}{k}+|L|+|R|}.
$$

In the example the four left and ten lower right coefficients yield twenty outputs of degrees zero through three. Twenty evaluations recover them by interpolation. Ten extra right cubics multiply only the left constant. Removing these inputs can alter the cubic outputs, yet their linear-by-quadratic entries remain independent. [Elimination](../../lean/Proofs/TopPeel.lean) · [Interpolation](../../lean/Proofs/TopRank.lean)

When both sides have unrestricted intermediate degrees the hypotheses can fail. A full univariate cubic would predict six by extrapolation but needs [seven](../../lean/Proofs/FullLine.lean).

## Partial second derivatives

Return the value, all first derivatives and a set $D$ of second-order entries, with $L,R\subseteq D$. If D contains every diagonal or every off-diagonal pair the minimum in characteristic zero is

$$
1+d+|D|+|L|+|R|+\mathbf 1_{\text{a diagonal is missing}}.
$$

With three affine directions and all pairs, requesting zero, one, two and three diagonals costs 8, 9, 10 and 10. The last diagonal permits a different basis. [Constructions](proof.md) · [No diagonals](../mixed-jets/README.md)

Interpolation, substitution and the complex full Hessian follow from prior methods. The selected highest-order inputs and one-product difference deserve separate comparison. Run `python3 -E -B -S check.py` here. [Lean audit](../../lean/README.md)
