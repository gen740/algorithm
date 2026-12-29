# Known results

[Studies](../README.md) · [Prior-work notes](../NOVELTY.md)

We claim no new bound for the results below. Before adding a record, check the problem, cost model and equivalent formulations here. If a prior result matches, keep the evidence and cite the earlier source. When only part of a study overlaps, record the known claim here and link to the separate work in its original study.

Public code and issue reports count even when a comparison table still lists a weaker result. Dates are in UTC.

## Public reports and code

| Problem | Already reported | Source |
|---|---|---|
| [Zarankiewicz number](rectangle-21-24/README.md) | A 21 × 24 binary matrix with 212 ones and no all-ones 3 × 3 submatrix. Deleting a weight-nine row from a 22 × 24 example with 221 ones also gives 212. | [InfinitySpeed, 8 Dec 2026](https://github.com/jasondavies/zarankiewicz-numbers/issues/2) · [Witness and checker](https://github.com/InfinitySpeed/mathematical-results/tree/main/graph-theory/extremal-graphs/zarankiewicz/21x24) · [Son Le, 19 Dec](https://github.com/jasondavies/zarankiewicz-numbers/issues/4) |
| Worst-case swaps in sorting networks | At depth 10, the maxima are 40 swaps for 15 inputs (56 comparators) and 45 for 16 inputs (60 comparators). The [reference table](https://bertdobbelaere.github.io/sorting_networks_maxswaps.html) listed 41 and 46 respectively. | [Zeel, 22 Dec 2026, networks and checker](https://github.com/bertdobbelaere/SorterHunter/issues/27) |
| Subset convolution | The rational upper bound $(n+5)2^{n-2}$ gives 36 products at four labels. The [two certificates](../automatic-differentiation/grouped-powers/README.md#comparing-the-certificates) differ. The [proof that 35 cannot suffice](../lean/Proofs/GroupedFour.lean) is a separate result. | [Wang, Project B2](https://github.com/xiaowang52421/fast-subset-convolution/blob/aec132e98fe801f4296c41f1d2943cb068a14638/ProjectB2/Docs/novelty.md) · [Same-day commits, 28 Dec 2026](../automatic-differentiation/grouped-powers/README.md#prior-work-and-scope) |

## Papers and preprints

The minimum for an arbitrary alternating $n\times n$ matrix times a vector is $n(n-1)/2+n-1$ ordered products. [Fawzi et al., Fig. 4b](https://doi.org/10.1038/s41586-022-05172-4) give the construction and [Liu, Thm. 6.1](https://hexagonmath.org/pdf/2611.01113v1#page=5) proves optimality. Our [17 sizes](exterior/README.md) reproduce this one formula.

## Known parts of other studies

| Established result | Earlier work | What the linked study contains |
|---|---|---|
| The signed shuffle algebra structure and the unsigned rank via polynomial evaluation | [Ion, Theorem 5.2](https://sites.pitt.edu/~bion/pdf/lyndon-v3.pdf#page=12) and Radford's polynomial description | [Signed shuffle](../bilinear-complexity/signed-shuffle/prior-art.md) separates known image dimensions from the signed rank bounds |
| Invertibility of the five-letter Koszul matrix, giving at least 17 products on the exterior block | [Han, Ju and Kim, Lemma 4.1](https://arxiv.org/pdf/2503.12032#page=8) by volume duality | [Five-letter bounds](../bilinear-complexity/signed-shuffle/proof.md#five-letters-lower-bound), with a twenty-product upper bound on that block |
| Strict majority at 11, 12 and 13 inputs in 40, 47 and 52 U2 gates | [Dobbelaere’s median networks](https://bertdobbelaere.github.io/median_networks.html), with a zero pinned at 12 inputs | [Ordered carries](../boolean-circuits/ordered-carries/README.md) separates these terminal cases from savings across stages |
| Two grouped W copies have rank 7 | [Yu et al.](https://arxiv.org/abs/0910.0986) | [Ordered hyper-dual matrix products](../automatic-differentiation/hyper-dual/README.md), timings and cancellation tests |
| Three grouped W copies have rank 16 over the complex numbers | [Chen et al.](https://arxiv.org/abs/1003.3059) and [Zuiddam, Theorem 12](https://arxiv.org/pdf/1504.05597#page=8) | [A rational matrix schedule](../automatic-differentiation/triple-dual/README.md). The local Lean lower bound is 15 |
| Multiplication in the group algebra of the six permutations of three objects takes 9 products over the rationals | [Pospelov, Theorem 7](https://arxiv.org/pdf/1003.4679#page=9) over the complex numbers and the rational splitting | [Recovery of the matrix block](../bilinear-complexity/slice-bases/permutations.md) and a direct lower proof |
| Greedy selection of a low-rank basis | [Nakatsukasa, Soma and Uschmajew, Section 2](https://arxiv.org/pdf/1503.08601#page=7) | [Search in a finite dictionary](../bilinear-complexity/slice-bases/prior-art.md) with problem-specific certificates |
| Quasilinear multiplication in the real Cayley–Dickson tower | [Lemley](https://arxiv.org/abs/2609.11588) | [Finite counts and a leading coefficient](../bilinear-complexity/cayley-dickson/README.md) for bilinear products |

## Reproduce the archived examples

From the repository root, verify each public manifest and run its checker.

```sh
shasum -a 256 -c known-results/rectangle-21-24/SHA256SUMS
python3 -EBS known-results/rectangle-21-24/check.py
shasum -a 256 -c known-results/exterior/SHA256SUMS
python3 -EBS known-results/exterior/check.py
```
