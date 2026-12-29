# What was already known?

[Statement](README.md) · [Proof](proof.md) · [Archive comparisons](../../NOVELTY.md)

Review on 29 December 2026 UTC. The object itself is known. The specific result investigated here is the ordinary rank of **one copy**, for general even $q$, allowing arbitrary simple tensors over a field of characteristic different from two.

## Same object

* [Conner, Gesmundo, Landsberg and Ventura, Eq. (6) and Proposition 3.1](https://arxiv.org/pdf/1909.04785#page=6) give the alternating presentation by changes of coordinates and a lower bound of $q+3$ on border rank. At $q=2$ the five-term determinant is known. Repeating it gives the comparison cost $5q/2$ without any claim of optimality for the separate strategy.
* [Conner, Huang and Landsberg, Theorem 1.2 in the arXiv version](https://arxiv.org/pdf/2009.11391#page=3) give the border-rank upper bound $3q/2+2$ and equality through $q=10$ over the complex numbers. For example, their border rank at $q=6$ is 11. The 14 here counts finite exact products. Both values can hold.
* We also checked the broader [twisted family](https://github.com/Zer0codestuff/fast-matrix-multiplication/blob/1ad7e4b47454e2d85d6b6cae199d50150bf2cae5/results/twisted-coppersmith-winograd/README.md), the [square at $q=4$](https://github.com/Zer0codestuff/fast-matrix-multiplication/blob/1ad7e4b47454e2d85d6b6cae199d50150bf2cae5/results/skew-cw4-square/README.md) and [asymptotic ranks of three-fermion tensors](https://github.com/vexpaer/justsomepaper/blob/b6927b09ee958c35d6b289f8bef6b3e70d5d38f6/papers/three-fermion-slocc-orbits-asymptotic-rank/paper.tex). These concern degenerations, powers or asymptotic bounds. We did not find the stated single-copy ordinary rank there.

## Similar costs, different maps

* [Khoruzhii, Gelß and Pokutta, Table 3 and the batched cross product](https://arxiv.org/pdf/2511.10786) already give **14 products** for three cross products sharing an entire vector. See also the [two-column classification and discussion of batching](https://lemmata.iol.berlin/batched-cross-product-rank/). The three-column map has multilinear ranks $(3,9,9)$. Its first factor is one vector, the other two have three independent columns each. Each mode is concise, since the cross product has zero common kernel and spans the output. Our $T_6$ has multilinear ranks $(7,7,7)$. Thus permutations and invertible changes of basis cannot identify the two problems. Coincidence of counts alone does not give a construction or lower bound by transfer.
* [Ye and Lim, §15](https://arxiv.org/pdf/1601.00292#page=28), [Fawzi et al., Fig. 4b](https://doi.org/10.1038/s41586-022-05172-4) and [Liu, §6](https://hexagonmath.org/pdf/2611.01113v1#page=5) study the full alternating matrix–vector problem. [Our archive of the known result](../../known-results/exterior/README.md) explains its cost. Projecting the full exterior product to the stars and one extra slice gives an upper bound, but the full-space lower bound does not pass through this projection.
* The block inequality in our proof is the two-factor case of the [Lovitz–Petrov splitting theorem, Theorem 4](https://arxiv.org/pdf/2103.15633#page=5). We give its short matrix proof for completeness. The additional argument counts the mixed directions from the kernel and bounds the dimensions of two totally isotropic subspaces.

## Search limits

The search covered names and notation for little/small, twisted and skew CW tensors, alternating three-forms, rank-one spanning spaces, shared determinants and batched cross products. We searched preprints, indexed papers and public code, and screened the titles of 30 citing works returned by OpenAlex for [the published paper](https://doi.org/10.1007/s00037-021-00217-y). Screening titles is incomplete. We found no earlier general formula in this search. This does not establish worldwide priority. Equivalent results under other names or derived from stronger theorems remain possible.
