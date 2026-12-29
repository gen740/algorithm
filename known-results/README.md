# Known results

[Studies](../README.md) · [Prior-work notes](../NOVELTY.md)

We claim no new bound for the results below. Public code and issue reports count even when a comparison table still lists a weaker result. Dates are in UTC.

## Public reports and code

| Problem | Already reported | Source |
|---|---|---|
| Zarankiewicz number | A 21 × 24 binary matrix with 212 ones and no all-ones 3 × 3 submatrix. Deleting a weight-nine row from a 22 × 24 example with 221 ones also gives 212. | [InfinitySpeed, 8 Dec 2026](https://github.com/jasondavies/zarankiewicz-numbers/issues/2) · [Witness and checker](https://github.com/InfinitySpeed/mathematical-results/tree/main/graph-theory/extremal-graphs/zarankiewicz/21x24) · [Son Le, 19 Dec](https://github.com/jasondavies/zarankiewicz-numbers/issues/4) |
| Worst-case swaps in sorting networks | At depth 10, the maxima are 40 swaps for 15 inputs (56 comparators) and 45 for 16 inputs (60 comparators). The [reference table](https://bertdobbelaere.github.io/sorting_networks_maxswaps.html) listed 41 and 46 respectively. | [Zeel, 22 Dec 2026, networks and checker](https://github.com/bertdobbelaere/SorterHunter/issues/27) |
| Subset convolution | The rational upper bound $(n+5)2^{n-2}$ gives 36 products at four labels. The [two certificates](../automatic-differentiation/grouped-powers/README.md#comparing-the-certificates) differ. The [proof that 35 cannot suffice](../lean/Proofs/GroupedFour.lean) is a separate result. | [Wang, Project B2](https://github.com/xiaowang52421/fast-subset-convolution/blob/aec132e98fe801f4296c41f1d2943cb068a14638/ProjectB2/Docs/novelty.md) · [Same-day commits, 28 Dec 2026](../automatic-differentiation/grouped-powers/README.md#prior-work-and-scope) |

## Papers and preprints

The minimum for an arbitrary alternating $n\times n$ matrix times a vector is $n(n-1)/2+n-1$ ordered products. [Fawzi et al., Fig. 4b](https://doi.org/10.1038/s41586-022-05172-4) give the construction and [Liu, Thm. 6.1](https://hexagonmath.org/pdf/2611.01113v1#page=5) proves optimality. Our [17 sizes](../discoveries/exterior/README.md) reproduce this one formula.
