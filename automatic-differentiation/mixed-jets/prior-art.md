# Prior work on the mixed-jet bound

[Examples](README.md) · [Proof](proof.md) · [Lean](../../lean/Proofs/JetUpper.lean)

Literature review, 28 December 2026. [Liu, Theorem 1.2](https://hexagonmath.org/2611.01113v1) gives the cross-term construction. The two-direction full case is [known](https://arxiv.org/abs/1504.05597) and the three-direction case follows from [local algebra classification](https://arxiv.org/abs/1504.05597). For four or more directions our result exceeds direct application of the cited radical bound by one. This comparison alone cannot settle priority.

## Matching the output set

[Liu's preprint](https://hexagonmath.org/2611.01113v1) discloses AI generation. In the [proof](https://hexagonmath.org/2611.01113v1) take $n=d+1,k=2$ and use variable zero for the value. Distinct pairs give slopes and mixed cross terms with rank

$$
1+\binom{d+1}{2}=1+d+\binom d2.
$$

The value is a square coefficient. Adding one product gives an upper bound. Proving it necessary and preserving mixed outputs after independent input elimination require additional reasoning. Compare [radical elimination, Lemma 5](https://drops.dagstuhl.de/storage/00lipics/lipics-vol254-stacs2023/LIPIcs.STACS.2023.12/LIPIcs.STACS.2023.12.pdf#page=6).

## Full inputs over the complex numbers

$$
A=\mathbb C[x_1,\ldots,x_d]/(x_1^2,\ldots,x_d^2,(x_1,\ldots,x_d)^3).
$$

With $q=\binom d2$ the dimension is $1+d+q$ and the radical powers have dimensions $d+q,q,0$. [Bläser, Theorem 7.4](https://doi.org/10.1007/PL00001605) via [Zuiddam, Theorem 4](https://arxiv.org/abs/1504.05597) gives $\dim A-\dim N^{2m-1}+2\dim N^m$.

| d | m = 1 | m = 2 | Exact |
|---:|---:|---:|---:|
| 2 | 7 | 6 | 7 |
| 3 | 13 | 13 | 14 |
| 4 | 21 | 23 | 24 |
| 8 | 73 | 93 | 94 |
| 12 | 157 | 211 | 212 |

At three directions 13 products would attain $2\dim A-1$. The [classification](https://doi.org/10.1137/S0097539703438277) in [Zuiddam, Theorems 13–15](https://arxiv.org/abs/1504.05597) requires one generator or a radical basis with vanishing distinct products in the relevant local case. Three generators modulo $N^2$ rule out one. In the latter case choose three independent classes. Their squares would span the three-dimensional $N^2$ and hence be independent. No nonzero linear part could square to zero, contradicting the coordinate variables. Thus at least 14 are necessary. Independent masks retain outputs despite absent inputs, so treating them directly as the same algebra changes the question.

## Related models

- [Schost](https://cs.uwaterloo.ca/~eschost/publications/SeriesProduct.pdf#page=3) gives general truncated-series upper bounds. [Carlini and Ventura](https://arxiv.org/abs/1711.00089) and [Gesmundo et al.](https://arxiv.org/pdf/1810.07679#page=23) study symmetric decompositions. Here factors can differ. [Han et al.](https://arxiv.org/pdf/2612.34894#page=2) study individual forms.
- [Björklund et al.](https://arxiv.org/abs/cs/0611101) and [Brand et al.](https://arxiv.org/abs/2602.11975) concern subset convolution and multilinear maps. Here subsets stop at size two.
- [Neuenhofen](https://arxiv.org/abs/1801.03614), [Cobb et al.](https://arxiv.org/pdf/2408.10419#page=4) and [Sangha](https://arxiv.org/abs/2510.14342) cover hyper-duals, second-order forward AD and Weil algebras. Cobb et al. give the nine-product baseline.

The search included algebra rank, radical powers, monomial ideals, square-free coefficients, simultaneous Waring rank and AD. An earlier theorem under invertible axis changes or a direct specialization would also count as prior art.
