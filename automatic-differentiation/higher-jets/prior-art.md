# Which jet bounds follow from prior work?

[Examples](README.md) · [Proof](proof.md) · [Archive review](../../NOVELTY.md)

Review of 28 December 2026. The candidates for further comparison are the surviving witnesses after removing high-degree inputs and the penalty for missing a diagonal. Priority remains open.

| Ingredient | Source | Relation |
|---|---|---|
| Taylor convolution of matrix products | [Walter §7](https://arxiv.org/pdf/0911.4940#page=8) | Matrix propagation |
| Multivariate interpolation | [Griewank and Walther, ch. 13](https://epubs.siam.org/doi/10.1137/1.9780898717761.ch13) · [Lower sets](https://www.sciencedirect.com/science/article/pii/S0021904513001561) | Basis for the evaluation construction |
| Prime codes | [Ben-Or and Tiwari](https://doi.org/10.1145/62212.62241) · [Evaluation points §3.4](https://www.cecm.sfu.ca/CAG/theses/archit.pdf#page=42) | Here support is known, so one inverse suffices |
| Output-size multiplication | [van der Hoeven and Lecerf §5.2](https://www.texmacs.org/joris/sparsemult/sparsemult_bis.pdf#page=15) · [Publication](https://doi.org/10.1016/j.jsc.2012.06.004) | Use the sumset for the support of the product |
| Monomial truncation | [Schost, Theorem 1](https://cs.uwaterloo.ca/~eschost/publications/SeriesProduct.pdf#page=3) | General upper bound for a quotient algebra |
| Slice removal | [Landsberg and Michałek](https://arxiv.org/abs/1504.03732) · [Bläser, Mayer and Shringi](https://drops.dagstuhl.de/storage/00lipics/lipics-vol254-stacs2023/LIPIcs.STACS.2023.12/LIPIcs.STACS.2023.12.pdf#page=6) | Slice and radical elimination |
| Automated lower bounds | [Wang](https://arxiv.org/abs/2603.07280) | Finite fields versus the characteristic-zero interpolation here |

[TopPeel](../../lean/Proofs/TopPeel.lean) uses a witness outside the constant row and column for every affected output. [TopRank](../../lean/Proofs/TopRank.lean) adds multiplicative encoding. A full-mask lower bound for the same lower degrees also implies a partial-mask bound by paying one product per missing input to complete it. Prior work need not mention independent masks explicitly.

## Second order

Apply [Bläser](https://doi.org/10.1007/PL00001605) via [Zuiddam, Theorem 4](https://arxiv.org/abs/1504.05597) to the complex algebra retaining the constant, linear part and D. Its positive-degree radical satisfies

$$
\dim A=1+d+|D|,\quad \dim N^2=|D|,\quad N^3=0.
$$

At parameter two the lower bound is $1+d+3|D|$. Completing missing inputs gives $1+d+|D|+|L|+|R|$. All diagonals allow equality by polarization. With one missing diagonal, the rank-one obstruction adds one. All mixed pairs allow attainment outside characteristic two. If both families have omissions the stronger lower bound still applies but attainment is open in general.

[Liu, Theorem 1.2](https://hexagonmath.org/2611.01113v1) supplies the cross terms when no diagonals are requested. The additional constant requires its own lower bound. [Detailed comparison](../mixed-jets/prior-art.md) · [Preprint disclosure](https://hexagonmath.org/2611.01113v1)

## Limits

[Bläser, ICALP 2001](https://doi.org/10.1007/3-540-48224-5_7) and [Zuiddam, p. 3](https://arxiv.org/abs/1504.05597) discuss full truncations with a lower bound approaching three times the dimension as variable count grows at fixed degree in the regime discussed there. The univariate full case reaches $2k+1$ by interpolation and the parameter-one bound. [FullLine](../../lean/Proofs/FullLine.lean) proves this directly. Multivariate full inputs remain separate. The review covered Taylor propagation, sparse Hessians, monomial ideals, power series, interpolation and tensor rank.
